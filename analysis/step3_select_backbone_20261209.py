"""Step 3 (generic version of make_b): keep only the main lines, after the author has approved it.

Removing lines is a change that removes content. Run this step only after listing the lines to be removed
and getting the author's approval. The removed lines are written to a file so that they can be restored.

Input
  --data       output of step 2
  --read       dotted relations of step 2
  --keep-read  optional: JSON list of [unit, unit] pairs of dotted relations to keep (default: keep none)
Output
  --out, --read-out, --removed
"""
import argparse
from ilm_common_20261209 import load, save

ap = argparse.ArgumentParser()
ap.add_argument("--data", required=True); ap.add_argument("--read", required=True); ap.add_argument("--keep-read")
ap.add_argument("--out", default="data_main.json"); ap.add_argument("--read-out", default="read_main.json")
ap.add_argument("--removed", default="removed_links.json")
a = ap.parse_args()

d = load(a.data); r = load(a.read)
keep_r = {frozenset(p) for p in (load(a.keep_read) if a.keep_read else [])}
lab = {n["id"]: n["label"] for n in d["nodes"]}
keep = [l for l in d["links"] if not l.get("minor")]; gone = [l for l in d["links"] if l.get("minor")]
rk = [x for x in r if frozenset((x["from"], x["to"])) in keep_r]; rg = [x for x in r if x not in rk]
save({"removed lines": [[lab[l["from"]], lab[l["to"]], l] for l in gone],
      "removed dotted relations": [[lab[x["from"]], lab[x["to"]], x] for x in rg]}, a.removed)
d["links"] = keep
save(d, a.out); save(rk, a.read_out)
print(f"lines kept {len(keep)}  removed {len(gone)}  dotted kept {len(rk)}  removed {len(rg)}  -> list in {a.removed}")
