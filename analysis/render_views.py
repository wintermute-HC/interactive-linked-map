"""Put one checked context map in both offline v1.2.0 HTML views."""

import argparse
import hashlib
import json
import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile


VIEWS = ("2D.html", "3D.html")
DATA_BLOCK = re.compile(r"(?<=/\*MAP_DATA_BEGIN\*/).*?(?=/\*MAP_DATA_END\*/)", re.DOTALL)
DEMO_BADGE = {"公開用見本（架空論文）", "Public demo (fictional paper)"}


def load_map(path):
    document = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(document, dict) or document.get("format") != "interactive-linked-map/1":
        raise ValueError("expected an interactive-linked-map/1 JSON object")
    context = document.get("context_analysis")
    if not isinstance(context, dict) or context.get("format") != "ilm-context-analysis/1":
        raise ValueError("run analyze_context_20261209.py first")
    if (not isinstance(document.get("paper"), dict)
            or not document["paper"].get("title")
            or not isinstance(document.get("nodes"), list) or not document["nodes"]
            or not isinstance(document.get("sections"), list)
            or not isinstance(document.get("links"), list)
            or document.get("lang") not in {"ja", "en"}):
        raise ValueError("the context map needs a title, language, nodes, sections, and links")
    return document


def view_html(template, document, payload):
    blocks = list(DATA_BLOCK.finditer(template))
    if len(blocks) != 1:
        raise ValueError("expected one map data block in each HTML template")
    demo = json.loads(blocks[0].group())
    if (demo.get("paper", {}).get("badge") not in DEMO_BADGE
            and demo.get("paper", {}).get("badge") != "架空論文・解析試作"):
        raise ValueError("use the unmodified public v1.2.0 sample ZIP as the template")
    html, count = DATA_BLOCK.subn(lambda _: payload, template)
    if count != 1 or json.loads(DATA_BLOCK.search(html).group()) != document:
        raise ValueError("could not verify the embedded map")
    controls = Path(__file__).with_name("view_analysis_controls.js").read_text(encoding="utf-8")
    if controls in html:
        return html
    html, count = re.subn(r"<script>\s*\(\(\) => \{\s*const box=document\.createElement\('section'\);"
                          r"\s*box\.id='analysis-controls';.*?</script>",
                          lambda _: "<script>\n" + controls + "\n</script>", html, flags=re.DOTALL)
    if count != 1:
        raise ValueError("could not find the v1.2.0 analysis controls")
    return html


def build_views(source, template_zip, output):
    inputs = {source.resolve()}
    if template_zip is not None:
        inputs.add(template_zip.resolve())
    if output.resolve() in inputs:
        raise ValueError("choose an output path separate from the input files")
    document = load_map(source)
    payload = json.dumps(document, ensure_ascii=False, separators=(",", ":"))
    payload = payload.replace("<", r"\u003c").replace("\u2028", r"\u2028").replace("\u2029", r"\u2029")
    if template_zip is None:
        directory = Path(__file__).resolve().parent.parent / "demo"
        templates = {name: (directory / name).read_text(encoding="utf-8") for name in VIEWS}
    else:
        with ZipFile(template_zip) as archive:
            if sorted(archive.namelist()) != sorted(VIEWS):
                raise ValueError("the template ZIP must contain exactly 2D.html and 3D.html at its root")
            templates = {name: archive.read(name).decode("utf-8") for name in VIEWS}
    pages = {name: view_html(template, document, payload) for name, template in templates.items()}

    with NamedTemporaryFile(dir=output.parent, prefix=".ilm-", suffix=".zip", delete=False) as temporary:
        temporary_path = Path(temporary.name)
    try:
        with ZipFile(temporary_path, "w", ZIP_DEFLATED) as result:
            for name, html in pages.items():
                result.writestr(name, html)
        with ZipFile(temporary_path) as result:
            if result.testzip() is not None:
                raise ValueError("output ZIP failed its integrity check")
        os.replace(temporary_path, output)
    finally:
        temporary_path.unlink(missing_ok=True)
    print(f"2 offline views ready: {output} ({hashlib.sha256(output.read_bytes()).hexdigest()})")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True, help="context map from analyze_context_20261209.py")
    parser.add_argument("--templates", type=Path, help="optional public v1.2.0 sample ZIP; defaults to the current demos in the repository")
    parser.add_argument("--out", type=Path, required=True, help="output ZIP containing 2D.html and 3D.html")
    args = parser.parse_args()
    try:
        build_views(args.data, args.templates, args.out)
    except (OSError, ValueError, KeyError, BadZipFile) as error:
        parser.exit(1, f"Could not build offline views: {error}\n")


if __name__ == "__main__":
    main()
