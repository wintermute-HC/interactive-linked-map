"""Build a renderer-independent map from a checked source map and context evidence."""
import argparse
import hashlib
import json

from ilm_common_20261209 import load, save
from ilm_reading_flow_20261209 import apply_reading_flow


EVIDENCE_FORMAT = "ilm-context-evidence/1"


def map_digest(document):
    canonical = json.dumps(document, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def make_context_map(document, proof):
    """Attach directional readings while preserving the verified source map."""
    if proof.get("format") != EVIDENCE_FORMAT:
        raise ValueError("unsupported context evidence format")
    if proof.get("source_map_sha256") != map_digest(document):
        raise ValueError("context evidence belongs to a different source map")

    apply_reading_flow(
        proof["readings"], document, proof["sentences"],
        {int(index): nodes for index, nodes in proof["assignments"].items()},
        set(proof["excluded_indices"]), proof["source_units"],
    )

    links = document["links"]
    pairs = {frozenset((link["from"], link["to"])) for link in links}
    for entry in proof["legacy_context"]:
        pair = frozenset((entry["from"], entry["to"]))
        if pair in pairs:
            continue
        links.append({
            "from": entry["from"], "to": entry["to"], "kind": "structure",
            "quotes": entry["quotes"], "relation": entry["why"], "contextual": True,
        })
        pairs.add(pair)

    document["context_analysis"] = {
        "format": "ilm-context-analysis/1",
        "source_map_sha256": proof["source_map_sha256"],
        "source_units": len(proof["source_units"]),
        "reviewed_connections": sum("reading_flow" in link for link in links),
    }
    return document


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", required=True, help="source map from Step 2")
    parser.add_argument("--evidence", required=True, help="context evidence from Step 2")
    parser.add_argument("--out", required=True, help="shared map for 2D and 3D rendering")
    args = parser.parse_args()
    try:
        result = make_context_map(load(args.data), load(args.evidence))
    except (ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"STOP: context analysis: {error}") from None
    save(result, args.out)
    print(f"{result['context_analysis']['reviewed_connections']} reviewed connections -> {args.out}")


if __name__ == "__main__":
    main()
