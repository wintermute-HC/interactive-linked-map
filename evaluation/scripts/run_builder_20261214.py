# © 2026 Hiroshi Chitose + Interscale Inc. All rights reserved
"""Run builder.html's run() headless on (manuscript, data) pairs and print results as JSON."""
import os, json, sys, pathlib
from playwright.sync_api import sync_playwright
builder = pathlib.Path(sys.argv[1]).resolve()
pairs = [a.split("::") for a in sys.argv[2:]]
out = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=os.environ.get("CHROME") or None, args=["--no-sandbox"])
    pg = b.new_page(); errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(builder.as_uri())
    for ms, js, lang in pairs:
        r = pg.evaluate("""([ms, js, lang]) => { setLang(lang); document.getElementById('ms').value = ms; document.getElementById('js').value = js;
            const r = run(); return {R:r.R, Y:r.Y, I:r.I, green:r.green}; }""",
            [open(ms, encoding="utf-8").read(), open(js, encoding="utf-8").read(), lang])
        out.append({"ms": ms, "js": js, "lang": lang, "nR": len(r["R"]), "nY": len(r["Y"]), "nI": len(r["I"]), "green": r["green"], "R": r["R"], "Y": r["Y"]})
    b.close()
print(json.dumps({"errors": errs, "results": out}, ensure_ascii=False, indent=1))
