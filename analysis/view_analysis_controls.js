(() => {
  const ja = LANG === "ja";
  const stage = document.createElement("section");
  stage.id = "analysis-controls";
  const label = document.createElement("label");
  label.htmlFor = "analysis-layer";
  label.textContent = ja ? "解析段階" : "Analysis stage";
  const control = document.createElement("select");
  control.id = "analysis-layer";
  const summary = document.createElement("p");
  summary.id = "analysis-summary";
  summary.setAttribute("aria-live", "polite");
  stage.append(label, control, summary);
  document.getElementById("info").append(stage);

  const pair = (a, b) => JSON.stringify([a, b].sort());
  const initial = new Set((MAP_DATA.analysis?.base ?? []).map(([a,b]) => pair(a,b)));
  const byPair = new Map(MAP_DATA.links.map(link => [pair(link.from, link.to), link]));
  const edges = linkEls.map(el => {
    const link = el.__d;
    const a = link.source.id;
    const b = link.target.id;
    const key = pair(a, b);
    const metadata = byPair.get(key);
    const stage = metadata.review ? "review" : metadata.contextual ? "context" : initial.has(key) ? "base" : "added";
    return {el, a, b, stage};
  });
  const names = ja ? {
    all: "すべて", base: "手順1", added: "手順2の追加",
    context: "文脈からの解釈", review: "査読後の追加"
  } : {
    all: "All", base: "Step 1", added: "Step 2 additions",
    context: "Context readings", review: "After review"
  };
  const inLayer = edge => control.value === "all" || edge.stage === control.value;
  for (const [value, name] of Object.entries(names)) {
    const count = value === "all" ? edges.length : edges.filter(edge => edge.stage === value).length;
    if (!count && value !== "all") continue;
    control.add(new Option(ja ? `${name} · ${count}本` : `${name} · ${count} links`, value));
  }

  const oldRender = render;
  render = function () {
    oldRender();
    let active = 0;
    for (const edge of edges) {
      const shown = inLayer(edge);
      edge.el.style.visibility = shown ? "" : "hidden";
      if (shown) active++;
    }
    const shown = N.filter(visible).length;
    document.getElementById("count").textContent = ja
      ? `${shown} / ${N.length} 項目 · ${active} 本の線`
      : `${shown} / ${N.length} items · ${active} links`;
    drawPositions();
  };

  function setLayer() {
    for (const row of adj.values()) row.clear();
    for (const edge of edges) {
      if (!inLayer(edge)) continue;
      adj.get(edge.a).add(edge.b);
      adj.get(edge.b).add(edge.a);
    }
    const units = MAP_DATA.context_analysis.source_units;
    const reviewed = MAP_DATA.context_analysis.reviewed_connections;
    summary.textContent = ja
      ? `原文 ${units} 単位、概念 ${N.length} 件、根拠照合済みの論述のつながり ${reviewed} 件。`
      : `${units} source units, ${N.length} concepts, ${reviewed} reading connections with checked evidence.`;
    render();
  }

  control.addEventListener("change", setLayer);
  setLayer();
})();
