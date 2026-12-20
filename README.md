# Workspace

A bilingual (CZ / EN) personal workspace for bookmarks, prompt templates, reusable skills and an app catalog.

**Static PWA · no build step · no dependencies · localStorage · offline support**

## Features

- Bookmarks with descriptions, categories, tags and favorites.
- Reusable prompt templates with model metadata.
- Skills with category and status.
- App catalog with links, pricing and categories.
- Czech / English language switch and dark / light themes.
- Command palette with `Ctrl/⌘ + K`, fuzzy search across items and commands.
- Undo / redo with `Ctrl/⌘ + Z` and `Ctrl/⌘ + Shift + Z`.
- Keyboard shortcuts panel with `?`; `J` / `K` card navigation.
- Per-category filter and sort persistence.
- JSON import and export.
- Installable PWA with 192px, 512px and maskable icons, offline app shell and update notification.

## Run locally

```bash
python -m http.server 8080
```

Open http://localhost:8080/. Service workers require HTTPS or localhost.

## Deploy to GitHub Pages

1. Open **Settings → Pages** in this repository.
2. Set **Build and deployment → Source** to **GitHub Actions** and save.
3. Push to `main`; `.github/workflows/pages.yml` deploys the repository root.
4. Open the published URL shown in Pages settings or the Actions deployment summary.

The workflow uses official GitHub Pages actions. No bundler, Node build, server, or repository secrets are required. The initial Pages setting must be enabled once in repository settings because the connected GitHub integration cannot create the Pages site automatically.

## Data and privacy

Workspace data is stored in this browser's `localStorage` under `workspace.v1`. Saved items are not sent to a server. Data is per browser and per site origin.

- Export JSON regularly to back up important data.
- Import a previous JSON backup to restore it.
- Reset returns the workspace to its sample state after confirmation.

Clearing browser site data also clears the locally stored workspace.

## Project structure

```text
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
└── .github/workflows/pages.yml
```

All app assets use relative paths and hash routing, so the project works from both a repository subpath and a root Pages site.
