# © 2026 Hiroshi Chitose + Interscale Inc. All rights reserved
"""Check the 2D/3D HTML of the v1.2.0 release: they open without errors, every quotation is in the manuscript, every sentence is covered."""
import os, json, re, sys, pathlib
sys.path.insert(0, sys.argv[3])  # analysis/ of the repository (for the coverage helpers)
from ilm_common_20261209 import norm
from ilm_coverage_20261209 import units, check
from playwright.sync_api import sync_playwright
rel = pathlib.Path(sys.argv[1]); ms_raw = open(sys.argv[2], encoding='utf-8').read(); msn = norm(ms_raw)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox","--use-gl=swiftshader","--enable-webgl","--ignore-gpu-blocklist"])
    for f in ("2D.html", "3D.html"):
        html = (rel/f).read_text(encoding='utf-8')
        m = re.search(r'/\*MAP_DATA_BEGIN\*/(.*?)/\*MAP_DATA_END\*/', html, re.S); d = json.loads(m.group(1))
        pg = b.new_page(viewport={"width":1440,"height":900}); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e))); pg.on("console", lambda c: errs.append("console:"+c.text) if c.type=="error" else None)
        pg.goto((rel/f).resolve().as_uri()); pg.wait_for_timeout(2500)
        qs = [q['text'] for n in d['nodes'] for q in n.get('quotes',[])] + [l['quote']['text'] for l in d['links'] if l.get('quote')] + [q['text'] for l in d['links'] for q in l.get('quotes',[])]
        missing = [q for q in qs if norm(q) not in msn]
        u = units(ms_raw, norm, d.get('paper',{}).get('title',''), [s.get('title','') for s in d.get('sections',[])], (), d.get('references',{}).values())
        unc = [e for e in check(u, d['nodes'], norm) if not e['nodes']]
        print(f, 'nodes', len(d['nodes']), 'links', len(d['links']), 'reading', sum(1 for l in d['links'] if l.get('reading_flow')),
              'quotes', len(qs), 'missing', len(missing), 'units', len(u), 'uncovered', len(unc), 'page errors', errs[:3], 'checked', d.get('checked'))
        pg.close()
    b.close()
