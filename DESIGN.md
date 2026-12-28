# PWAP design system

Status: implementation contract for the static Personal Workspace PWA.

## Product intent

PWAP is a private, local-first workspace for bookmarks, prompt templates, reusable skills and an app catalog. The design is intentionally quiet: content and retrieval take priority over decoration. The interface must remain quick to scan, comfortable with a keyboard and usable with touch.

The design must not introduce a framework, build step, remote font, analytics, backend, or runtime dependency. Saved records remain in the current browser profile and site origin. Theme and language remain user preferences, not account state.

## Visual principles

1. **Purpose over ornament.** Every surface, border and animation must explain structure, state or action.
2. **Monochrome first.** Surfaces and text establish hierarchy through luminance, spacing and weight.
3. **One active accent.** Exactly one accent role is active at a time. The default is blue; violet, mint and amber are supported through the root `data-accent` attribute. Danger remains a semantic status color, not a second decorative accent.
4. **List before grid.** The compact list is the default. Grid is optional and uses the same border, spacing and radius system.
5. **Local-first and portable.** No item content is sent to a server. Backups remain user-controlled JSON files.
6. **Progressive enhancement.** The app shell is static and cacheable. Workspace operations require JavaScript; with JavaScript disabled, a clear explanation is shown instead of a broken empty interface.

## Color tokens

The canonical semantic tokens are declared by each `:root[data-style]` palette block and its `[data-theme="dark"]` counterpart in `index.html`. Existing component variables are compatibility aliases only.

| Token | Dark | Light | Role |
|---|---|---|---|
| `--pw-canvas` | `#000000` | `#ffffff` | Application canvas |
| `--pw-surface` | `#080808` | `#f7f7f7` | Inputs and quiet surfaces |
| `--pw-surface-raised` | `#111111` | `#eeeeee` | Raised controls and groups |
| `--pw-surface-overlay` | `#151515` | `#ffffff` | Palette and dialogs |
| `--pw-text-primary` | `#f5f5f5` | `#171717` | Primary text |
| `--pw-text-secondary` | `#a3a3a3` | `#525252` | Body text |
| `--pw-text-muted` | `#858585` | `#686868` | Secondary labels |
| `--pw-accent` | `#9dc2ff` | `#245fba` | Active accent |
| `--pw-danger` | `#e0a0a0` | `#b91c1c` | Destructive and error states |

The default accent is blue. Set `data-accent="violet"`, `data-accent="mint"` or `data-accent="amber"` on the root HTML element to select another curated accent. A custom accent override must also provide `--pw-accent-contrast`, `--pw-accent-soft` and `--pw-accent-line`; the contrast token is used on filled primary actions.

Normal text is validated at 4.5:1 or better against the canvas and input surface. The filled accent action is validated at 4.5:1 or better. Focus indicators are validated at 3:1 or better against the canvas. Do not use muted text for essential instructions or values.

## Typography

The app uses system-native UI typography. No font is downloaded.

| Token | Value | Use |
|---|---|---|
| `--pw-type-caption` | 11px | Metadata and compact labels |
| `--pw-type-body` | 13px | Controls and body copy |
| `--pw-type-section` | 16px | Section-level emphasis |
| `--pw-type-display` | clamp(29px, 3vw, 38px) | Page and detail headings |

Use weight and spacing before introducing a new size. Long-form prompt and instruction content is constrained to approximately 75 characters per line. Code, commands and keyboard shortcuts use the platform monospace stack.

## Spacing, density and shape

Spacing follows a 4px base grid:

| Token | Value |
|---|---:|
| `--pw-space-1` | 4px |
| `--pw-space-2` | 8px |
| `--pw-space-3` | 12px |
| `--pw-space-4` | 16px |
| `--pw-space-5` | 20px |
| `--pw-space-6` | 24px |
| `--pw-space-7` | 32px |
| `--pw-space-8` | 40px |
| `--pw-space-9` | 48px |
| `--pw-space-10` | 64px |

Interactive targets use a minimum 44px control height. Action buttons and navigation controls are capsule-shaped; icon-only controls are circular. Inputs and content surfaces use the active visual preset's radius tokens. The default list separates records with a hairline border. Grid cards use the active card radius and a restrained border, without decorative shadows.


## Shell layout, navigation and responsive panels

The application shell uses one shared geometry contract. The header is 60px high, the global status footer is 36px high, the desktop navigation rail is 248px, and the overview rail is 320px. The content region grows between the rails and is capped at 1680px. At widths up to 1200px the left rail compresses to 224px; at 1024px and below the overview rail becomes a right-side drawer; at 700px and below both rails become independent off-canvas drawers and the content uses a 16px horizontal gutter.

| Shell token | Value | Purpose |
|---|---:|---|
| `--pw-header-height` | 60px | Sticky top navigation |
| `--pw-footer-height` | 36px | Persistent connection/storage status |
| `--pw-sidebar-left` | 248px / 224px compact | Category navigation |
| `--pw-sidebar-right` | 320px | Overview, statistics and recent items |
| `--pw-layout-max` | 1680px | Maximum shell width |
| `--pw-page-gutter` | `clamp(24px, 3vw, 48px)` | Desktop content inset |

The left drawer enters from the left; the overview drawer enters from the right. Only one drawer is open at a time. Both close with Escape or backdrop activation, restore focus to the invoking control, lock background scrolling while open, and trap keyboard focus. The right rail remains in the same DOM location so its statistics and recent-item actions retain one source of truth. The footer distinguishes network availability from data storage: records remain local to the current browser profile in both online and offline states.

The footer, panels and header respect safe-area insets. Motion uses the shared 200ms ease curve and is disabled for users who request reduced motion. The mobile app shell reserves room for the bottom status area rather than allowing drawers to cover it.

## Motion and interaction

Motion communicates a state change, not decoration. The normal transition range is 160–200ms with the shared ease curve. Avoid spring, parallax and continuously animated decoration. Every motion rule must respect `prefers-reduced-motion: reduce`; reduced motion disables non-essential transitions and animation.

Focus is always visible with the active accent. Native buttons, links, inputs, selects and textareas are preferred. Dialogs must name themselves, expose `aria-modal`, move focus into the dialog on open, keep Tab navigation inside, close with Escape and restore focus on close. A destructive action requires confirmation.

## Component states

| Component | Default | Hover | Focus | Disabled |
|---|---|---|---|---|
| Primary button | Filled active accent with contrasting text | Slight brightness change | Visible accent ring | Reduced opacity; no pointer affordance |
| Secondary button | Raised neutral surface and hairline border | Surface lifts one tone | Visible accent ring | Reduced opacity |
| Navigation item | Quiet text and no fill | Raised neutral surface | Visible accent ring | Not applicable |
| Active navigation | Accent-soft surface and accent edge indicator | Stable active state | Visible accent ring | Not applicable |
| Text field | Quiet surface and neutral border | Neutral border emphasis | Accent border and ring | Native disabled state |
| Record row | Transparent surface and divider | Subtle neutral surface | Accent ring on the focused row | Not applicable |
| Destructive action | Semantic danger treatment | Stronger border, no extra decoration | Accent focus ring | Reduced opacity |

Hover is supplementary. All card actions remain visible on touch devices. Keyboard navigation includes the command palette, category switching, J/K movement, Enter to open, ? for help and undo/redo shortcuts.

## PWA behavior

- Cache the app shell and required icons with the service worker. Increment the cache version whenever shell assets change.
- Keep the cached shell visually consistent with the online shell.
- Show offline status without blocking the workspace.
- Update the browser `theme-color` meta value when the active theme changes.
- Do not surface the install action on first visit. Hold the browser install event until at least two records exist. The user can dismiss the offer; dismissal is stored locally.
- Keep icon artwork inside the central 80% safe area for maskable use and provide opaque backgrounds for platform compatibility.
- Respect safe-area insets in standalone mode.

## Privacy and data safety

Records remain under `workspace.v1` in localStorage. Editor drafts remain separately stored under `workspace.drafts.v1`. The app does not synchronize between devices. The storage event only coordinates tabs on the same origin. Search-provider actions send only the query typed by the user. Imported external URLs must remain HTTP or HTTPS.

Do not rename the established storage keys or silently transform the backup format. Import replacement, reset and deletion remain confirmed or undoable. Undo/redo remains scoped to the current tab.

## Validation contract

Run `python3 scripts/validate.py` before merging. CI also extracts inline scripts and runs Node syntax checks. The validator checks required assets, manifest paths and icon dimensions, CSS structure, required tokens, theme contrast ratios, single-accent aliases, focus styles, reduced-motion support, target sizing, runtime dependency boundaries, language/theme synchronization, install gating, service-worker cache version and offline shell assets.

This file is the contributor-facing design contract. Change the tokens here and in the central CSS block together; component styles should use tokens or the legacy aliases, not invent new theme colors.


## Standardized visual systems

The gallery contains six design systems, each with light and dark modes and the same semantic token contract:

| System | Design language | Surface and elevation | Typography / shape |
|---|---|---|---|
| **Vercel** | Restrained monochrome, developer-first | Hairline borders, minimal shadows | System sans, compact 7–8px radii |
| **Neuromorph** | Tactile soft UI | Paired highlights and recessed surfaces | System sans, 14–18px radii |
| **AMOLED** | True-black OLED dark mode | Pure black canvas, near-black surfaces, no decorative shadows | System sans, compact 8–10px radii |
| **Layered** | Structured elevation | Distinct canvas, surface, raised and overlay levels | System sans, 10–14px radii |
| **GitHub** | Primer-inspired developer UI | Neutral borders, compact rows and restrained blue actions | System sans, 6px radii |
| **Apple** | Native platform restraint | Soft translucent top bar and gentle elevation | Native system font stack, 12–16px radii |

Vercel is the default for new workspaces. All six systems share one token schema for canvas, surfaces, text ramp, one active accent, semantic danger, borders, shadows and control geometry. Components must not introduce their own palette or hard-coded theme colors.

Both modes are checked for WCAG AA text and primary-action contrast (4.5:1) and focus-indicator contrast (3:1). Palette definitions are embedded as JSON in the static HTML and generate CSS variables. No remote fonts, frameworks, build step or runtime dependencies are introduced.

The selected system is stored as the `style` preference under the existing `workspace.v1` key, exported with JSON backups and restored on import. Existing preferences from the previous gallery are mapped to the nearest supported system without changing user records.
