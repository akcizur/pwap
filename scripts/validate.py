#!/usr/bin/env python3
"""Static integrity, design-token and accessibility checks for the PWAP PWA."""
from __future__ import annotations

import json
import re
import struct
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
REQUIRED = [
    "index.html", "manifest.json", "sw.js", "404.html", ".nojekyll",
    "favicon.svg", "icon-192.png", "icon-512.png", "icon-512-maskable.png",
    "DESIGN.md",
]
errors: list[str] = []


def fail(message: str) -> None:
    errors.append(message)


def parse_hex(value: str) -> tuple[int, int, int] | None:
    match = re.fullmatch(r"#([0-9a-fA-F]{6})", value.strip())
    if not match:
        return None
    raw = match.group(1)
    return tuple(int(raw[index:index + 2], 16) for index in (0, 2, 4))


def luminance(rgb: tuple[int, int, int]) -> float:
    channels = []
    for value in rgb:
        channel = value / 255
        channels.append(channel / 12.92 if channel <= 0.04045 else ((channel + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast(first: str, second: str) -> float | None:
    a, b = parse_hex(first), parse_hex(second)
    if a is None or b is None:
        return None
    high, low = sorted((luminance(a), luminance(b)), reverse=True)
    return (high + 0.05) / (low + 0.05)


for relative in REQUIRED:
    if not (ROOT / relative).is_file():
        fail(f"Missing required file: {relative}")

if errors:
    print("\n".join(f"ERROR: {item}" for item in errors))
    sys.exit(1)

try:
    manifest = json.loads((ROOT / "manifest.json").read_text(encoding="utf-8"))
except (OSError, json.JSONDecodeError) as error:
    print(f"ERROR: manifest.json is invalid: {error}")
    sys.exit(1)

for field in ("start_url", "scope"):
    value = manifest.get(field, "")
    if not value.startswith("./") or value.startswith("/"):
        fail(f"manifest.json: {field} must be relative to the repository path")
if manifest.get("display") not in {"standalone", "minimal-ui", "fullscreen"}:
    fail("manifest.json: app display mode is missing or invalid")

for icon in manifest.get("icons", []):
    src = icon.get("src", "")
    icon_path = ROOT / src.removeprefix("./")
    if not icon_path.is_file():
        fail(f"Manifest icon does not exist: {src}")
        continue
    if icon_path.suffix.lower() == ".png":
        data = icon_path.read_bytes()
        if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
            fail(f"Invalid PNG icon: {src}")
            continue
        width, height = struct.unpack(">II", data[16:24])
        expected = icon.get("sizes", "")
        if expected != "any" and "x" in expected:
            expected_w, expected_h = (int(part) for part in expected.split("x", 1))
            if (width, height) != (expected_w, expected_h):
                fail(f"{src}: expected {expected}, found {width}x{height}")

index_html = (ROOT / "index.html").read_text(encoding="utf-8")
style_match = re.search(r"<style>(.*?)</style>", index_html, re.S)
if not style_match:
    fail("index.html: primary stylesheet is missing.")
    stylesheet = ""
else:
    stylesheet = re.sub(r"/\*.*?\*/", "", style_match.group(1), flags=re.S)
    if stylesheet.count("{") != stylesheet.count("}"):
        fail("index.html: CSS block braces are unbalanced.")

# Parse the central token blocks without depending on browser rendering.
def token_block(selector: str) -> dict[str, str]:
    match = re.search(re.escape(selector) + r"\s*\{([^}]*)\}", stylesheet)
    if not match:
        fail(f"index.html: missing {selector} token block.")
        return {}
    return {
        name: value.strip()
        for name, value in re.findall(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;]+);", match.group(1))
    }


dark_tokens = token_block(":root")
light_tokens = token_block('[data-theme="light"]')
required_color_tokens = (
    "--pw-canvas", "--pw-surface", "--pw-text-primary",
    "--pw-text-secondary", "--pw-text-muted", "--pw-accent",
    "--pw-accent-contrast",
)
for theme_name, tokens in (("dark", dark_tokens), ("light", light_tokens)):
    for token in required_color_tokens:
        if token not in tokens:
            fail(f"{theme_name} theme is missing {token}.")
    if all(token in tokens for token in required_color_tokens):
        for text_token in ("--pw-text-primary", "--pw-text-secondary", "--pw-text-muted"):
            for surface_token in ("--pw-canvas", "--pw-surface"):
                ratio = contrast(tokens[text_token], tokens[surface_token])
                if ratio is None:
                    fail(f"{theme_name} theme: {text_token} and {surface_token} must use explicit hex colors.")
                elif ratio < 4.5:
                    fail(f"{theme_name} theme: {text_token} contrast on {surface_token} is {ratio:.2f}:1 (needs 4.5:1).")
        cta_ratio = contrast(tokens["--pw-accent"], tokens["--pw-accent-contrast"])
        focus_ratio = contrast(tokens["--pw-accent"], tokens["--pw-canvas"])
        if cta_ratio is None or cta_ratio < 4.5:
            fail(f"{theme_name} theme: accent/CTA contrast is below 4.5:1.")
        if focus_ratio is None or focus_ratio < 3:
            fail(f"{theme_name} theme: focus accent contrast is below 3:1.")

for token in (
    "--pw-font-ui", "--pw-font-mono", "--pw-type-caption", "--pw-type-body",
    "--pw-type-section", "--pw-type-display", "--pw-control-size",
    "--pw-radius-control", "--pw-motion-fast", "--pw-motion-base",
):
    if token not in dark_tokens:
        fail(f"Design token block is missing {token}.")
for number in range(1, 11):
    if f"--pw-space-{number}" not in dark_tokens:
        fail(f"Design token block is missing --pw-space-{number}.")
for token in (
    "--pw-header-height", "--pw-footer-height", "--pw-sidebar-left",
    "--pw-sidebar-right", "--pw-layout-max", "--pw-page-gutter",
):
    if token not in dark_tokens:
        fail(f"Shell layout token block is missing {token}.")

# Category colors are aliases of the one active accent. Danger remains semantic.
for name in ("blue", "green", "yellow", "purple", "pink"):
    if dark_tokens.get(f"--accent-{name}") != "var(--pw-accent)":
        fail(f"Category accent {name} must resolve to the one active --pw-accent token.")
if "system-ui" not in dark_tokens.get("--pw-font-ui", ""):
    fail("The UI font stack must be system-native.")
if re.search(r"@import\s+url\(", stylesheet, re.I):
    fail("Remote CSS imports are not allowed.")

for required in (
    "viewport-fit=cover",
    "env(safe-area-inset-bottom)",
    "min-height: var(--pw-control-size)",
    "outline: 2px solid var(--pw-accent)",
    "@media (prefers-reduced-motion: reduce)",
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
    'id="overviewToggle"',
    'id="rightSidebar"',
    'id="rightDrawerBackdrop"',
    'class="app-footer"',
    "const openRightDrawer = () =>",
    "const closeRightDrawer = () =>",
    "--pw-header-height",
    "--pw-footer-height",
    "--pw-sidebar-left",
    "--pw-sidebar-right",
):
    if required not in index_html and required not in stylesheet:
        fail(f"index.html is missing UX contract: {required}")

if ".right-sidebar.is-drawer-open" not in stylesheet or ".mobile-drawer.show .drawer-panel" not in stylesheet:
    fail("Responsive left/right drawer motion and open states are missing.")
if ".app-footer" not in stylesheet or "footerStatusText" not in index_html:
    fail("Persistent global status footer is missing.")
if "border-radius: var(--pw-radius-pill)" not in stylesheet or "border-radius: 50%" not in stylesheet:
    fail("Action controls must use capsule or circular geometry.")

if "view: 'list'" not in index_html or "state.view = stored ? stored.view : 'list';" not in index_html:
    fail("index.html: compact list must be the default view.")
if ".items-grid:not(.list-view)" not in stylesheet:
    fail("index.html: optional grid view styling is missing.")
if "openModal('itemModal')" in index_html:
    fail("index.html: item details and editor must not open the item modal.")
if "replaceItemPage('detail'" not in index_html:
    fail("index.html: saving an item must return to its in-page detail view.")

if ":focus-visible" not in stylesheet or "outline: 2px solid var(--pw-accent)" not in stylesheet:
    fail("index.html: visible accent focus styles are missing.")
if "@media (prefers-reduced-motion: reduce)" not in stylesheet:
    fail("index.html: reduced-motion support is missing.")
if "aria-live=" not in index_html:
    fail("index.html: live status regions are missing.")
if 'document.documentElement.setAttribute(\'lang\', state.lang)' not in index_html:
    fail("index.html: interface language must update the root lang attribute.")
if "meta[name=\"theme-color\"]" not in index_html or "'#ffffff' : '#000000'" not in index_html:
    fail("index.html: browser theme color must follow the active surface.")
if "<noscript>" not in index_html:
    fail("index.html: a clear no-JavaScript fallback notice is missing.")

if "workspace.v1" not in index_html:
    fail("The established localStorage key is missing; existing user data may not migrate.")
if "workspace.install-dismissed.v1" not in index_html or "savedCount >= 2" not in index_html:
    fail("Install CTA must wait until at least two saved records and support local dismissal.")
if "installDismissBtn" not in index_html or "updateInstallOffer();" not in index_html:
    fail("Install CTA dismiss/refresh behavior is incomplete.")

style_data_match = re.search(r'<script type="application/json" id="stylePresets">(.*?)</script>', index_html, re.S)
if not style_data_match:
    fail("index.html: embedded style preset data is missing.")
    style_presets = {}
else:
    try:
        style_presets = json.loads(style_data_match.group(1))
    except json.JSONDecodeError as error:
        fail(f"index.html: embedded style preset data is invalid: {error}")
        style_presets = {}

expected_styles = {"vercel", "neuromorph", "amoled", "layered", "github", "apple"}
if set(style_presets) != expected_styles:
    fail("Style gallery must contain exactly six standardized design systems.")
if 'data-style="vercel"' not in index_html or "const DEFAULT_STYLE = 'vercel';" not in index_html:
    fail("The default style must be Vercel.")
if "const normalizeStyle = (value) =>" not in index_html or "LEGACY_STYLE_MAP" not in index_html:
    fail("Legacy appearance preferences must migrate to a supported design system.")

for style_id, preset in style_presets.items():
    for token in ("name", "font", "mono", "radiusCard", "radiusControl", "light", "dark"):
        if token not in preset:
            fail(f"{style_id}: missing style property {token}.")
    for mode_name in ("light", "dark"):
        palette = preset.get(mode_name, {})
        for token in ("canvas", "surface", "primary", "secondary", "muted", "accent", "accentContrast"):
            if token not in palette:
                fail(f"{style_id}/{mode_name}: missing palette value {token}.")
        if all(token in palette for token in ("canvas", "surface", "primary", "secondary", "muted", "accent", "accentContrast")):
            for surface in ("canvas", "surface"):
                for text_color in ("primary", "secondary", "muted"):
                    ratio = contrast(palette[text_color], palette[surface])
                    if ratio is None or ratio < 4.5:
                        fail(f"{style_id}/{mode_name}: {text_color} on {surface} fails WCAG AA.")
            cta_ratio = contrast(palette["accent"], palette["accentContrast"])
            focus_ratio = contrast(palette["accent"], palette["canvas"])
            if cta_ratio is None or cta_ratio < 4.5:
                fail(f"{style_id}/{mode_name}: primary action contrast fails WCAG AA.")
            if focus_ratio is None or focus_ratio < 3:
                fail(f"{style_id}/{mode_name}: focus indicator contrast fails 3:1.")

for style_id in expected_styles:
    if f':root[data-style="{style_id}"]' not in stylesheet:
        fail(f"Missing CSS implementation for style {style_id}.")
if 'id="appearanceToggle"' not in index_html or 'id="appearanceModal"' not in index_html:
    fail("The style gallery must have a visible trigger and an accessible dialog.")
if "data-style-select" not in index_html or "aria-pressed" not in index_html:
    fail("Style choices must be interactive and expose their selected state.")
if "state.style = nextStyle" not in index_html or "style: state.style" not in index_html:
    fail("Selected style must be applied and saved locally.")
if "state.style = normalizeStyle(latest.style)" not in index_html:
    fail("Selected style must synchronize across tabs.")
backup_export = index_html[index_html.find("const exportJSON"):index_html.find("const importJSON")]
if "style: state.style" not in backup_export:
    fail("JSON backup export must include the selected visual style.")
if "preferences.style" not in index_html[index_html.find("const importJSON"):]:
    fail("Backup import must restore the selected visual style.")
if "state.style = normalizeStyle(latest.style)" not in index_html:
    fail("Cross-tab synchronization must include the selected visual style.")

if "./manifest.json" not in index_html or "./favicon.svg" not in index_html or "./sw.js" not in index_html:
    fail("index.html is missing a required relative PWA reference.")
if "navigator.serviceWorker.register('./sw.js'" not in index_html:
    fail("Service worker registration is missing or not relative.")
if "updateViaCache: 'none'" not in index_html:
    fail("Early service-worker update bootstrap is missing.")
if "window.location.reload()" not in index_html:
    fail("Automatic reload on service-worker controller change is missing.")

for expected in ("palette.web.duckduckgo", "palette.web.google", 'data-web-search="duckduckgo"', 'data-web-search="google"'):
    if expected not in index_html:
        fail(f"Web search option is missing: {expected}")
if "https://duckduckgo.com/?q=" not in index_html or "https://www.google.com/search?q=" not in index_html:
    fail("Web search provider URLs are missing.")
if "const normalizeSearchText = (value) =>" not in index_html:
    fail("Accent-insensitive search normalization is missing.")
if "const tokenPattern = /[\\p{L}\\p{N}]+/gu;" not in index_html:
    fail("Word-bounded fuzzy search is missing.")
if ".normalize('NFD')" not in index_html or ".replace(/\\p{M}/gu, '')" not in index_html:
    fail("Unicode diacritic folding is missing.")

class AssetParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.assets: list[str] = []
        self.remote_runtime_assets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = dict(attrs)
        keys = ["href"] if tag == "link" else ["src"] if tag == "script" else []
        for key in keys:
            value = values.get(key)
            if not value:
                continue
            if value.startswith(("http://", "https://", "//")):
                self.remote_runtime_assets.append(value)
            else:
                self.assets.append(value)
        if tag in {"img", "source"} and values.get("src"):
            self.assets.append(values["src"])
        if tag == "video" and values.get("poster"):
            self.assets.append(values["poster"])


parser = AssetParser()
parser.feed(index_html)
if parser.remote_runtime_assets:
    fail("Runtime scripts/stylesheets must not load from remote URLs: " + ", ".join(parser.remote_runtime_assets))
for asset in parser.assets:
    if asset.startswith("#") or asset.startswith("data:"):
        continue
    path = urlsplit(asset).path
    if not path:
        continue
    local = (ROOT / path.removeprefix("./")).resolve()
    try:
        local.relative_to(ROOT.resolve())
    except ValueError:
        fail(f"Asset escapes repository root: {asset}")
        continue
    if not local.is_file():
        fail(f"Missing local HTML asset: {asset}")

sw = (ROOT / "sw.js").read_text(encoding="utf-8")
if "workspace-v16" not in sw:
    fail("Service-worker cache version was not bumped to workspace-v16.")
for asset in ("./index.html", "./manifest.json", "./icon-192.png", "./icon-512.png", "./icon-512-maskable.png"):
    if asset not in sw:
        fail(f"Service-worker core cache is missing {asset}.")

if manifest.get("theme_color") != "#ffffff" or manifest.get("background_color") != "#ffffff":
    fail("Manifest theme/background colors must match the default Vercel light canvas.")

if errors:
    print("\n".join(f"ERROR: {item}" for item in errors))
    sys.exit(1)

print("PWAP validation passed.")
print(
    f"Checked {len(REQUIRED)} required files, {len(manifest.get('icons', []))} manifest icons, "
    f"{len(parser.assets)} local HTML asset references and dark/light contrast tokens."
)
