"""Common helpers for the concept-based analysis steps (Interactive Linked Map).
No paper-specific content is contained in this file."""
import json, re, unicodedata, collections

def norm(s):
    """NFKC + remove all whitespace. Used to compare a quotation with the manuscript."""
    return re.sub(r"\s+", "", unicodedata.normalize("NFKC", s))

def load(p):
    return json.load(open(p, encoding="utf-8"))

def save(obj, p):
    json.dump(obj, open(p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

def ms_pos(ms_norm, text):
    """Position of a quotation in the manuscript; quotations not found go to the end."""
    k = norm(text)
    i = ms_norm.find(k)
    return i if i >= 0 else 10**9

def bigrams(s):
    s = norm(s)
    return {s[i:i+2] for i in range(len(s)-1)}

def best_quote(nodes_by_id, a, b, skip_sections=(), excluded=()):
    """Choose the quotation of unit a that shares the most character pairs with unit b."""
    tb = bigrams(nodes_by_id[b]["label"])
    for q in nodes_by_id[b]["quotes"]:
        if q["section"] not in skip_sections:
            tb |= bigrams(q["text"])
    valid = [q for q in nodes_by_id[a]["quotes"]
             if has_relation_evidence(q["text"]) and norm(q["text"]) not in excluded]
    cand = [q for q in valid if q["section"] not in skip_sections] or valid
    if not cand:
        return None
    return max(cand, key=lambda q: len(bigrams(q["text"]) & tb) / (len(bigrams(q["text"]))**0.5 + 1))

def degree(links):
    c = collections.Counter()
    for l in links:
        c.update([l["from"], l["to"]])
    return c


def has_relation_evidence(text):
    """Reject layout markers while preserving meaningful short and mathematical quotations."""
    value = unicodedata.normalize("NFKC", text).strip()
    return any(character.isalpha() for character in value) and not re.fullmatch(
        r"(?:proof|(?:theorem|lemma|proposition)\s+\d+(?:\.\d+)*)[.:]?",
        value, flags=re.IGNORECASE,
    )

def has_distinct_relation_evidence(quotes):
    """Validate at least two materially distinct quotations used together."""
    texts = [q["text"] for q in quotes]
    keys = {norm(text).casefold().strip(" .,:;!?。！？、") for text in texts}
    return len(keys) == len(texts) >= 2 and all(map(has_relation_evidence, texts))


def structural_quotes(nodes_by_id, a, b):
    """Choose distinct evidence with one quotation from each endpoint."""
    for left, right in ((a, b), (b, a)):
        first = best_quote(nodes_by_id, left, right)
        if first is None:
            continue
        alternatives = [q for q in nodes_by_id[right]["quotes"]
                        if has_distinct_relation_evidence([first, q])]
        if alternatives:
            excluded = {norm(q["text"]) for q in nodes_by_id[right]["quotes"] if q not in alternatives}
            second = best_quote(nodes_by_id, right, left, excluded=excluded)
            return [first, second] if left == a else [second, first]
    raise SystemExit(f"STOP: insufficient distinct evidence for structural link {a} - {b}")
