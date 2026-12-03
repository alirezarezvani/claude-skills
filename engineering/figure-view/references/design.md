# figure-view: design, security and terminal notes

## Flow

```mermaid
sequenceDiagram
  participant H as Harness or person
  participant S as view_figure.py --send
  participant F as view_figure.py --follow (pane)
  participant R as render_figure.py
  H->>S: figure path or file:// URL
  S-->>H: {"viewer_running": false, "viewer_command": [...]}
  H->>F: start viewer_command in a pane
  F->>R: render (thread)
  R-->>F: cached PNG
  F->>F: Kitty graphics: transmit once, place with a crop rect
  H->>S: next figure
  S-->>H: {"viewer_running": true}
  F->>R: render the new figure, then switch
```

- `--send` validates the target and writes `current.json` under `~/.cache/figure-view/`; a `--follow`
  viewer polls it and switches figures, so one pane serves a whole session. `viewer.json` holds the running
  viewer's pid, so `--send` can say whether one runs.
- The viewer renders in a background thread and shows "Rendering…" at once; it also re-renders when the
  source file's modification time or size changes.

## Rendering

- HTML diagram pages: the largest inline `<svg>` (by viewBox area) is lifted into a wrapper page with the
  page's Google Fonts links and `--color-paper` background, and shot at 2048 CSS px wide. Pages without an
  SVG are shot whole (1440 x 900) inside a sandboxed iframe.
- SVG files go through an `<img>` in the same wrapper. A PNG within the pixel cap is used as is; JPG, GIF,
  WebP and oversized PNGs go through the browser too, never upscaled. Sizes come from the file headers.
- The output is capped at 4 megapixels (device scale up to 2x for vectors), which is 16 MB of RGBA: herdr
  refuses larger images. `FIGURE_VIEW_MAX_PIXELS` changes the cap.
- Cache key: path, size, modification time, cap and a render version.
- Browser lookup: `--browser`, `FIGURE_VIEW_BROWSER`, the macOS app bundles, then `google-chrome`,
  `chromium`, `chromium-browser`, `microsoft-edge` on `PATH`. None found is a clear error with the fix.

## Viewer design choices

| Choice | Why |
| --- | --- |
| Toolbar: zoom out, zoom %, zoom in, Fit, Open in browser, Close | The common lightbox toolbar ([Great Docs lightbox](https://posit-dev.github.io/great-docs/user-guide/lightbox.html)) |
| Fit on open, steps 100 to 800%, never below fit | Zoom is for detail; capped at 4 screen px per image px |
| Wheel zooms at the pointer, drag and arrows pan, double-click toggles fit / 200% | The point under the pointer stays put; every action has a key |
| Pan clamped so the figure covers the frame | No panning into emptiness |
| Fixed-width zoom label | Buttons never move under the pointer |
| Text labels; the toolbar shortens labels, then drops Open, in narrow panes | Labels beat icons for rare actions; Close always stays |
| Buttons hit-test the toolbar row and the rule below | At least 24 px tall ([WCAG 2.2 SC 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum)) |
| Probe for Kitty graphics before drawing | Terminals without it get the PNG path, not escape-code noise |

## Security model

Figure links come from arbitrary terminal output, so nothing in them is trusted
([OSC 8 hyperlink spec, Security](https://gist.github.com/egmontkob/eb114294efbcd5adb1944c9f3cb5feda)).

- `file:` URLs only, for an empty host, `localhost` or this machine; regular files with a figure extension,
  at most 64 MB.
- Every subprocess is an argv list; nothing goes through a shell.
- The browser runs headless with a throwaway profile. The wrapper page carries
  `Content-Security-Policy: script-src 'none'`, and non-diagram pages load in an `<iframe sandbox>`, so a
  figure page never runs script. Chrome's `--blink-settings=scriptEnabled=false` would be simpler, but it
  stops headless `--screenshot` from writing a file.

## Terminal notes

- **Support probe.** The viewer transmits a 1x1 image followed by a device-attributes request; an `OK`
  graphics reply means support, the attributes reply alone means none. It transmits rather than sending
  the spec's `a=q` query because herdr answers transmits but ignores queries.
- **Image data needs a placement before a screen clear.** herdr drops transmitted image data that has no
  placement when the screen is cleared (`CSI 2J`). The viewer clears before transmitting and afterwards
  only erases its text rows.
- **Image ids are not per pane** in multiplexers; each viewer uses an id derived from its pid.
- **No pixel size.** Some panes report 0 x 0 pixels and ignore `CSI 16 t`; the viewer then assumes a 1:2
  cell. Fit and crop math only need the ratio.
- **A refused placement is reported once**, not retried on every redraw.

## Testing without a person

- `render_figure.py --sample --json` checks the script with no browser.
- Run `view_figure.py` in a pane, drive it with the pane's input (keys, or SGR mouse sequences such as
  `ESC [ < 64 ; 30 ; 10 M` for a wheel step) and read its first row for the zoom level.
- Look at the result with the terminal's own screenshot facility before claiming the figure renders.
