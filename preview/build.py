"""Build the browser demo from the desktop panel and public example drafts."""

import argparse
import json
import re
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parents[1]
PREVIEW = ROOT / "preview"
PANEL = ROOT / "src" / "channel_newsroom" / "static"
PANEL_ASSETS = ("labels.js", "panel.js", "panel.css")
TRANSPORT = "panel-transport.js"
DEMO = "demo.js"
PUBLISHED = {"index.html", DEMO, *PANEL_ASSETS}
POLICY = (
    "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
    "font-src 'self'; connect-src 'none'; base-uri 'none'; form-action 'none'"
)


def build(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    unexpected = {path.name for path in output.iterdir()} - PUBLISHED
    if unexpected:
        raise ValueError(
            f"Use a fresh output directory. Unexpected files: {sorted(unexpected)}"
        )

    html = (PANEL / "panel.html").read_text(encoding="utf-8")
    head = (
        '<head>\n  <meta http-equiv="Content-Security-Policy" '
        f'content="{POLICY}">\n  <meta name="referrer" content="no-referrer">'
    )
    if html.count("<head>") != 1:
        raise ValueError("The panel template must have a single <head>")
    html = html.replace("<head>", head)

    for asset in (TRANSPORT, *PANEL_ASSETS):
        reference = rf'\b(src|href)="/?{re.escape(asset)}"'
        target = DEMO if asset == TRANSPORT else asset
        html, replacements = re.subn(reference, rf'\1="./{target}"', html)
        if replacements != 1:
            raise ValueError(f"The panel template must reference {asset} exactly once")

    example_source = json.loads(
        (ROOT / "examples" / "drafts.json").read_text(encoding="utf-8")
    )
    examples = []
    for label, entry in zip(("previewLibrary", "previewBus"), example_source, strict=True):
        example = {key: entry[key] for key in ("title", "source_url", "body")}
        examples.append(
            {**example, "titleKey": label + "Title", "bodyKey": label + "Body"}
        )
    adapter = (PREVIEW / DEMO).read_text(encoding="utf-8")
    if adapter.count("/* EXAMPLES */ []") != 1:
        raise ValueError("The demo adapter must have one example placeholder")
    adapter = adapter.replace("/* EXAMPLES */ []", json.dumps(examples))

    for asset in PANEL_ASSETS:
        copyfile(PANEL / asset, output / asset)
    (output / DEMO).write_text(adapter, encoding="utf-8")
    (output / "index.html").write_text(html, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", nargs="?", type=Path, default=ROOT / "dist" / "preview")
    build(parser.parse_args().output)
