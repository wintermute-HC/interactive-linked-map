/* Interactive Linked Map
   Drawing and interaction for a linked map. Original implementation; uses no third-party code.
   © 2026 Hiroshi Chitose + Interscale Inc. All rights reserved
   Noncommercial use: PolyForm Noncommercial License 1.0.0 (see LICENSE.md).
   Commercial use requires a separate paid license: contact@interscale-inc.com
   SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0 */
/* Options (optional): MAP_OPTIONS = {anchors:{group:[x,y]}, badge:d=>short text inside the circle, sep:separator}
   Required globals: N (nodes), links ({source,target}), byId, GROUPS ({group:{hex}}), select, selected, section, render */
const SVGNS = "http://www.w3.org/2000/svg";
function mk(tag, attrs, parent){
  const el = document.createElementNS(SVGNS, tag);
  for (const k in attrs) el.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(el);
  return el;
}
const svgEl = document.getElementById("svg");
const gRoot = mk("g", {}, svgEl);
const W = ()=>innerWidth, H = ()=>innerHeight;
const OPT = (typeof MAP_OPTIONS!=="undefined" && MAP_OPTIONS) || {};
const BADGE = OPT.badge || (d=>d.s && d.s.length ? d.s[0] : "");
const SEP = OPT.sep || ", ";

/* ---- View (pan and zoom) ---- */
const K_MIN = .25, K_MAX = 3;
const view = {x:0, y:0, k:1};
const clampK = k=>Math.max(K_MIN, Math.min(K_MAX, k));
function applyView(){ gRoot.setAttribute("transform", `translate(${view.x},${view.y}) scale(${view.k})`); }
let viewAnim = 0;
function setView(x, y, k){ cancelAnimationFrame(viewAnim); view.x = x; view.y = y; view.k = clampK(k); applyView(); }
function glideView(x, y, k, ms){
  cancelAnimationFrame(viewAnim);
  const from = {...view}, to = {x, y, k:clampK(k)}, t0 = performance.now();
  const ease = t=>t<.5 ? 4*t*t*t : 1-Math.pow(-2*t+2, 3)/2;
  const frame = now=>{
    const t = Math.min(1, (now-t0)/ms), e = ease(t);
    view.x = from.x+(to.x-from.x)*e; view.y = from.y+(to.y-from.y)*e; view.k = from.k+(to.k-from.k)*e;
    applyView();
    if (t < 1) viewAnim = requestAnimationFrame(frame);
  };
  viewAnim = requestAnimationFrame(frame);
}
function toWorld(cx, cy){
  const r = svgEl.getBoundingClientRect();
  return [(cx-r.left-view.x)/view.k, (cy-r.top-view.y)/view.k];
}
svgEl.addEventListener("wheel", e=>{
  e.preventDefault(); cancelAnimationFrame(viewAnim);
  const r = svgEl.getBoundingClientRect(), px = e.clientX-r.left, py = e.clientY-r.top;
  const unit = e.deltaMode===1 ? 0.05 : e.deltaMode===2 ? 1 : 0.002;
  const nk = clampK(view.k*Math.pow(2, -e.deltaY*unit));
  view.x = px-(px-view.x)*nk/view.k; view.y = py-(py-view.y)*nk/view.k; view.k = nk; applyView();
}, {passive:false});

/* Drag the background to pan, pinch with two fingers to zoom. A click that ends a drag does not clear the selection */
const pointers = new Map();
let panFrom = null, pinchFrom = null, swallowClick = false;
svgEl.addEventListener("pointerdown", e=>{
  if (e.target.closest(".node")) return;
  svgEl.setPointerCapture(e.pointerId);
  pointers.set(e.pointerId, [e.clientX, e.clientY]);
  cancelAnimationFrame(viewAnim);
  if (pointers.size===1){ panFrom = {cx:e.clientX, cy:e.clientY, x:view.x, y:view.y, moved:false}; pinchFrom = null; }
  if (pointers.size===2){
    const [a, b] = [...pointers.values()];
    pinchFrom = {d:Math.hypot(a[0]-b[0], a[1]-b[1]), mx:(a[0]+b[0])/2, my:(a[1]+b[1])/2, ...view}; panFrom = null;
  }
});
svgEl.addEventListener("pointermove", e=>{
  if (!pointers.has(e.pointerId)) return;
  pointers.set(e.pointerId, [e.clientX, e.clientY]);
  if (panFrom){
    const dx = e.clientX-panFrom.cx, dy = e.clientY-panFrom.cy;
    if (Math.abs(dx)+Math.abs(dy) > 3) panFrom.moved = true;
    view.x = panFrom.x+dx; view.y = panFrom.y+dy; applyView();
  } else if (pinchFrom && pointers.size===2){
    const [a, b] = [...pointers.values()];
    const d = Math.hypot(a[0]-b[0], a[1]-b[1]), mx = (a[0]+b[0])/2, my = (a[1]+b[1])/2;
    const r = svgEl.getBoundingClientRect(), nk = clampK(pinchFrom.k*d/Math.max(1, pinchFrom.d));
    const wx = (pinchFrom.mx-r.left-pinchFrom.x)/pinchFrom.k, wy = (pinchFrom.my-r.top-pinchFrom.y)/pinchFrom.k;
    view.k = nk; view.x = mx-r.left-wx*nk; view.y = my-r.top-wy*nk; applyView();
    swallowClick = true;
  }
});
function endPointer(e){
  if (!pointers.has(e.pointerId)) return;
  pointers.delete(e.pointerId);
  if (panFrom && panFrom.moved) swallowClick = true;
  if (pointers.size===0){ panFrom = null; pinchFrom = null; }
}
svgEl.addEventListener("pointerup", endPointer);
svgEl.addEventListener("pointercancel", endPointer);

/* ---- Layout (link springs, repulsion, collision avoidance, label clearance, pull toward each group) ---- */
const anchor = OPT.anchors || (()=>{ const ks = Object.keys(GROUPS), o = {};
  ks.forEach((k, i)=>{ const a = i/ks.length*2*Math.PI; o[k] = ks.length>1 ? [Math.cos(a), Math.sin(a)] : [0, 0]; });
  return o; })();
const SP = ()=>Math.min(W(),H())*0.42;
const goal = d=>[W()/2+anchor[d.g][0]*SP(), H()/2+anchor[d.g][1]*SP()];
links.forEach(l=>{ l.source = byId.get(l.source); l.target = byId.get(l.target); });
N.forEach(d=>{ if (d.r==null) d.r = 10; if (d.deg==null) d.deg = 0; });
if (N.every(d=>!d.deg)) links.forEach(l=>{ l.source.deg++; l.target.deg++; });
/* Initial positions: golden-angle spiral around each group anchor (same layout every time) */
{
  const count = {};
  N.forEach(d=>{
    const i = count[d.g] = (count[d.g]||0)+1, [gx, gy] = goal(d), a = i*2.39996, rr = 18*Math.sqrt(i);
    d.x = gx+rr*Math.cos(a); d.y = gy+rr*Math.sin(a); d.vx = 0; d.vy = 0;
  });
}
const LAYOUT = {link:.4, charge:-360, pad:16, gx:.06, gy:.07, friction:.6};
const LABEL = {gap:8, band:30, push:.45};
/* Label width, estimated from the text itself (not measured on screen), so that the layout does not depend on the fonts installed */
const textWidth = (t, wide, narrow)=>{ let w = 0; for (const ch of String(t||"")) w += ch.codePointAt(0) > 0x2E7F ? wide : narrow; return w; };
N.forEach(d=>{ const e = d.e ? (d.e.length>34 ? d.e.slice(0,33)+"…" : d.e) : ""; d.lw = Math.max(textWidth(d.l, 11.5, 6.2), textWidth(e, 9, 5.4)); });
const linkLen = l=>60+(l.source.r+l.target.r)*1.05;
const layout = {heat:1, target:0, cool:1-Math.pow(.001, 1/300), floor:.001, raf:0, onStep:null};
function layoutStep(){
  const h = layout.heat += (layout.target-layout.heat)*layout.cool;
  for (const l of links){
    const a = l.source, b = l.target;
    let dx = (b.x+b.vx)-(a.x+a.vx), dy = (b.y+b.vy)-(a.y+a.vy);
    const len = Math.hypot(dx, dy) || 1e-6, f = (len-linkLen(l))/len*h*LAYOUT.link;
    const wb = a.deg/(a.deg+b.deg || 1);
    dx *= f; dy *= f;
    b.vx -= dx*wb; b.vy -= dy*wb; a.vx += dx*(1-wb); a.vy += dy*(1-wb);
  }
  for (let i=0; i<N.length; i++){
    const a = N[i];
    for (let j=i+1; j<N.length; j++){
      const b = N[j];
      let dx = b.x-a.x, dy = b.y-a.y, d2 = dx*dx+dy*dy;
      if (d2 < 1){ dx = (i-j)*.01+.1; dy = (j%7-3)*.01+.1; d2 = dx*dx+dy*dy; }
      const w = LAYOUT.charge*h/d2;
      a.vx += dx*w; a.vy += dy*w; b.vx -= dx*w; b.vy -= dy*w;
    }
  }
  for (let pass=0; pass<2; pass++){
    for (let i=0; i<N.length; i++){
      const a = N[i];
      for (let j=i+1; j<N.length; j++){
        const b = N[j], min = a.r+b.r+2*LAYOUT.pad;
        let dx = (b.x+b.vx)-(a.x+a.vx), dy = (b.y+b.vy)-(a.y+a.vy);
        const d = Math.hypot(dx, dy);
        if (d >= min) continue;
        const dd = d || 1e-6, push = (min-dd)/dd*.5;
        if (!d){ dx = .1; dy = .05; }
        const ra = b.r*b.r/(a.r*a.r+b.r*b.r);
        a.vx -= dx*push*ra; a.vy -= dy*push*ra; b.vx += dx*push*(1-ra); b.vy += dy*push*(1-ra);
      }
    }
  }
  /* Label clearance: each node and its label are treated as one box; overlapping boxes are pushed apart along the shorter overlap */
  for (let i=0; i<N.length; i++){
    const a = N[i];
    for (let j=i+1; j<N.length; j++){
      const b = N[j];
      const dx = (b.x+b.vx)-(a.x+a.vx), dy = (b.y+b.vy)-(a.y+a.vy);
      const ox = Math.max(a.r, a.lw/2)+Math.max(b.r, b.lw/2)+LABEL.gap-Math.abs(dx), oy = a.r+b.r+LABEL.band-Math.abs(dy);
      if (ox <= 0 || oy <= 0) continue;
      if (ox < oy){ const p = (dx<0 ? -1 : 1)*ox*LABEL.push; a.vx -= p; b.vx += p; }
      else { const p = (dy<0 ? -1 : 1)*oy*LABEL.push; a.vy -= p; b.vy += p; }
    }
  }
  for (const d of N){
    const [gx, gy] = goal(d);
    d.vx += (gx-d.x)*LAYOUT.gx*h; d.vy += (gy-d.y)*LAYOUT.gy*h;
    if (d.fx!=null){ d.x = d.fx; d.vx = 0; } else { d.vx *= 1-LAYOUT.friction; d.x += d.vx; }
    if (d.fy!=null){ d.y = d.fy; d.vy = 0; } else { d.vy *= 1-LAYOUT.friction; d.y += d.vy; }
  }
}
function layoutRun(){
  cancelAnimationFrame(layout.raf);
  const frame = ()=>{
    layoutStep(); drawPositions();
    if (layout.heat > layout.floor || layout.target > 0) layout.raf = requestAnimationFrame(frame);
  };
  layout.raf = requestAnimationFrame(frame);
}

/* ---- Draw links and nodes ---- */
const gLinks = mk("g", {}, gRoot), gNodes = mk("g", {}, gRoot);
const linkEls = links.map(l=>{ const el = mk("line", {class:"link"}, gLinks); el.__d = l; return el; });
const nodeEls = N.map(d=>{
  const g = mk("g", {class:"node", tabindex:0, role:"button", "aria-label":d.l}, gNodes); g.__d = d;
  mk("circle", {r:d.r, fill:GROUPS[d.g].hex}, g);
  const t1 = mk("text", {class:"sec", dy:3}, g);
  t1.textContent = BADGE(d);
  const t2 = mk("text", {dy:d.r+13, "font-size":11.5}, g); t2.textContent = d.l;
  if (d.e){ const t3 = mk("text", {class:"en", dy:d.r+24}, g); t3.textContent = d.e.length>34 ? d.e.slice(0,33)+"…" : d.e; }
  const tt = mk("title", {}, g); tt.textContent = d.s && d.s.length ? d.l+" — "+d.s.join(SEP) : d.l;
  return g;
});
/* ---- Sway: while the screen is left untouched, the nodes drift slowly ---- */
const SWAY = {idleMs:2000, ease:.03, blend:0, last:performance.now(),
  off:matchMedia("(prefers-reduced-motion: reduce)").matches};
["pointerdown","pointermove","wheel","keydown","touchstart"].forEach(t=>
  addEventListener(t, ()=>{ SWAY.last = performance.now(); }, {passive:true, capture:true}));
N.forEach((d, i)=>{ d.ph = i*2.39996; d.sp = .6+((i*37)%17)/28; d.amp = 8+(i%5)*1.6; });
function swayOffset(d, t){
  const b = SWAY.blend; if (!b) return [0, 0];
  const a = b*d.amp;
  return [a*(Math.sin(t*d.sp+d.ph)+.35*Math.sin(t*d.sp*2.3+d.ph*.7)),
          a*(Math.cos(t*d.sp*.83+d.ph*1.3)+.35*Math.cos(t*d.sp*1.9+d.ph*.5))];
}
function drawPositions(){
  const t = performance.now()/1000;
  for (const d of N){ const [ox, oy] = swayOffset(d, t); d.dx = d.x+ox; d.dy = d.y+oy; }
  for (const el of linkEls){ const l = el.__d;
    el.setAttribute("x1", l.source.dx); el.setAttribute("y1", l.source.dy); el.setAttribute("x2", l.target.dx); el.setAttribute("y2", l.target.dy); }
  for (const el of nodeEls){ const d = el.__d; el.setAttribute("transform", `translate(${d.dx},${d.dy})`); }
}
function swayLoop(now){
  const idle = !SWAY.off && now-SWAY.last > SWAY.idleMs && layout.target===0 && pointers.size===0;
  const before = SWAY.blend;
  SWAY.blend += ((idle ? 1 : 0)-SWAY.blend)*SWAY.ease;
  if (SWAY.blend < .002 && !idle) SWAY.blend = 0;
  if (SWAY.blend || before) drawPositions();
  requestAnimationFrame(swayLoop);
}
requestAnimationFrame(swayLoop);

/* Node drag (a click that ends a drag does not select) */
nodeEls.forEach(el=>{
  const d = el.__d; let drag = null;
  el.addEventListener("pointerdown", e=>{
    e.stopPropagation(); el.setPointerCapture(e.pointerId);
    drag = {cx:e.clientX, cy:e.clientY, moved:false};
    layout.target = .25; if (layout.heat < .25) layout.heat = .25; layoutRun();
    d.fx = d.x; d.fy = d.y;
  });
  el.addEventListener("pointermove", e=>{
    if (!drag) return;
    if (Math.abs(e.clientX-drag.cx)+Math.abs(e.clientY-drag.cy) > 3) drag.moved = true;
    const [wx, wy] = toWorld(e.clientX, e.clientY); d.fx = wx; d.fy = wy;
  });
  const end = e=>{ if (!drag) return; el.__moved = drag.moved; drag = null; layout.target = 0; d.fx = null; d.fy = null; };
  el.addEventListener("pointerup", end); el.addEventListener("pointercancel", end);
  el.addEventListener("click", e=>{ e.stopPropagation(); if (el.__moved){ el.__moved = false; return; } select(d.id); });
  el.addEventListener("keydown", e=>{ if (e.key==="Enter"||e.key===" "){ e.preventDefault(); select(d.id); } });
});
addEventListener("resize", ()=>{ layout.heat = Math.max(layout.heat, .2); layoutRun(); });
svgEl.addEventListener("click", ()=>{
  if (swallowClick){ swallowClick = false; return; }
  if (selected) select(null); else if (section){ section = null; render(); }
});
const toggle = (el, name, on)=>el.classList.toggle(name, !!on);
