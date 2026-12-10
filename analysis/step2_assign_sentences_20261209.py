"""Step 2 (generic version of engine3): read the context. Put each sentence into every unit it speaks of.

Input
  --data        output of step 1
  --sentences   output of step 1 (the index of each entry is the sentence number used below)
  --assign      assignment (JSON), written after reading every sentence of the paper:
                {"add": {"<sentence number>": ["<unit id>", ...], ...},      # extra units for a sentence
                 "extras": [{"text": "...", "section": "...", "units": ["<unit id>", ...],
                             "link": false}, ...],                            # abstract, subheadings, captions, tables, notes
                 "main_section": {"<unit id>": "<section id>", ...},          # optional: section shown in the circle
                 "read": [{"from": "...", "to": "...", "why": "...", "s": [<sentence number>, <sentence number>]}, ...],
                 "reading_flow": [{"from": "...", "to": "...", "function": "transition|response|qualification|contrast|reprise",
                                   "why": "...", "source": <sentence number>, "target": <sentence number>,
                                   "bridges": [<sentence number>, ...]}, ...]}
                                                                               # relations read from the context (dotted)
  --manuscript  the manuscript as plain text (UTF-8)
  --backbone    optional: list of [unit, unit] pairs to use as the main lines (default: the relations of step 1)
  --exclude     optional: JSON list of texts of the manuscript that are left out on purpose
                (acknowledgements, names and affiliations of the authors, the list of references,
                 the title and caption of a figure taken from another publication)
Output
  --out         map data; links that are not main lines get "minor": true
  --read-out    relations read from the context (shown as dotted lines)
  --context-input-out  optional evidence packet for the independent context stage
Rules applied
  - nothing is removed: every quotation and every link of the input is kept
  - a sentence that speaks of another unit becomes the evidence of a link between the two units
  - reference numbers are taken only from "[n]" or "n)" that is not the number of a figure, table, note or experiment
  - "When in doubt, leave it out" applies to units and relations only; every sentence must be in some unit
"""
import argparse, collections, re
from ilm_common_20261209 import norm, load, save, ms_pos, degree, has_relation_evidence, has_distinct_relation_evidence
from ilm_coverage_20261209 import units, check

ap = argparse.ArgumentParser()
for k in ("data", "sentences", "assign", "manuscript"): ap.add_argument("--" + k, required=True)
ap.add_argument("--backbone"); ap.add_argument("--exclude"); ap.add_argument("--uncovered-out", default="uncovered.json"); ap.add_argument("--out", default="data_context.json"); ap.add_argument("--read-out", default="read.json")
ap.add_argument("--coverage-out", default="coverage.json")
ap.add_argument("--context-input-out")
a = ap.parse_args()

d = load(a.data); S = load(a.sentences); A = load(a.assign)
ms = norm(open(a.manuscript, encoding="utf-8").read())
nodes = d["nodes"]; nb = {n["id"]: n for n in nodes}
base_links = [[link["from"], link["to"]] for link in d["links"]]
ADD = {int(k): v for k, v in A.get("add", {}).items()}
SKIP = set()                                   # sentences that must not become the evidence of a link
for e in A.get("extras", []):
    S.append({"t": e["text"], "s": e["section"], "h": [e["units"][0]], "x": True})
    i = len(S) - 1
    if len(e["units"]) > 1: ADD[i] = ADD.get(i, []) + e["units"][1:]
    if not e.get("link", False): SKIP.add(i)
for i, v in ADD.items():
    assert 0 <= i < len(S), f"sentence number {i} does not exist"
    for c in v: assert c in nb, f"unit {c} does not exist"
before = {n["id"]: len(n["quotes"]) for n in nodes}
home_sec = {n["id"]: collections.Counter(q["section"] for q in n["quotes"]) for n in nodes}

for i, x in enumerate(S):                      # put each sentence into every unit it speaks of
    targets = ADD.get(i, []) + (x["h"] if x.get("x") else [])
    for c in targets:
        if c in x["h"] and not x.get("x"): continue
        if norm(x["t"]) not in {norm(q["text"]) for q in nb[c]["quotes"]}:
            nb[c]["quotes"].append({"section": x["s"], "text": x["t"]})

order = [s["id"] for s in d["sections"]]
for sid in sorted({x["s"] for x in S if x.get("x")} - set(order)):
    d["sections"].append({"id": sid, "title": sid}); order.append(sid)
fixed = A.get("main_section", {})
refkeys = {str(k) for k in d.get("references", {})}
for n in nodes:
    n["quotes"].sort(key=lambda q: ms_pos(ms, q["text"]))
    secs = []
    for q in n["quotes"]:
        if q["section"] not in secs: secs.append(q["section"])
    secs.sort(key=lambda s: order.index(s) if s in order else 99)
    hs = home_sec[n["id"]] or collections.Counter(q["section"] for q in n["quotes"])
    main = max(hs, key=lambda s: (hs[s], -(order.index(s) if s in order else 99)))
    if fixed.get(n["id"]) in secs: main = fixed[n["id"]]
    n["sections"] = [main] + [s for s in secs if s != main]
    if not n.get("description"): n["description"] = n["quotes"][0]["text"]
    have = [str(r) for r in n.get("refs", [])]
    for q in n["quotes"]:
        for m in re.finditer(r"\[(\d{1,3})\]|(\d{1,3})\)", q["text"]):
            num = m.group(1) or m.group(2); pre = q["text"][:m.start()]
            if m.group(2) and (re.search(r"(Fig\.\s?|Table\s?|注\s?|実験\s?|[(（.\d])$", pre) or not pre.strip()): continue
            if num in refkeys and num not in have: have.append(num)
    n["refs"] = have

links = d["links"]
unsupported = [
    [link["from"], link["to"]] for link in links
    if not (
        has_distinct_relation_evidence(link.get("quotes", [])) if link.get("kind") == "structure"
        else has_relation_evidence(link.get("quote", {}).get("text", ""))
    )
]
if unsupported:
    raise SystemExit(f"STOP: insufficient textual evidence for supplied links: {unsupported}")
have_pairs = {frozenset((l["from"], l["to"])) for l in links}
backbone = {frozenset(p) for p in (load(a.backbone) if a.backbone else [[l["from"], l["to"]] for l in links])}
added = 0
for i, x in enumerate(S):                      # a sentence that speaks of another unit is evidence of a link
    if i in SKIP or not has_relation_evidence(x["t"]): continue
    homes = x["h"]; adds = [c for c in ADD.get(i, []) if c not in homes]
    for p, q2 in [(h, c) for h in homes for c in adds]:
        k = frozenset((p, q2))
        if p != q2 and k not in have_pairs:
            have_pairs.add(k); added += 1
            links.append({"from": p, "to": q2, "quote": {"section": x["s"], "text": x["t"]}})

bdeg = degree([l for l in links if frozenset((l["from"], l["to"])) in backbone])
for n in nodes:                                # every unit gets at least one main line
    if not bdeg[n["id"]]:
        l = next((l for l in links if n["id"] in (l["from"], l["to"])), None)
        if l: backbone.add(frozenset((l["from"], l["to"]))); bdeg.update([l["from"], l["to"]])
for l in links:
    if frozenset((l["from"], l["to"])) in backbone: l.pop("minor", None)
    else: l["minor"] = True

read, seen = [], set()
for r in A.get("read", []):
    origin, target = r.get("from"), r.get("to")
    reason, indices = r.get("why"), r.get("s")
    if origin not in nb or target not in nb or origin == target:
        raise SystemExit(f"STOP: invalid context link endpoints: {origin} - {target}")
    if not isinstance(reason, str) or not reason.strip():
        raise SystemExit(f"STOP: missing reason for context link {origin} - {target}")
    if (not isinstance(indices, list) or len(indices) < 2 or
            any(type(i) is not int or not 0 <= i < len(S) or i in SKIP for i in indices)
            or len(set(indices)) != len(indices)):
        raise SystemExit(f"STOP: invalid evidence indices for context link {origin} - {target}")
    quotes = [{"section": S[i]["s"], "text": S[i]["t"]} for i in indices]
    owners = {node for i in indices for node in S[i]["h"] + ADD.get(i, [])}
    if not has_distinct_relation_evidence(quotes) or not {origin, target} <= owners:
        raise SystemExit(f"STOP: insufficient endpoint evidence for context link {origin} - {target}")
    k = frozenset((origin, target))
    if k in have_pairs or k in seen:
        continue
    seen.add(k)
    read.append({"from": origin, "to": target, "why": reason.strip(), "quotes": quotes})

assert all(len(n["quotes"]) >= before[n["id"]] for n in nodes), "a unit lost a quotation"
allq = {norm(q["text"]) for n in nodes for q in n["quotes"]}
assert {norm(x["t"]) for x in S} <= allq, "a sentence is in no unit"

# Keep a trace of every source unit, including the original line range.
with open(a.manuscript, encoding="utf-8") as manuscript:
    source_units = units(
        manuscript.read(), norm, d.get("paper", {}).get("title", ""),
        [section.get("title", "") for section in d.get("sections", [])],
        load(a.exclude) if a.exclude else (), d.get("references", {}).values(),
    )
if not source_units:
    raise SystemExit("STOP: no manuscript units to check")
coverage = check(source_units, nodes, norm)
save(coverage, a.coverage_out)
unc = [entry["text"] for entry in coverage if not entry["nodes"]]
save(unc, a.uncovered_out)
if unc:
    raise SystemExit(f"STOP: {len(unc)} sentences of the manuscript are in no unit. "
                     f"Put each into the nearest unit (or list it in --exclude if step 3 leaves it out). See {a.uncovered_out}")
d["analysis"] = {"base": base_links, "units": len(source_units)}
reading_flow = A.get("reading_flow", [])
if a.context_input_out:
    from analyze_context_20261209 import EVIDENCE_FORMAT, map_digest

    save({
        "format": EVIDENCE_FORMAT,
        "source_map_sha256": map_digest(d),
        "readings": reading_flow,
        "sentences": S,
        "assignments": ADD,
        "excluded_indices": sorted(SKIP),
        "source_units": source_units,
        "legacy_context": read,
    }, a.context_input_out)
elif "reading_flow" in A:
    from ilm_reading_flow_20261209 import apply_reading_flow

    try:
        apply_reading_flow(reading_flow, d, S, ADD, SKIP, source_units)
    except ValueError as error:
        raise SystemExit(f"STOP: {error}") from None
    # A reviewed relation can appear only once in a renderer.
    flow_pairs = {frozenset((item["from"], item["to"])) for item in reading_flow}
    read = [entry for entry in read if frozenset((entry["from"], entry["to"])) not in flow_pairs]

save(d, a.out); save(read, a.read_out)
print(f"units {len(nodes)}  quotations (with repeats) {sum(len(n['quotes']) for n in nodes)}  "
      f"links {len(links)} (main {sum(1 for l in links if not l.get('minor'))}, added from sentences {added})  "
      f"dotted {len(read)}  max lines per unit {max(degree(links).values()) if links else 0}")
