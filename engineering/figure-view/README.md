# figure-view

Render any figure to a PNG an agent can look at, and view figures enlarged in the terminal.

- `scripts/render_figure.py`: HTML diagram pages, SVG, PNG, JPG, GIF and WebP to a cached PNG, using a
  local Chrome, Chromium or Edge in headless mode with page scripts blocked.
- `scripts/view_figure.py`: a terminal viewer with zoom (100 to 800%), wheel zoom at the pointer, drag and
  arrow-key pan, fit, open in browser. Works in terminals with the Kitty graphics protocol (kitty, Ghostty,
  WezTerm, Konsole, herdr); elsewhere it prints the PNG's path.
- `assets/enlarge-controls.html`: CSS-only zoom buttons for the browser view of HTML diagrams.

Standard-library Python 3.9 or later. No install step: run the scripts from the skill folder.

## Use

```bash
python3 scripts/render_figure.py /tmp/architecture.html --json   # {"png": ..., "width": ..., "height": ...}
python3 scripts/view_figure.py /tmp/architecture.html            # view it enlarged here
python3 scripts/view_figure.py --follow                          # a viewer that waits for figures
python3 scripts/view_figure.py --send /tmp/chart.png --json      # switch the running viewer
```

| Input | Action |
| --- | --- |
| `[ - ]` `[ + ]`, `+` `-`, wheel at the pointer | Zoom from fit (100%) to 800% |
| `[ Fit ]`, `0`, double-click | Back to fit (double-click toggles fit and 200%) |
| Drag, arrows, `h j k l` | Pan |
| `[ Open in browser ]`, `o` | The original file in the default browser |
| `[ Close ]`, `q`, Esc | Close |

Settings: `--browser` or `FIGURE_VIEW_BROWSER` picks the browser; `FIGURE_VIEW_MAX_PIXELS` caps the PNG
(default 4000000); `FIGURE_VIEW_HOME` moves the cache and viewer state (default `~/.cache/figure-view`).

## Wiring it into a harness

The viewer needs no harness. To open figures from link clicks, a harness needs two steps:

1. Run `view_figure.py --send <figure> --json`. Exit `2` means the link is not a figure it takes: let the
   harness's usual opener have it.
2. If the result says `"viewer_running": false`, start its `viewer_command` (`view_figure.py --follow`) in a
   new pane beside the session. Otherwise the running viewer has already switched to the figure.

### Herdr

In the Herdr desktop app, a personal mod can route Cmd+clicks on figure links to the viewer. Create
`~/.config/herdr-app/mods/figure-view/` with a `mod.json` that declares a file link rule such as
`(?i)\.(html?|svg|png|jpe?g|gif|webp)$`, and a `link.js` whose `handleLink` runs the two steps above:
`--send` first, then, when no viewer is running, the app command `pane.split` (direction `right`, the clicked
`source.pane`, `argv` set to `viewer_command`). Keeping the new pane's id in `localStorage` lets later clicks
focus it with `pane.focus`. Check the mod with `herdr-app check`; Herdr's own pane zoom (Cmd+Shift+Enter)
fills the window. Herdr's mod guide (`~/.config/herdr-app/AGENTS.md`) documents `handleLink` and the
commands.
