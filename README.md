# PWAP — Personal Workspace

A fast, bilingual (Czech / English) personal workspace for bookmarks, prompt templates, reusable skills and an app catalog.

**Static PWA · no build step · no runtime dependencies · local-first · offline-capable · GitHub Pages**

## Product principles

- **Private by default:** workspace records stay in the current browser and site origin. The app does not upload saved content to a server.
- **Portable data:** full JSON backup and restore, including workspace preferences. Previous item-only exports remain supported.
- **Small surface area:** plain HTML, CSS and JavaScript; no framework, bundler, backend or runtime dependency.
- **Keyboard first, touch ready:** command palette, category shortcuts, focus management and large mobile targets.
- **Progressive enhancement:** online-first updates with a cached app shell for offline use.

## Features

- Four editable libraries: Bookmarks, Prompts, Skills and App Catalog.
- Full-page item detail and editing inside the workspace; no item-view or item-edit modal.
- Automatic local draft recovery for new and edited records, including long prompts and instructions. Drafts are stored separately from the main library and are cleared on explicit cancel or successful save.
- Browser back / forward navigation between the library, detail pages and edit pages.
- Per-category search, favorites, sorting and persistent filters.
- Global fuzzy search and command palette (Ctrl/⌘ + K).
- Explicit web search from the command palette with Google and DuckDuckGo (opens in a new tab).
- Undo / redo for content changes (Ctrl/⌘ + Z, Ctrl/⌘ + Shift + Z).
- Keyboard help (?), card navigation (J / K) and category switching (1 to 4).
- Czech / English interface and a selectable visual-style gallery with six standardized systems in light and dark modes.
- Full JSON backup and restore, including interface preferences.
- Import validation, HTTP(S)-only external links and a 5 MB file-size limit.
- Cross-tab synchronization for the same site origin.
- Installable PWA with app shortcuts, offline app shell and update notification.
- Responsive layout, 44px touch targets, iOS safe-area support, visible accent focus, reduced-motion support and a compact list / optional grid view.
- Tokenized appearance system with six standardized visual systems, each with light and dark modes, native/system typography options and validated contrast.
- Install offer shown only after the workspace contains at least two records; the offer can be dismissed locally.
- Visual style selection is saved in local preferences and included in workspace backup/restore.

## Run locally

Service workers require HTTPS or localhost. From the project root:

~~~bash
python -m http.server 8080
~~~

Open http://localhost:8080/.

## Deploy to GitHub Pages

1. Open **Settings → Pages**.
2. Set **Build and deployment → Source** to **GitHub Actions**.
3. Push to main. The workflow validates the static app and deploys the repository root.
4. Open the published URL shown in the Pages settings or Actions deployment summary.

No Node build, bundler, server, secrets or repository-specific configuration is required. The initial Pages source setting must be enabled once in repository settings.

## Data and privacy

All workspace records stay in this browser's localStorage under workspace.v1. The app does not send saved records to a server. Data is scoped to the current browser profile and site origin; it does not automatically sync between devices. Choosing a web-search action sends only the typed search query to the selected search provider; saved workspace records are not included.

- Export a backup JSON regularly, especially before clearing browser data or changing devices.
- Import replaces the current workspace after confirmation. The operation can be undone in the current tab.
- Undo / redo history is in memory and applies to item changes in the current tab.
- Other open tabs on the same origin synchronize when one tab saves.
- Clearing browser site data also clears the locally stored workspace.
- Imported links are restricted to HTTP and HTTPS. Import files are limited to 5 MB.

## Design system

`DESIGN.md` is the contributor-facing design contract. It documents color, typography, spacing, motion, component states, accessibility, PWA behavior and the six standardized visual systems. The implementation uses embedded palette data and CSS tokens so the existing interface remains framework-free.

## Validation

The deployment workflow runs `python3 scripts/validate.py`, checks every style's light/dark contrast, verifies required accessibility and PWA contracts, extracts executable inline JavaScript (excluding embedded JSON data), and checks JavaScript syntax with Node.

Run the static project validator locally:

~~~bash
python3 scripts/validate.py
~~~

## Project structure

~~~text
.
├── index.html
├── manifest.json
├── sw.js
├── favicon.svg
├── icon-192.png
├── icon-512.png
├── icon-512-maskable.png
├── 404.html
├── .nojekyll
├── LICENSE
├── scripts/validate.py
└── .github/workflows/pages.yml
~~~

All app assets use relative paths and hash routing, so the project works from both a repository subpath and a root Pages site.
