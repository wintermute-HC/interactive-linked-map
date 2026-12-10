"""Step 1 (generic version of engine2): group sentence-level units into concept units.

Input
  --data       map data (interactive-linked-map/1) whose units are sentences or small groups of sentences
  --concepts   concept map (JSON), written by the author or by the AI and checked by the author:
               {"groups": {"<key>": {"name": "...", "color": "#rrggbb"}, ...},
                "concepts": [{"id": "...", "label": "...", "group": "<key>",
                              "members": ["<old unit id>", ...]}, ...],
                "relations": [["<concept id>", "<concept id>"], ...]}   # main relations between concepts
  --manuscript the manuscript as plain text (UTF-8)
Output
  --out        concept-level map data
  --sentences  every quotation, in the order of the manuscript, with the concept(s) it was put into
Checks (the script stops if one fails)
  - every old unit belongs to exactly one concept
  - no quotation is lost
"""
import argparse, collections
from ilm_common_20261209 import norm, load, save, ms_pos, structural_quotes, has_relation_evidence

ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True); ap.add_argument("--concepts", required=True)
ap.add_argument("--manuscript", required=True)
ap.add_argument("--out", default="data_concepts.json"); ap.add_argument("--sentences", default="sentences.json")
a = ap.parse_args()

old = load(a.data); cm = load(a.concepts)
ms = norm(open(a.manuscript, encoding="utf-8").read())
byold = {n["id"]: n for n in old["nodes"]}

members = [m for c in cm["concepts"] for m in c["members"]]
dup = [k for k, v in collections.Counter(members).items() if v > 1]
missing = sorted(set(byold) - set(members)); unknown = sorted(set(members) - set(byold))
assert not dup and not missing and not unknown, {"duplicated": dup, "not assigned": missing, "unknown": unknown}
u2c = {m: c["id"] for c in cm["concepts"] for m in c["members"]}

order = [s["id"] for s in old["sections"]]
nodes = []
for c in cm["concepts"]:
    qs, seen, refs = [], set(), []
    for m in c["members"]:
        for q in byold[m].get("quotes", []):
            k = norm(q["text"])
            if k not in seen:
                seen.add(k); qs.append(q)
        for r in byold[m].get("refs", []):
            if r not in refs: refs.append(r)
    qs.sort(key=lambda q: ms_pos(ms, q["text"]))
    secs = []
    for q in qs:
        if q["section"] not in secs: secs.append(q["section"])
    secs.sort(key=lambda x: order.index(x) if x in order else 99)
    g = cm["groups"].get(c["group"], {}) if "groups" in cm else {}
    nodes.append({"id": c["id"], "group": c["group"], "label": c["label"], "role": g.get("name", ""),
                  "sections": secs, "description": byold[c["members"][0]].get("description", ""),
                  "quotes": qs, "refs": refs, "note": ""})

before = {norm(q["text"]) for n in old["nodes"] for q in n.get("quotes", [])}
after = {norm(q["text"]) for n in nodes for q in n["quotes"]}
assert before == after, f"{len(before - after)} quotations would be lost"

nb = {n["id"]: n for n in nodes}
# evidence: old links whose two ends fall into different concepts
ev = collections.defaultdict(list)
for l in old["links"]:
    x, y = u2c[l["from"]], u2c[l["to"]]
    if x != y and has_relation_evidence(l.get("quote", {}).get("text", "")):
        ev[frozenset((x, y))].append(l)
links, seen = [], set()
for x, y in cm.get("relations", []):
    k = frozenset((x, y))
    if x in nb and y in nb and x != y and k not in seen:
        seen.add(k)
        if ev.get(k): links.append({"from": x, "to": y, "quote": ev[k][0]["quote"]})
        else: links.append({"from": x, "to": y, "kind": "structure", "quotes": structural_quotes(nb, x, y)})
for k, v in ev.items():                       # relations stated in one sentence of the paper are kept too
    if k not in seen:
        seen.add(k); x, y = sorted(k); links.append({"from": x, "to": y, "quote": v[0]["quote"]})

out = {kk: old[kk] for kk in ("format", "lang", "paper", "sections", "references", "omitted", "remarks") if kk in old}
if "groups" in cm: out["groups"] = [{"key": k, **v} for k, v in cm["groups"].items()]
out["nodes"] = nodes; out["links"] = links
save(out, a.out)

S = {}
for n in nodes:
    for q in n["quotes"]:
        S.setdefault(norm(q["text"]), {"t": q["text"], "s": q["section"], "h": []})["h"].append(n["id"])
save(sorted(S.values(), key=lambda x: ms_pos(ms, x["t"])), a.sentences)
print(f"units {len(nodes)}  links {len(links)}  quotations {len(after)}  -> {a.out}, {a.sentences}")
