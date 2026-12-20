# Workspace

A bilingual (Czech / English) personal workspace for bookmarks, prompt templates, reusable skills and an app catalog.

**Static PWA · no build step · no runtime dependencies · localStorage · offline support**

## Features

- Four editable libraries: Bookmarks, Prompts, Skills and App Catalog.
- Per-category search, favorites and sort preferences.
- Fuzzy command palette with search across all categories and actions (Ctrl/⌘ + K).
- Undo / redo for content changes (Ctrl/⌘ + Z, Ctrl/⌘ + Shift + Z).
- Keyboard help (?), card navigation (J / K), and quick category switching (1 to 4).
- Czech / English interface and dark / light theme.
- JSON backup and restore, including workspace preferences; older item-only JSON exports remain supported.
- Import validation, safe HTTP(S)-only external links and a 5 MB file-size limit.
- Cross-tab synchronization for the same site origin.
- Installable PWA with app shortcuts, maskable icons, offline app shell and update notification.
- Accessible focus handling and reduced-motion support.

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

All workspace records stay in this browser's localStorage under workspace.v1. The application does not send saved records to a server. Data is per browser and per site origin.

- Export a backup JSON regularly.
- Import restores records and interface preferences. Older item-only JSON exports are also accepted.
- Undo / redo applies to item changes in the current tab.
- Other open tabs on the same origin synchronize when one tab saves.
- Clearing browser site data also clears the locally stored workspace.

Imported links are restricted to HTTP and HTTPS. Import files are limited to 5 MB.

## Validation

The deployment workflow runs python3 scripts/validate.py, checks inline JavaScript syntax with node --check, and checks the service worker before publishing.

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
