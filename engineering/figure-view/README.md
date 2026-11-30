# figure-view

Cmd+click a local figure link in the [Herdr](https://herdr.dev) desktop app and the figure opens enlarged in
a split pane beside the session, instead of the browser. The pane zooms, pans, fits and fills the window.

- Takes `file://` links to `.html`, `.svg`, `.png`, `.jpg`, `.gif` and `.webp` files on this machine.
- HTML diagram pages are rendered sharply with the Chrome, Edge or Chromium already installed.
- One viewer pane is reused; a figure that changes on disk redraws itself.

## Install

Requires the Herdr desktop app on macOS, Python 3.9 or later, and Chrome, Edge or Chromium for HTML and SVG.

```bash
python3 scripts/install_mod.py            # copy to ~/.config/herdr-app/mods/figure-view, then herdr-app check
python3 scripts/install_mod.py --dry-run  # show what would change
python3 scripts/install_mod.py --uninstall
```

The app adds the mod to a personal layout's `link_handlers` the first time it sees it. On a shipped layout,
clone the layout first and add `"figure-view"` to the clone's root `link_handlers`.

## Use

Cmd+click a figure link such as `file:///tmp/architecture.html`. From a shell:

```bash
python3 ~/.config/herdr-app/mods/figure-view/open.py /tmp/architecture.html
```

| Input | Action |
| --- | --- |
| `[ - ]` `[ + ]`, `+` `-`, wheel at the pointer | Zoom from fit (100%) to 800% |
| `[ Fit ]`, `0`, double-click | Back to fit (double-click toggles fit and 200%) |
| Drag, arrows, `h j k l` | Pan |
| `[ Full pane ]`, `z` | Fill the window |
| `[ Open in browser ]`, `o` | The original file in the default browser |
| `[ Close ]`, `q`, Esc | Close the pane |

For the browser view of HTML diagrams, `assets/enlarge-controls.html` adds CSS-only Normal / Fit screen /
2x / 3x controls.

## Files

| Path | What |
| --- | --- |
| `assets/herdr-app-mod/` | The mod: `mod.json`, `link.js`, `open.py`, `figure.py`, `viewer.py` |
| `assets/enlarge-controls.html` | Browser zoom controls for HTML diagrams |
| `scripts/install_mod.py` | Install, check, uninstall |
| `references/design.md` | Click flow, rendering, design choices, security model, platform notes |
| `~/.local/state/figure-view/` | Render cache, log, viewer state (created at runtime) |
