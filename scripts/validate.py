#!/usr/bin/env python3
"""Static integrity checks for the Workspace GitHub Pages PWA."""
from __future__ import annotations

import json
import struct
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "index.html", "manifest.json", "sw.js", "404.html", ".nojekyll",
    "favicon.svg", "icon-192.png", "icon-512.png", "icon-512-maskable.png",
]
errors: list[str] = []

for relative in REQUIRED:
    if not (ROOT / relative).is_file():
        errors.append(f"Missing required file: {relative}")

if errors:
    print("\n".join(f"ERROR: {item}" for item in errors))
    sys.exit(1)

manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
for field in ("start_url", "scope"):
    value = manifest.get(field, "")
    if not value.startswith("./") or value.startswith("/"):
        errors.append(f"manifest.json: {field} must be relative to the repository path")
if manifest.get("display") not in {"standalone", "minimal-ui", "fullscreen"}:
    errors.append("manifest.json: app display mode is missing or invalid")

for icon in manifest.get("icons", []):
    src = icon.get("src", "")
    icon_path = ROOT / src.removeprefix("./")
    if not icon_path.is_file():
        errors.append(f"Manifest icon does not exist: {src}")
        continue
    if icon_path.suffix.lower() == ".png":
        data = icon_path.read_bytes()
        if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
            errors.append(f"Invalid PNG icon: {src}")
            continue
        width, height = struct.unpack(">II", data[16:24])
        expected = icon.get("sizes", "")
        if expected != "any" and "x" in expected:
            expected_w, expected_h = (int(part) for part in expected.split("x", 1))
            if (width, height) != (expected_w, expected_h):
                errors.append(f"{src}: expected {expected}, found {width}x{height}")

index_html = (ROOT / "index.html").read_text(encoding="utf-8")

# UX contracts: design system, accessible controls and mobile behavior.
ux_contracts = (
    "viewport-fit=cover",
    "button { border-radius: 999px; }",
    "border-radius: 50%",
    "@media (hover: none) and (pointer: coarse)",
    "env(safe-area-inset-bottom)",
    "body:has(#globalSearch:focus) .layout",
    "grid-template-columns: minmax(190px,1.1fr) minmax(0,1fr) auto",
    'id="itemPage"',
    "openItemPage('detail'",
    "data-page-edit",
    "data-page-cancel",
    "history.state.itemPage",
    "main.item-page-open",
    "const DRAFT_STORAGE_KEY = 'workspace.drafts.v1';",
    "const persistEditorDraft = () =>",
    "getEditorDraft(page)",
    "itemPageDraftStatus",
)
for required in ux_contracts:
    if required not in index_html:
        errors.append(f"index.html is missing UX contract: {required}")

# The list-first experience is the default; grid remains an explicit user choice.
if "view: 'list'" not in index_html or "state.view = stored ? stored.view : 'list';" not in index_html:
    errors.append("index.html: compact list must be the default view.")
if ".items-grid:not(.list-view)" not in index_html:
    errors.append("index.html: optional grid view styling is missing.")
if "openModal('itemModal')" in index_html:
    errors.append("index.html: item details and editor must not open the item modal.")
if "replaceItemPage('detail'" not in index_html:
    errors.append("index.html: saving an item must return to its in-page detail view.")

style_match = re.search(r"<style>(.*?)</style>", index_html, re.S)
if not style_match:
    errors.append("index.html: primary stylesheet is missing.")
else:
    stylesheet = re.sub(r"/\\*.*?\\*/", "", style_match.group(1), flags=re.S)
    if stylesheet.count("{") != stylesheet.count("}"):
        errors.append("index.html: CSS block braces are unbalanced.")


class AssetParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.assets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        keys = []
        if tag == "link":
            keys = ["href"]
        elif tag in {"script", "img", "source"}:
            keys = ["src"]
        elif tag == "video":
            keys = ["poster"]
        for key in keys:
            value = values.get(key)
            if value:
                self.assets.append(value)

parser = AssetParser()
parser.feed(index_html)
for asset in parser.assets:
    if asset.startswith(("#", "data:", "http://", "https://", "//")):
        continue
    path = urlsplit(asset).path
    if not path:
        continue
    local = (ROOT / path.removeprefix("./")).resolve()
    try:
        local.relative_to(ROOT.resolve())
    except ValueError:
        errors.append(f"Asset escapes repository root: {asset}")
        continue
    if not local.is_file():
        errors.append(f"Missing local HTML asset: {asset}")

for expected in ("./manifest.json", "./favicon.svg", "./sw.js"):
    if expected not in index_html:
        errors.append(f"index.html is missing its PWA reference: {expected}")
if "navigator.serviceWorker.register('./sw.js'" not in index_html:
    errors.append("Service worker registration is missing or not relative.")
if "updateViaCache: 'none'" not in index_html:
    errors.append("Early service-worker update bootstrap is missing.")
if "window.location.reload()" not in index_html:
    errors.append("Automatic reload on service-worker controller change is missing.")
for expected in ("palette.web.duckduckgo", "palette.web.google", "data-web-search=\"duckduckgo\"", "data-web-search=\"google\""):
    if expected not in index_html:
        errors.append(f"Web search option is missing: {expected}")
if "https://duckduckgo.com/?q=" not in index_html or "https://www.google.com/search?q=" not in index_html:
    errors.append("Web search provider URLs are missing.")
if "const normalizeSearchText = (value) =>" not in index_html:
    errors.append("Accent-insensitive search normalization is missing.")
if "const tokenPattern = /[\\\\p{L}\\\\p{N}]+/gu;" not in index_html:
    errors.append("Word-bounded fuzzy search is missing.")
if ".normalize('NFD')" not in index_html or ".replace(/\\p{M}/gu, '')" not in index_html:
    errors.append("Unicode diacritic folding is missing.")
if "workspace.v1" not in index_html:
    errors.append("The established localStorage key is missing; existing user data may not migrate.")

sw = (ROOT / "sw.js").read_text(encoding="utf-8")
if "workspace-v12" not in sw:
    errors.append("Service-worker cache version was not bumped.")
for asset in ("./index.html", "./manifest.json", "./icon-192.png", "./icon-512.png"):
    if asset not in sw:
        errors.append(f"Service-worker core cache is missing {asset}.")

if errors:
    print("\n".join(f"ERROR: {item}" for item in errors))
    sys.exit(1)

print("Workspace validation passed.")
print(f"Checked {len(REQUIRED)} required files, {len(manifest.get('icons', []))} manifest icons and {len(parser.assets)} local HTML asset references.")
