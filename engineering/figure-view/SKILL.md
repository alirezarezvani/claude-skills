---
name: figure-view
description: "Use when an agent delivers a diagram, chart or image file to a person working in the Herdr desktop app, or when the person asks to enlarge, zoom or view figures in the terminal instead of the browser. Installs and drives the figure-view app mod: a Cmd+click on a file:// figure link (html, svg, png, jpg, gif, webp) opens it enlarged in a split pane beside the session, with zoom, pan, fit and full-pane controls. Also adds browser zoom controls to HTML diagrams. Not for drawing the diagram itself."
license: MIT
metadata:
  version: 1.0.0
  author: whatthetaff
  category: engineering
  updated: 2026-12-01
---

# Figure View

Figures an agent produces are only useful if the person can read them. Inline chat previews are small and
cannot be enlarged. This skill makes every delivered figure one click away from a full-size, zoomable view
in a pane beside the session, and keeps a browser fallback for people outside the Herdr app.

Use it for any figure delivered as a file in the Herdr app. Do not use it to design the figure (that is
the diagramming skill's job), for remote SSH terminals (their files are not on this machine), or for
terminals other than the Herdr app (Ghostty, iTerm2, the herdr TUI), where the mod does not load.

## Before starting

Check what the machine already has instead of asking:

```bash
herdr-app status | jq '{layout, errors}'          # the app is running, and which layout is shown
ls ~/.config/herdr-app/mods/figure-view            # the mod is installed
python3 scripts/install_mod.py --dry-run --json   # what an install would change
```

## Modes

- **Deliver a figure** (default): the mod is installed; hand over a figure so it opens enlarged.
- **Install**: copy the mod into the app, check it, confirm the layout routes links to it.
- **Troubleshoot**: a click opens the browser, nothing opens, or the pane stays blank.

## Workflow: deliver a figure

1. Write the figure to a stable absolute path, for example `/tmp/<topic>-architecture.html`. Prefer an
   HTML diagram with an inline SVG, or a PNG; both render sharply.
2. For HTML diagrams, paste [assets/enlarge-controls.html](assets/enlarge-controls.html) into the page
   (style block in `<head>`, controls before the `.diagram-container`) and replace `SLUG` with the
   diagram's slug. These CSS-only Normal / Fit screen / 2x / 3x controls serve the browser view and add no
   script, so diagram validators that reject scripts still pass.
3. In the reply, put the figure's `file://` URL on its own line and say "Cmd+click to view it beside
   this session". Never send only an inline preview.
4. To open it for the person without a click: `python3 ~/.config/herdr-app/mods/figure-view/open.py
   /tmp/<topic>-architecture.html`. It splits the focused pane, or reuses the viewer pane if one is open.

## Workflow: install

1. `python3 scripts/install_mod.py` copies the mod to `~/.config/herdr-app/mods/figure-view`
   (`$HERDR_APP_HOME` if set) and runs `herdr-app check` on it. Exit `0` is clean; `1` lists warnings.
2. The app adds the mod to a personal layout's `link_handlers` on first sight. If the script warns that
   the layout does not list it, the layout is a shipped one: clone it (`herdr-app do layout.clone`) and add
   `"figure-view"` to the clone's root `link_handlers`.
3. Prove it before saying it works: run `open.py` on a real figure with `--pane <id>` from
   `herdr-app ls`, then `herdr-app shot /tmp/shot.png` and look at the picture. Ask the person to
   Cmd+click once, because only a person can click.

Remove it with `python3 scripts/install_mod.py --uninstall`.

## Example

A delivery in the reply, after writing `/tmp/billing-architecture.html` with the enlarge controls:

```markdown
The diagram shows the four billing services and the two queues between them.

file:///tmp/billing-architecture.html

Cmd+click the link to view it beside this session (wheel to zoom, drag to pan, `q` to close).
```

Install and prove it on a fresh machine:

```bash
python3 scripts/install_mod.py --json | jq '{exit_code, warnings}'
PANE=$(herdr-app status | jq -r .focused_pane)
python3 ~/.config/herdr-app/mods/figure-view/open.py /tmp/billing-architecture.html --pane "$PANE"
herdr-app shot /tmp/figure-view-check.png   # look at it: the figure sits right of the session
```

## How it works

`mod.json` claims local figure links; on a Cmd+click the app calls `link.js`, which runs `open.py`. That
validates the path, reuses or splits the viewer pane with `herdr-app do pane.split`, and renders the figure
to PNG in a detached child (headless Chrome for HTML and SVG, capped at 4 megapixels). `viewer.py` draws it
with the Kitty graphics protocol and zooms by changing only the placement's crop rectangle, so the image is
sent once. Links it will not take exit with code 2 and fall through to the next handler or the system opener.

## Viewer controls

| Input | Action |
| --- | --- |
| `[ - ]` `[ + ]`, `+` `-`, wheel at the pointer | Zoom between fit (100%) and 800% |
| `[ Fit ]`, `0`, double-click | Back to fit (double-click toggles fit and 200% at the pointer) |
| Drag, arrows, `h j k l` | Pan; the figure always covers the frame |
| `[ Full pane ]`, `z` | Toggle the pane to fill the window |
| `[ Open in browser ]`, `o` | The original file in the default browser |
| `[ Close ]`, `q`, Esc | Close the pane |

## Troubleshoot

| Symptom | Cause and fix |
| --- | --- |
| A click opens Safari | The layout does not list `figure-view` in `link_handlers`, or the click used Ctrl (in the app on macOS the modifier is Cmd) |
| Nothing opens | `herdr-app status` shows a load error; `~/.local/state/figure-view/figure-view.log` holds the reason |
| Pane opens, image never appears | No Chrome, Edge or Chromium for HTML/SVG, or herdr refused the image; the pane and the log say which |
| Viewer opened from the `herdr` CLI is invisible | Those panes belong to the herdr TUI session; use `open.py`, which drives the app |

Platform details, rendering limits and the security model: [references/design.md](references/design.md).

## Anti-patterns

- **Delivering only an inline image.** Chat previews cannot be enlarged; always give the `file://` URL.
- **Telling the person to Ctrl+click in the Herdr app on macOS.** That goes to the system opener.
- **Splitting panes with the `herdr` CLI from the app.** They exist in the TUI session and never show.
- **Claiming the figure renders without `herdr-app shot`.** Reading the pane's text cannot see images.
- **Editing the shipped layouts or cockpit's own mods.** Clone a layout; leave other mods alone.
- **Rendering with page scripts enabled.** Clicked pages are untrusted; keep the CSP wrapper.

## Proactive Triggers

- An agent writes a diagram, chart or screenshot to a file for the person to read.
- The person squints at or asks to enlarge an inline preview.
- A Cmd+click on a figure opens the browser when the person wanted it beside the session.
- A diagram skill produces HTML that will be viewed both in the terminal and in a browser.
- Several figures are delivered in one session (one reused viewer pane, not a pane per figure).

## Output Artifacts

| Artifact | Where |
| --- | --- |
| Installed mod | `~/.config/herdr-app/mods/figure-view/` |
| Figure file with browser zoom controls | the path given in the reply |
| `file://` link on its own line | the reply |
| Rendered PNG cache and log | `~/.local/state/figure-view/` |
| Install report | `python3 scripts/install_mod.py --json` |

## Related Skills

- `diagramming-processes` and other diagram skills: use them to design the figure; use figure-view to
  deliver it. Not a replacement for either.
- `chart-designer`: use it for chart configs; render the chart to PNG or HTML, then deliver it here.
- `readme-polish`: use it for figures embedded in a README on GitHub; figure-view only covers local viewing.
- `demo-video`: use it for motion; figure-view shows still images and animated GIFs only as a first frame.
