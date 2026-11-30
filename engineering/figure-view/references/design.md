# figure-view: design, security and platform notes

## How a click flows

```mermaid
sequenceDiagram
  participant P as Person
  participant A as Herdr app
  participant L as link.js
  participant O as open.py
  participant V as viewer.py (pane)
  P->>A: Cmd+click file:///tmp/arch.html
  A->>L: handleLink({link, source})
  L->>O: python3 open.py <path> --pane <clicked pane>
  O->>A: pane.split right (argv viewer.py), pane.rename, pane.focus
  O-->>L: exit 0 at once ("handled")
  O->>O: detached child renders PNG (cached)
  O->>V: current.json {source, png}
  V->>V: Kitty graphics: transmit once, place with a crop rect
```

- `link.js` claims only local `file:` links with a figure extension (`mod.json` rule plus a second check in
  code). Anything else returns `"pass"`, so the next mod or the system opener gets it.
- `open.py` exits `2` for links it will not take (missing, too large, remote): `link.js` passes those on.
- Rendering runs in a detached child, so the handler answers well inside the app's 30-second limit and the
  pane shows "Rendering…" at once.
- One viewer pane is reused: `viewer.json` (the viewer's pid) and `pane.json` (the app pane) let `open.py`
  focus it instead of splitting again. They are separate files so the two processes never race on one.
- The viewer polls `current.json` and the source file's mtime, so a figure that is rewritten redraws itself.

## Rendering

- HTML diagram pages: the largest inline `<svg>` (by viewBox area) is lifted into a wrapper page with the
  page's Google Fonts links and `--color-paper` background, then shot with headless Chrome or Edge.
  Pages without an SVG are shot whole inside a sandboxed iframe.
- SVG files go through an `<img>` in the same wrapper; PNG is used as is; JPG, GIF and WebP go through `sips`.
- Every render is capped at 4 megapixels (device scale up to 2x). Herdr refuses an image whose decoded RGBA
  exceeds 16 MiB, and a 4096 x 1712 render does.
- Cache key: path, size, mtime and a render version, under `~/.local/state/figure-view/cache/`.

## Viewer design choices

| Choice | Why |
| --- | --- |
| Toolbar: zoom out, zoom %, zoom in, Fit, Full pane, Open in browser, Close | The common lightbox toolbar ([Great Docs lightbox](https://posit-dev.github.io/great-docs/user-guide/lightbox.html)): zoom steps, the current level, reset to fit |
| Fit on open, steps 100 to 800%, never below fit | Zoom is for detail; below fit only adds empty space. Capped at 4 screen px per image px |
| Wheel zooms at the pointer, drag and arrows pan, double-click toggles fit / 200% | The point under the pointer stays put; every action has a key |
| Pan clamped so the figure always covers the frame | No panning into emptiness |
| Fixed-width zoom label | Buttons never move under the pointer as the number changes |
| Text labels, not icons; adaptive toolbar | Labels beat icons for rare actions; narrow panes shorten labels, then drop Open and Full; Close always stays |
| Buttons hit-test the toolbar row and the rule below it | At least 24 px tall ([WCAG 2.2 SC 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum)) |
| Immediate "Rendering…" state, errors in the pane and as an app notification | Feedback within the click |

## Security model

Clicked URLs come from arbitrary terminal output, so nothing in them is trusted
([OSC 8 hyperlink spec, Security](https://gist.github.com/egmontkob/eb114294efbcd5adb1944c9f3cb5feda);
crafted links reached command execution in [GHSA-cw69-wm67-5pv8](https://github.com/ghostty-org/ghostty/security/advisories/GHSA-cw69-wm67-5pv8)).

- Only a modified click opens anything, never a plain click.
- `file:` only; host empty, `localhost` or this machine; absolute path; regular file; figure extension;
  at most 64 MB. Remote terminals' links are passed on.
- No shell anywhere: every command is an argv list.
- The browser runs headless with a throwaway profile. The wrapper page carries
  `Content-Security-Policy: script-src 'none'`, and non-diagram pages load in an `<iframe sandbox>`, so a
  clicked page never runs script. Chrome's `--blink-settings=scriptEnabled=false` would be simpler, but it
  stops headless `--screenshot` from writing a file.

## Platform notes found the hard way

- **Herdr app vs herdr TUI.** The app handles terminal link clicks with app mods (`link.js` plus
  `mod.json` `link_handlers`, selected by the layout's root `link_handlers`). herdr-core plugin
  `[[link_handlers]]` only fire in the TUI client, and panes split through the `herdr` CLI do not appear in
  the app window. Use `herdr-app do pane.split` from the app side.
- **Modifier.** In the app on macOS a link handler runs on Cmd+click. Ctrl+click goes to the system opener.
- **Image data needs a placement before a screen clear.** Herdr drops transmitted image data that has no
  placement when the screen is cleared (`CSI 2J`). The viewer clears before transmitting and afterwards
  only erases its text rows.
- **Image ids are not per pane.** Each viewer uses an id derived from its pid.
- **No pixel size.** Panes report 0 x 0 pixels in `TIOCGWINSZ` and do not answer `CSI 16 t`, so the viewer
  assumes a 1:2 cell. Fit and crop math only need the ratio.
- **A failed placement must not trigger a redraw.** The viewer reports a refused placement once; retrying
  on every redraw floods the log.

## Testing without clicking

- `python3 open.py /tmp/fig.html --pane <pane id>` runs exactly what a click runs (`herdr-app ls` lists pane ids).
- `hc keys <terminal> = right q` drives the viewer; `hc read <terminal>` shows its toolbar text.
- `herdr-app shot /tmp/shot.png` captures the app's own frame, images included, with no screen-recording
  permission. Look at it before claiming the figure renders.
