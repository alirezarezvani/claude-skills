#!/usr/bin/env python3
"""View a figure enlarged in the terminal: zoom, pan and fit, drawn with the Kitty graphics protocol.

Works in terminals that speak the Kitty graphics protocol (kitty, Ghostty, WezTerm, Konsole, herdr). In any
other terminal it prints the rendered PNG's path instead.

  view_figure.py FIGURE          show it here (path or file:// URL)
  view_figure.py --follow        show whatever the last --send named, and switch when it changes
  view_figure.py --send FIGURE   hand a figure to a running --follow viewer; the JSON says whether one runs
                                 and gives the command that starts one

Mouse: toolbar buttons, wheel zooms at the pointer, drag pans, double-click toggles fit / 200%.
Keys:  + - zoom, 0 fit, arrows or h j k l pan, o open in browser, r re-render, q or Esc close.
Exit codes: 0 done; 1 the terminal cannot show images (the PNG path is printed); 2 failed.
"""
from __future__ import annotations

import argparse
import base64
import fcntl
import json
import os
import re
import select
import shutil
import signal
import struct
import subprocess
import sys
import tempfile
import termios
import threading
import time
import tty
import zlib
from pathlib import Path

# Same location rule as render_figure.py, which this script runs as a separate process.
HOME = Path(os.environ.get("FIGURE_VIEW_HOME")
            or Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "figure-view")
RENDER_SCRIPT = Path(__file__).resolve().parent / "render_figure.py"
CURRENT_FILE = HOME / "current.json"        # the figure a --follow viewer shows
VIEWER_FILE = HOME / "viewer.json"          # the pid of the running --follow viewer
LOG_FILE = HOME / "figure-view.log"
IMAGE_ID = 100_000 + os.getpid() % 1_000_000   # image ids are not scoped to one pane in multiplexers
PLACEMENT_ID = 1
TOOLBAR_ROWS = 2                 # buttons, then a rule; both rows are the buttons' hit area (>= 24 px tall)
STATUS_ROWS = 1
ZOOM_STEPS = (1.0, 1.25, 1.5, 2.0, 3.0, 4.0, 6.0, 8.0)
WHEEL_FACTOR = 1.1
MAX_NATIVE_SCALE = 4.0           # never magnify past 4 screen px per image px: beyond that it is only blur
DOUBLE_CLICK_S = 0.4
PAN_FRACTION = 0.15

MOUSE_RE = re.compile(rb"\x1b\[<(\d+);(\d+);(\d+)([Mm])")
CSI_RE = re.compile(rb"\x1b\[([0-9;?]*)([A-Za-z~])")
CELL_RE = re.compile(rb"\x1b\[6;(\d+);(\d+)t")


def sample_png() -> bytes:
    """A 1 x 1 PNG built from its chunks, for --sample."""
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00\xbf\x45\x20")) + chunk(b"IEND", b""))


class FigureError(Exception):
    """A problem the person should see, worded for them."""


def render(target: str, *options: str) -> dict:
    """Run render_figure.py (argv list, no shell) and return its JSON; its error message becomes FigureError."""
    try:
        result = subprocess.run([sys.executable, str(RENDER_SCRIPT), target, *options, "--json"],
                                capture_output=True, text=True, timeout=120)
        data = json.loads(result.stdout)
    except subprocess.TimeoutExpired as error:
        raise FigureError("Rendering took longer than 120 s.") from error
    except ValueError as error:
        raise FigureError(result.stderr.strip()[-300:] or "render_figure.py gave no answer") from error
    if "error" in data:
        raise FigureError(data["error"])
    return data


def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as handle:
        header = handle.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise FigureError(f"{path.name} is not a valid PNG.")
    return struct.unpack(">II", header[16:24])


def open_externally(path: Path) -> None:
    """The platform's own opener: the default browser for HTML, the image viewer for pictures."""
    opener = shutil.which("open") if sys.platform == "darwin" else shutil.which("xdg-open")
    if opener:
        subprocess.run([opener, str(path)], capture_output=True, timeout=15)


def log(message: str) -> None:
    HOME.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as handle:
        handle.write(message.rstrip() + "\n")


def write_json(path: Path, data: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data), encoding="utf-8")
    temporary.replace(path)            # atomic, so a reader never sees half a file


def read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def viewer_running() -> bool:
    try:
        pid = int(read_json(VIEWER_FILE).get("pid", 0))
        if pid <= 0:              # kill(0) would signal our own process group and always succeed
            return False
        os.kill(pid, 0)
        return True
    except (OSError, ValueError):
        return False


def terminal_shows_images(fd: int) -> bool:
    """Transmit a 1x1 image, then ask for the device attributes every terminal answers.

    A graphics reply means support; the attributes reply alone means none. A real transmit, not the spec's
    a=q query: herdr answers transmits but ignores queries. Waits a little past the attributes reply in
    case a terminal answers out of order, then deletes the probe image.
    """
    out = sys.stdout.fileno()
    os.write(out, b"\x1b_Gi=31,s=1,v=1,a=t,t=d,f=24;AAAA\x1b\\\x1b[c")
    reply, deadline = b"", time.monotonic() + 1.0
    while time.monotonic() < deadline and b"\x1b_Gi=31" not in reply:
        if select.select([fd], [], [], 0.05)[0]:
            reply += os.read(fd, 4096)
            if re.search(rb"\x1b\[\?[0-9;]*c", reply):
                deadline = min(deadline, time.monotonic() + 0.2)
    os.write(out, b"\x1b_Ga=d,d=I,i=31,q=2\x1b\\")
    return b"\x1b_Gi=31;OK" in reply


class Viewer:
    def __init__(self, browser: str | None) -> None:
        self.browser = browser
        self.fd = sys.stdin.fileno()
        self.out = sys.stdout.buffer
        self.rows = self.cols = 0
        self.cell_w, self.cell_h = 10.0, 20.0
        self.cell_known = False
        self.source: Path | None = None
        self.png: Path | None = None
        self.image_w = self.image_h = 0
        self.zoom = 1.0                  # 1.0 = fit the whole figure in the pane
        self.center_x = self.center_y = 0.0
        self.view = None                 # (col0, row0, cols, rows, src_x, src_y, src_w, src_h) of the placement
        self.buttons: list[tuple[int, int, str]] = []
        self.drag = None
        self.last_click = (0.0, -1, -1)
        self.draw_failed = False         # a refused placement is reported once, not retried on every redraw
        self.state_stamp = None
        self.source_stamp = None
        self.message = ""
        self.rendering: threading.Thread | None = None
        self.rendered: tuple[Path, dict | None, str] | None = None
        self.dirty = True
        self.running = True
        self.pending = b""

    # ------------------------------------------------------------ terminal

    def write(self, text: str) -> None:
        self.out.write(text.encode("utf-8"))

    def flush(self) -> None:
        self.out.flush()

    def measure(self) -> None:
        rows, cols, width_px, height_px = struct.unpack(
            "HHHH", fcntl.ioctl(sys.stdout.fileno(), termios.TIOCGWINSZ, b"\0" * 8))
        self.rows, self.cols = max(rows, 4), max(cols, 20)
        if width_px and height_px:
            self.cell_w, self.cell_h = width_px / cols, height_px / rows
            self.cell_known = True

    def enter(self) -> None:
        # Alternate screen, hidden cursor, button + drag mouse reports in SGR form, then ask for the cell size.
        self.write("\x1b[?1049h\x1b[?25l\x1b[?1000h\x1b[?1002h\x1b[?1006h\x1b[16t")
        self.flush()

    def leave(self) -> None:
        self.write(f"\x1b_Ga=d,d=I,i={IMAGE_ID},q=2\x1b\\")
        self.write("\x1b[?1006l\x1b[?1002l\x1b[?1000l\x1b[?25h\x1b[?1049l")
        self.flush()

    # ------------------------------------------------------------ image

    def load(self, png: Path) -> None:
        width, height = png_size(png)
        data = base64.standard_b64encode(png.read_bytes())
        if self.png:
            self.write(f"\x1b_Ga=d,d=I,i={IMAGE_ID},q=2\x1b\\")   # free the previous figure's pixels
        # Clear old text before the upload: herdr drops image data that has no placement when the screen is
        # cleared, so draw() never clears the whole screen while a figure is loaded.
        self.write("\x1b[H\x1b[2J")
        chunk = 4096
        for start in range(0, len(data), chunk):
            more = 1 if start + chunk < len(data) else 0
            head = f"a=t,f=100,t=d,i={IMAGE_ID},q=1,m={more}" if start == 0 else f"m={more}"
            self.write(f"\x1b_G{head};")
            self.out.write(data[start:start + chunk])
            self.write("\x1b\\")
        self.flush()
        same_size = (width, height) == (self.image_w, self.image_h)
        self.png, self.image_w, self.image_h = png, width, height
        self.draw_failed = False
        if not same_size:
            self.fit()
        self.dirty = True

    def area(self) -> tuple[int, float, float]:
        image_rows = max(1, self.rows - TOOLBAR_ROWS - STATUS_ROWS)
        return image_rows, self.cols * self.cell_w, image_rows * self.cell_h

    def fit_scale(self) -> float:
        _, width, height = self.area()
        return min(width / self.image_w, height / self.image_h)

    def max_zoom(self) -> float:
        return max(1.0, min(ZOOM_STEPS[-1], MAX_NATIVE_SCALE / self.fit_scale()))

    def fit(self) -> None:
        self.zoom = 1.0
        self.center_x, self.center_y = self.image_w / 2, self.image_h / 2
        self.dirty = True

    def zoom_to(self, zoom: float, anchor: tuple[int, int] | None = None) -> None:
        if not self.png:
            return
        zoom = min(max(zoom, 1.0), self.max_zoom())
        if anchor and self.view:
            # Keep the image point under the pointer where it is.
            col, row = anchor
            _, view_w, view_h = self.area()
            image_x, image_y = self.to_image(col, row)
            offset_x = (col + 0.5) * self.cell_w - view_w / 2
            offset_y = (row - TOOLBAR_ROWS + 0.5) * self.cell_h - view_h / 2
            scale = self.fit_scale() * zoom
            self.center_x, self.center_y = image_x - offset_x / scale, image_y - offset_y / scale
        self.zoom = zoom
        self.dirty = True

    def step(self, direction: int) -> None:
        if direction > 0:
            target = next((z for z in ZOOM_STEPS if z > self.zoom + 1e-6), ZOOM_STEPS[-1])
        else:
            target = next((z for z in reversed(ZOOM_STEPS) if z < self.zoom - 1e-6), 1.0)
        self.zoom_to(target)

    def pan(self, dx_cells: float, dy_cells: float) -> None:
        scale = self.fit_scale() * self.zoom
        self.center_x += dx_cells * self.cell_w / scale
        self.center_y += dy_cells * self.cell_h / scale
        self.dirty = True

    def to_image(self, col: int, row: int) -> tuple[float, float]:
        col0, row0, cols, rows, src_x, src_y, src_w, src_h = self.view
        return (src_x + (col - col0 + 0.5) / cols * src_w, src_y + (row - row0 + 0.5) / rows * src_h)

    def place(self) -> None:
        image_rows, view_w, view_h = self.area()
        scale = self.fit_scale() * self.zoom
        cols = max(1, min(self.cols, round(min(self.image_w, view_w / scale) * scale / self.cell_w)))
        rows = max(1, min(image_rows, round(min(self.image_h, view_h / scale) * scale / self.cell_h)))
        # Derive the source rectangle from whole cells so the aspect ratio holds exactly.
        src_w = min(self.image_w, cols * self.cell_w / scale)
        src_h = min(self.image_h, rows * self.cell_h / scale)
        # Clamp the pan so the figure always covers the frame.
        src_x = min(max(self.center_x - src_w / 2, 0), self.image_w - src_w)
        src_y = min(max(self.center_y - src_h / 2, 0), self.image_h - src_h)
        self.center_x, self.center_y = src_x + src_w / 2, src_y + src_h / 2
        col0 = (self.cols - cols) // 2
        row0 = TOOLBAR_ROWS + (image_rows - rows) // 2
        self.view = (col0, row0, cols, rows, src_x, src_y, src_w, src_h)
        self.write(f"\x1b[{row0 + 1};{col0 + 1}H")
        self.write(f"\x1b_Ga=p,i={IMAGE_ID},p={PLACEMENT_ID},x={int(src_x)},y={int(src_y)},"
                   f"w={max(1, int(src_w))},h={max(1, int(src_h))},c={cols},r={rows},C=1,q=1\x1b\\")

    # ------------------------------------------------------------ drawing

    def toolbar(self) -> tuple[list[tuple[str, str]], tuple[str, str], int]:
        """Pick the widest toolbar that fits: full labels, then short ones, then drop Open; Close always stays."""
        percent = f"{round(self.zoom * 100):>4}%"
        state = " fit" if abs(self.zoom - 1.0) < 1e-6 else "    "
        zoom_label = (f"{percent}{state}", "")       # fixed width, so buttons never shift under the pointer
        close = ("[ Close ]", "close")
        full = [("[ - ]", "zoom_out"), zoom_label, ("[ + ]", "zoom_in"), ("[ Fit ]", "fit"),
                ("[ Open in browser ]", "open")]
        short = [("[ - ]", "zoom_out"), zoom_label, ("[ + ]", "zoom_in"), ("[ Fit ]", "fit"), ("[ Open ]", "open")]
        room = self.cols - 2 - len(close[0]) - 2
        for items in (full, short, short[:4], short[:3]):
            for gap in (2, 1):
                if sum(len(label) for label, _ in items) + gap * (len(items) - 1) <= room:
                    return items, close, gap
        return short[:3], close, 1

    def draw(self) -> None:
        self.dirty = False
        if self.png and not self.draw_failed:
            for row in (1, 2, self.rows):            # only the text rows; the image area holds no text
                self.write(f"\x1b[{row};1H\x1b[2K")
        else:
            self.write("\x1b[H\x1b[2J")
        name = self.source.name if self.source else "Figure"
        items, close, gap = self.toolbar()
        self.buttons = []
        col = 1
        for label, action in items:
            style = "\x1b[1m" if action else "\x1b[2m"
            self.write(f"\x1b[1;{col + 1}H{style}{label}\x1b[0m")
            if action:
                self.buttons.append((col, col + len(label) - 1, action))
            col += len(label) + gap
        close_col = self.cols - len(close[0]) - 1
        self.write(f"\x1b[1;{close_col + 1}H\x1b[1m{close[0]}\x1b[0m")
        self.buttons.append((close_col, close_col + len(close[0]) - 1, close[1]))
        # The title rides in the rule under the buttons, so the buttons keep the full width.
        room = max(0, self.cols - 6)
        title = name if len(name) <= room else name[: max(0, room - 1)] + "…"
        self.write(f"\x1b[2;1H\x1b[2m──\x1b[0m {title} \x1b[2m{'─' * max(0, self.cols - len(title) - 4)}\x1b[0m")
        if self.message:
            hint = self.message
        else:
            hint = ""
            for item in ("q close", "+ - zoom", "0 fit", "drag or arrows pan", "wheel zooms at pointer",
                         "double-click 200%", "o open in browser"):
                candidate = f"{hint} · {item}" if hint else item
                if len(candidate) > self.cols - 2:
                    break
                hint = candidate
        self.write(f"\x1b[{self.rows};2H\x1b[2m{hint[: self.cols - 2]}\x1b[0m")
        if self.png and not self.draw_failed:
            self.place()
        else:
            image_rows, _, _ = self.area()
            text = (self.message or (f"Rendering {name}…" if self.source else "Waiting for a figure"))
            text = text[: self.cols - 2]
            self.write(f"\x1b[{TOOLBAR_ROWS + image_rows // 2 + 1};{max(1, (self.cols - len(text)) // 2 + 1)}H{text}")
        self.flush()

    # ------------------------------------------------------------ figures

    def start_render(self, source: Path) -> None:
        """Render in a thread so the pane stays responsive; poll() picks the result up."""
        def work() -> None:
            try:
                options = ("--browser", self.browser) if self.browser else ()
                result = render(str(source), *options)
                self.rendered = (source, result, "")
            except (FigureError, OSError) as error:
                log(f"render {source}: {error}")
                self.rendered = (source, None, str(error))
        self.source, self.source_stamp, self.rendered = source, self.stat(source), None
        self.rendering = threading.Thread(target=work, daemon=True)
        self.rendering.start()
        self.dirty = True

    def poll(self) -> None:
        if self.rendered and self.rendered[0] == self.source:
            source, result, error = self.rendered
            self.rendered = None
            self.message = error
            if result:
                if Path(result["png"]) != self.png:
                    self.image_w = self.image_h = 0
                self.load(Path(result["png"]))
            else:
                self.png = None
            self.dirty = True
        try:
            stamp = CURRENT_FILE.stat().st_mtime_ns
        except OSError:
            stamp = None
        if stamp != self.state_stamp:
            self.state_stamp = stamp
            wanted = read_json(CURRENT_FILE).get("source")
            if wanted and Path(wanted) != self.source:
                if self.png:
                    self.write(f"\x1b_Ga=d,d=I,i={IMAGE_ID},q=2\x1b\\")   # free the previous figure's pixels
                self.message, self.png = "", None
                self.start_render(Path(wanted))
            return
        if self.png and self.source and self.stat(self.source) != self.source_stamp \
                and not (self.rendering and self.rendering.is_alive()):
            self.message = f"Re-rendering {self.source.name}…"
            self.start_render(self.source)

    @staticmethod
    def stat(path: Path | None):
        try:
            info = path.stat()
            return info.st_mtime_ns, info.st_size
        except (OSError, AttributeError):
            return None

    # ------------------------------------------------------------ input

    def act(self, action: str) -> None:
        if action == "zoom_in":
            self.step(+1)
        elif action == "zoom_out":
            self.step(-1)
        elif action == "fit":
            self.fit()
        elif action == "open" and self.source:
            open_externally(self.source)
        elif action == "rerender" and self.source:
            self.start_render(self.source)
        elif action == "close":
            self.running = False

    def key(self, char: str) -> None:
        bindings = {"+": "zoom_in", "=": "zoom_in", "-": "zoom_out", "_": "zoom_out", "0": "fit", "f": "fit",
                    "o": "open", "r": "rerender", "q": "close", "\x1b": "close", "\x03": "close"}
        pans = {"h": (-1, 0), "l": (1, 0), "k": (0, -1), "j": (0, 1)}
        if char in bindings:
            self.act(bindings[char])
        elif char in pans and self.png:
            self.pan_step(*pans[char])

    def pan_step(self, dx: int, dy: int) -> None:
        image_rows, _, _ = self.area()
        self.pan(dx * self.cols * PAN_FRACTION, dy * image_rows * PAN_FRACTION)

    def mouse(self, button: int, col: int, row: int, release: bool) -> None:
        in_image = self.png and self.view and TOOLBAR_ROWS <= row < self.rows - STATUS_ROWS
        if button & 64:                                       # wheel
            if in_image:
                factor = WHEEL_FACTOR if (button & 1) == 0 else 1 / WHEEL_FACTOR
                self.zoom_to(self.zoom * factor, (col, row))
            return
        if button & 32:                                       # motion with a button held
            if self.drag and in_image:
                last_col, last_row = self.drag
                self.pan(last_col - col, last_row - row)
                self.drag = (col, row)
            return
        if release:
            self.drag = None
            return
        if (button & 3) != 0:
            return
        if row < TOOLBAR_ROWS:
            for start, end, action in self.buttons:
                if start <= col <= end:
                    self.act(action)
                    return
            return
        if in_image:
            now = time.monotonic()
            last_time, last_col, last_row = self.last_click
            if now - last_time < DOUBLE_CLICK_S and abs(col - last_col) <= 1 and abs(row - last_row) <= 1:
                self.zoom_to(1.0 if self.zoom > 1.0 + 1e-6 else 2.0, (col, row))
                self.last_click = (0.0, -1, -1)
            else:
                self.last_click = (now, col, row)
            self.drag = (col, row)

    def parse(self) -> None:
        arrows = {b"A": (0, -1), b"B": (0, 1), b"C": (1, 0), b"D": (-1, 0)}
        data = self.pending
        while data:
            if data.startswith(b"\x1b_G"):
                end = data.find(b"\x1b\\")
                if end < 0:
                    break
                reply = data[3:end].decode("ascii", "replace")
                if not reply.endswith(";OK") and not self.draw_failed:
                    self.draw_failed = True
                    log(f"graphics reply: {reply}")
                    self.message = "The terminal could not draw the image: " + reply.split(";", 1)[-1]
                    self.dirty = True
                data = data[end + 2:]
                continue
            match = MOUSE_RE.match(data)
            if match:
                button, col, row = (int(group) for group in match.groups()[:3])
                self.mouse(button, col - 1, row - 1, match.group(4) == b"m")
                data = data[match.end():]
                continue
            match = CELL_RE.match(data)
            if match:
                height, width = int(match.group(1)), int(match.group(2))
                if height and width and not self.cell_known:
                    self.cell_w, self.cell_h, self.cell_known = float(width), float(height), True
                    self.dirty = True
                data = data[match.end():]
                continue
            match = CSI_RE.match(data)
            if match:
                if match.group(2) in arrows and self.png:
                    self.pan_step(*arrows[match.group(2)])
                data = data[match.end():]
                continue
            if data[:2] == b"\x1bO" and len(data) >= 3:
                if data[2:3] in arrows and self.png:
                    self.pan_step(*arrows[data[2:3]])
                data = data[3:]
                continue
            if data[:1] == b"\x1b":
                if len(data) == 1 or data[1:2] in (b"[", b"_", b"O"):
                    if len(data) == 1 and not select.select([self.fd], [], [], 0.05)[0]:
                        self.key("\x1b")
                        data = b""
                    break
                self.key("\x1b")
                data = data[1:]
                continue
            self.key(data[:1].decode("latin-1"))
            data = data[1:]
        self.pending = data

    # ------------------------------------------------------------ loop

    def run(self) -> None:
        write_json(VIEWER_FILE, {"pid": os.getpid()})
        signal.signal(signal.SIGWINCH, lambda *_: setattr(self, "dirty", True))
        self.enter()
        try:
            while self.running:
                if self.dirty:
                    self.measure()
                    self.draw()
                if select.select([self.fd], [], [], 0.1)[0]:
                    chunk = os.read(self.fd, 65536)
                    if not chunk:
                        break
                    self.pending += chunk
                    self.parse()
                self.poll()
        finally:
            self.leave()
            if read_json(VIEWER_FILE).get("pid") == os.getpid():
                VIEWER_FILE.unlink(missing_ok=True)


def send(target: str) -> tuple[dict, int]:
    try:
        source = Path(render(target, "--check")["source"])
    except (FigureError, OSError) as error:
        return {"target": target, "error": str(error)}, 2
    write_json(CURRENT_FILE, {"source": str(source), "at": time.time()})
    return {"sent": True, "source": str(source), "viewer_running": viewer_running(),
            "viewer_command": [sys.executable, str(Path(__file__).resolve()), "--follow"]}, 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0],
                                     formatter_class=argparse.RawDescriptionHelpFormatter,
                                     epilog="\n".join(__doc__.splitlines()[5:9]))
    parser.add_argument("figure", nargs="?", help="figure path or file:// URL to show")
    parser.add_argument("--follow", action="store_true", help="show the figure the last --send named, and follow it")
    parser.add_argument("--send", metavar="FIGURE", help="hand a figure to the running --follow viewer")
    parser.add_argument("--browser", help="Chrome, Chromium or Edge executable for HTML and SVG")
    parser.add_argument("--json", action="store_true", help="print --send's result as JSON")
    parser.add_argument("--sample", action="store_true",
                        help="--send an embedded sample PNG with throwaway state (CI JSON-output gate)")
    args = parser.parse_args()

    sample_dir = tempfile.TemporaryDirectory() if args.sample else None
    if sample_dir:
        global CURRENT_FILE, VIEWER_FILE
        CURRENT_FILE = Path(sample_dir.name) / "current.json"      # never touch a real viewer's state
        VIEWER_FILE = Path(sample_dir.name) / "viewer.json"
        args.send = str(Path(sample_dir.name) / "sample.png")
        Path(args.send).write_bytes(sample_png())
    if args.send:
        result, code = send(args.send)
        if args.json:
            print(json.dumps(result, indent=2))
        elif code:
            print(f"view_figure: {result['error']}", file=sys.stderr)
        else:
            print("sent to the running viewer" if result["viewer_running"]
                  else "no viewer is running; start one with: " + " ".join(result["viewer_command"]))
        return code
    if not args.figure and not args.follow:
        parser.error("give a figure, --follow or --send FIGURE")
    if args.figure:
        result, code = send(args.figure)     # a later --send switches this viewer too
        if code:
            print(f"view_figure: {result['error']}", file=sys.stderr)
            return code
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print("view_figure: the viewer needs a terminal", file=sys.stderr)
        return 2

    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)
    tty.setraw(fd)
    try:
        supported = terminal_shows_images(fd)
        if supported:
            Viewer(args.browser).run()
    except KeyboardInterrupt:
        supported = True
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)
    if supported:
        return 0
    source = read_json(CURRENT_FILE).get("source")
    try:
        options = ("--browser", args.browser) if args.browser else ()
        png = render(source, *options)["png"] if source else None
    except (FigureError, OSError) as error:
        print(f"view_figure: {error}", file=sys.stderr)
        return 2
    print("view_figure: this terminal cannot show images (no Kitty graphics support)."
          + (f" The rendered figure is at {png}" if png else ""), file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
