"""Anchor a reader's account of the argument to the original manuscript."""
from collections import defaultdict

from ilm_common_20261209 import has_distinct_relation_evidence, norm


FUNCTIONS = frozenset({"transition", "response", "qualification", "contrast", "reprise"})


def apply_reading_flow(specifications, document, sentences, assignments, skipped, source_units):
    """Review an existing relation or add a contextual relation with two ordered anchors."""
    if not isinstance(specifications, list):
        raise ValueError("reading_flow must be an array")

    node_ids = {node["id"] for node in document["nodes"]}
    edges = {frozenset((edge["from"], edge["to"])): edge for edge in document["links"]}
    by_text = defaultdict(list)
    ordered_units = []
    for position, unit in enumerate(source_units):
        text = norm(unit["text"])
        ordered_units.append(text)
        by_text[text].append(position)

    seen = set()
    for number, entry in enumerate(specifications, 1):
        def reject(reason):
            raise ValueError(f"reading_flow[{number}]: {reason}")

        if not isinstance(entry, dict):
            reject("expected an object")
        origin, target = entry.get("from"), entry.get("to")
        if (not isinstance(origin, str) or not isinstance(target, str)
                or origin not in node_ids or target not in node_ids or origin == target):
            reject("expected two distinct existing concepts")
        pair = frozenset((origin, target))
        if pair in seen:
            reject("duplicate concept pair")
        seen.add(pair)

        function, reason = entry.get("function"), entry.get("why")
        if not isinstance(function, str) or function not in FUNCTIONS:
            reject("unknown function")
        if not isinstance(reason, str) or not reason.strip():
            reject("explain how the target passage uses the source passage")
        support = entry.get("support", "inferred")
        if support not in ("explicit", "inferred"):
            reject("support must be explicit or inferred")
        cue = entry.get("cue")
        if support == "explicit" and (not isinstance(cue, str) or not norm(cue)):
            reject("explicit support needs an exact cue from a cited passage")
        bridges = entry.get("bridges", [])
        if not isinstance(bridges, list):
            reject("bridges must be an array of source sentence indices")

        first, last = entry.get("source"), entry.get("target")
        indices = [first, *bridges, last]
        if any(type(i) is not int or not 0 <= i < len(sentences) or i in skipped for i in indices):
            reject("an evidence index is invalid or excluded from relations")
        if len(set(indices)) != len(indices):
            reject("source, bridges, and target must be distinct")
        for index, endpoint in ((first, origin), (last, target)):
            owners = sentences[index]["h"] + assignments.get(index, [])
            if endpoint not in owners:
                reject("each anchor must belong to its designated concept")

        evidence = []
        positions = []
        for index in indices:
            sentence = sentences[index]
            text = norm(sentence["t"])
            matches = by_text.get(text)
            if not matches and text:
                # Some Step 1 inputs are exact excerpts of a longer coverage unit.
                matches = [i for i, unit in enumerate(ordered_units) if text in unit]
            if not matches or len(matches) != 1:
                reject(f"sentence {index} has no unique location in the original; extend the excerpt")
            position = matches[0]
            unit = source_units[position]
            positions.append(position)
            evidence.append({
                "section": sentence["s"],
                "text": sentence["t"],
                "first_line": unit["first_line"],
                "last_line": unit["last_line"],
            })
        if positions != sorted(set(positions)):
            reject("source, intermediate passages, and target must follow manuscript order")
        if not has_distinct_relation_evidence(evidence):
            reject("expected distinct substantive original passages")

        if support == "explicit":
            cue_key = norm(cue)
            cue_passages = [item for item in evidence if cue_key in norm(item["text"])]
            if len(cue_passages) != 1:
                reject("the explicit cue must identify one cited passage")

        edge = edges.get(pair)
        if edge is None:
            edge = {"from": origin, "to": target, "kind": "structure", "quotes": evidence,
                    "contextual": True, "minor": True}
            document["links"].append(edge)
            edges[pair] = edge
        edge["reading_flow"] = {
            "function": function, "direction": [origin, target], "why": reason.strip(),
            "quotes": evidence, "support": support,
        }
        if support == "explicit":
            edge["reading_flow"]["cue"] = {
                "text": cue.strip(),
                "first_line": cue_passages[0]["first_line"],
                "last_line": cue_passages[0]["last_line"],
            }
