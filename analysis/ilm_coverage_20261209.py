"""Find manuscript units to check without dropping short lines."""
import re

END = re.compile(r'[。！？!?]+[」』”’"）)]*|\.+[」』”’"）)]*(?=\s|$)')
ABBR = re.compile(r'(?:\b(?:fig|figs|eq|eqs|sec|secs|dr|mr|mrs|ms|prof|no|vs|e\.g|i\.e|et al)|(?:^|\s)[A-Z])\.$', re.I)
SECTION = re.compile(r'^(?:#{1,6}\s+)?(?:\d+(?:\.\d+)*(?:[.)])?\s+)?(?:要旨|概要|抄録|はじめに|序論|背景|方法|結果|考察|結論|まとめ|付録|謝辞|abstract|introduction|background|methods?|results?|discussion|conclusions?|appendix|acknowledg(?:e)?ments?)$', re.I)
BIB = re.compile(r'^(?:#{1,6}\s+)?(?:参考文献|引用文献|文献一覧|references|bibliography)$', re.I)
CITATION = re.compile(r'^(?:\[\d+\]|\d+[.)])\s+')


def units(raw, norm, paper_title="", section_titles=(), exclusions=(), refs=()):
    title = norm(paper_title)
    headings = {norm(t) for t in section_titles if t}
    permitted = {norm(t) for t in exclusions if t}
    references = {norm(str(t)) for t in refs if t}
    output, paragraph = [], []
    in_bibliography = False

    def append_unit(text, first, last):
        text = text.strip()
        if text and norm(text) not in permitted and norm(text) not in references:
            output.append({"text": text, "first_line": first, "last_line": last})

    def flush():
        if not paragraph:
            return
        text = " ".join(line for _, line in paragraph)
        cursor = 0
        for match in END.finditer(text):
            stop = match.end()
            if text[match.start()] == "." and ABBR.search(text[:stop]) and text[stop:].strip():
                continue
            if re.match(r'^\s*\[\d+\]', text[stop:]):
                continue
            append_unit(text[cursor:stop], paragraph[0][0], paragraph[-1][0])
            cursor = stop
        append_unit(text[cursor:], paragraph[0][0], paragraph[-1][0])
        paragraph.clear()

    first_content = True
    for number, line in enumerate(raw.splitlines(), 1):
        text = line.strip()
        if not text:
            flush()
            continue
        key = norm(text)
        is_title = first_content and title and (key == title or key.startswith(title + "(") and key.endswith(")"))
        first_content = False
        labeled_heading = SECTION.fullmatch(text) or key in headings
        if BIB.fullmatch(text):
            flush()
            in_bibliography = True
        elif is_title or labeled_heading:
            flush()
            in_bibliography = False
        elif key in permitted or key in references:
            flush()
        elif in_bibliography and CITATION.match(text):
            flush()
        else:
            paragraph.append((number, text))
    flush()
    return output


def check(units_to_check, nodes, norm):
    by_node = [(node["id"], [norm(q["text"]) for q in node.get("quotes", [])]) for node in nodes]
    return [{**entry, "nodes": [node_id for node_id, quotes in by_node
             if any(norm(entry["text"]) in quote for quote in quotes)]} for entry in units_to_check]
