# © 2026 Hiroshi Chitose + Interscale Inc. All rights reserved
"""Count units, relations, quotations and references in the five model outputs of evaluation/trials.

Run 1 is the map data as text; runs 2 to 5 are map files whose data sits between
/*MAP_DATA_BEGIN*/ and /*MAP_DATA_END*/. Usage: python3 recount_trials_20261214.py <evaluation/trials>
"""
import collections, json, pathlib, sys

trials = pathlib.Path(sys.argv[1])
A, B = "/*MAP_DATA_BEGIN*/", "/*MAP_DATA_END*/"
print("run | file | units | relations (stated + structure) | quotations | references | items | units without a line | units with one line | record of the check")
for f in sorted(trials.iterdir()):
    if not f.name.startswith("run"):
        continue
    s = f.read_text(encoding="utf-8")
    d = json.loads(s[s.index("{"):s.rindex("}") + 1]) if f.suffix == ".txt" else json.loads(s[s.index(A) + len(A):s.index(B)])
    deg = collections.Counter({n["id"]: 0 for n in d["nodes"]})
    for l in d["links"]:
        deg[l["from"]] += 1
        deg[l["to"]] += 1
    kinds = collections.Counter(l.get("kind", "stated") for l in d["links"])
    quotes = sum(len(n.get("quotes", [])) for n in d["nodes"]) + sum(1 if l.get("quote") else len(l.get("quotes", [])) for l in d["links"])
    refs = len(d.get("references", {}))
    print(f.name[3], "|", f.name, "|", len(d["nodes"]), "|", len(d["links"]), f"({kinds['stated']} + {kinds['structure']})", "|", quotes, "|", refs, "|", quotes + refs,
          "|", sum(v == 0 for v in deg.values()), "|", sum(v == 1 for v in deg.values()), "|", d.get("checked"))
