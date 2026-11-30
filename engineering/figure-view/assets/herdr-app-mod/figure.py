"""Shared helpers for the figure-view Herdr app mod: URL validation, rendering, state, pane control."""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import tempfile
import urllib.parse
from pathlib import Path

STATE_DIR = Path(os.environ.get("FIGURE_VIEW_STATE_DIR", Path.home() / ".local/state/figure-view"))
CACHE_DIR = STATE_DIR / "cache"
CURRENT_FILE = STATE_DIR / "current.json"
VIEWER_FILE = STATE_DIR / "viewer.json"      # written by the viewer: its pid
PANE_FILE = STATE_DIR / "pane.json"          # written by open.py: the app pane the viewer runs in
RECENT_FILE = STATE_DIR / "recent.json"
LOG_FILE = STATE_DIR / "figure-view.log"
MOD_DIR = Path(__file__).resolve().parent

ALLOWED_EXTENSIONS = {".html", ".htm", ".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp"}
MAX_SOURCE_BYTES = 64 * 1024 * 1024
RENDER_CSS_WIDTH = 2048          # CSS px of the figure before the device scale below
MAX_PIXELS = 4_000_000           # herdr caps a decoded image at 16 MiB of RGBA: 4 Mpx leaves headroom
RENDER_VERSION = "2"
BROWSERS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
)
# The viewer pane may start with the app's launch PATH, which can lack ~/.local/bin where herdr-app installs.
_LOCAL_HERDR_APP = Path.home() / ".local/bin/herdr-app"
HERDR_APP = shutil.which("herdr-app") or (str(_LOCAL_HERDR_APP) if _LOCAL_HERDR_APP.is_file() else "herdr-app")


class FigureError(Exception):
    """A problem the person should see, worded for them."""


def log(message: str) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as handle:
        handle.write(message.rstrip() + "\n")


# ---------------------------------------------------------------- source resolution

def resolve_source(target: str) -> Path:
    """Turn a clicked file:// URL or a plain path into a validated local file path.

    Clicked URLs come from arbitrary terminal output, so nothing is trusted: only file URLs for this host,
    only regular files with a figure extension and a sane size. Nothing here goes through a shell.
    """
    target = target.strip()
    if not target:
        raise FigureError("No figure given.")
    if "://" in target:
        parts = urllib.parse.urlsplit(target)
        if parts.scheme.lower() != "file":
            raise FigureError(f"Only file:// links open here, not {parts.scheme}://.")
        host = (parts.hostname or "").lower()
        local_names = {"", "localhost", socket.gethostname().lower(), socket.gethostname().split(".")[0].lower()}
        if host not in local_names:
            raise FigureError(f"The link points at another machine ({host}); not opening it.")
        raw_path = urllib.parse.unquote(parts.path)
    else:
        raw_path = os.path.expanduser(target)
    if "\x00" in raw_path:
        raise FigureError("The link holds a NUL byte; not opening it.")
    path = Path(raw_path)
    if not path.is_absolute():
        raise FigureError("Figure paths must be absolute.")
    path = path.resolve()
    if path.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise FigureError(f"{path.name} is not a figure (html, svg, png, jpg, gif, webp).")
    if not path.is_file():
        raise FigureError(f"{path} does not exist.")
    if path.stat().st_size > MAX_SOURCE_BYTES:
        raise FigureError(f"{path.name} is larger than 64 MB.")
    return path


# ---------------------------------------------------------------- rendering

def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as handle:
        header = handle.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise FigureError(f"{path.name} is not a valid PNG.")
    width, height = struct.unpack(">II", header[16:24])
    return width, height


def _viewbox(svg_text: str) -> tuple[float, float] | None:
    open_tag = re.search(r"<svg\b[^>]*>", svg_text, re.IGNORECASE | re.DOTALL)
    if not open_tag:
        return None
    tag = open_tag.group(0)
    box = re.search(r"viewBox\s*=\s*[\"']\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)", tag)
    if box:
        return float(box.group(1)), float(box.group(2))
    width = re.search(r"\bwidth\s*=\s*[\"']([\d.]+)(px)?[\"']", tag)
    height = re.search(r"\bheight\s*=\s*[\"']([\d.]+)(px)?[\"']", tag)
    if width and height:
        return float(width.group(1)), float(height.group(1))
    return None


def _largest_svg(html: str) -> tuple[str, tuple[float, float]] | None:
    best = None
    for match in re.finditer(r"<svg\b.*?</svg>", html, re.IGNORECASE | re.DOTALL):
        svg = match.group(0)
        box = _viewbox(svg)
        if box and (best is None or box[0] * box[1] > best[1][0] * best[1][1]):
            best = (svg, box)
    return best


def _browser() -> str:
    for candidate in BROWSERS:
        if os.access(candidate, os.X_OK):
            return candidate
    raise FigureError("Rendering HTML or SVG needs Google Chrome, Microsoft Edge or Chromium in /Applications.")


def _scale_for(width: float, height: float) -> float:
    """Device scale for a sharp render (2x) that still fits herdr's image budget."""
    return min(2.0, (MAX_PIXELS / (width * height)) ** 0.5)


def _screenshot(page: Path, width: int, height: int, out: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="figure-view-profile-") as profile:
        command = [
            _browser(), "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
            "--no-default-browser-check", "--disable-extensions", "--mute-audio",
            f"--user-data-dir={profile}",
            f"--force-device-scale-factor={_scale_for(width, height):.4f}",
            f"--window-size={width},{height}",
            "--virtual-time-budget=4000",                # lets web fonts arrive before the shot
            f"--screenshot={out}",
            page.as_uri(),
        ]
        try:
            subprocess.run(command, check=True, capture_output=True, timeout=60)
        except subprocess.TimeoutExpired as error:
            raise FigureError("The browser took longer than 60 s to render the figure.") from error
        except subprocess.CalledProcessError as error:
            log(error.stderr.decode("utf-8", "replace")[-2000:])
            raise FigureError("The browser could not render the figure; see the figure-view log.") from error
    if not out.is_file():
        raise FigureError("The browser produced no image.")


def render(source: Path) -> Path:
    """Return a PNG of the figure, cached by path, size and modification time."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    stat = source.stat()
    key = hashlib.sha1(f"{RENDER_VERSION}|{source}|{stat.st_size}|{stat.st_mtime_ns}".encode()).hexdigest()[:20]
    out = CACHE_DIR / f"{key}.png"
    if out.is_file():
        return out
    suffix = source.suffix.lower()
    if suffix in {".png", ".jpg", ".jpeg", ".gif", ".webp"}:
        command = ["/usr/bin/sips", "-s", "format", "png"]
        if suffix == ".png":
            width, height = png_size(source)
            if width * height <= MAX_PIXELS:
                return source
        else:
            info = subprocess.run(["/usr/bin/sips", "-g", "pixelWidth", "-g", "pixelHeight", str(source)],
                                  capture_output=True, text=True, timeout=30).stdout
            dims = [int(value) for value in re.findall(r"pixel(?:Width|Height):\s*(\d+)", info)]
            width, height = (dims + [0, 0])[:2]
        if width * height > MAX_PIXELS:
            longest = int(max(width, height) * (MAX_PIXELS / (width * height)) ** 0.5)
            command += ["-Z", str(longest)]
        result = subprocess.run(command + [str(source), "--out", str(out)], capture_output=True, timeout=60)
        if result.returncode != 0 or not out.is_file():
            raise FigureError(f"Could not convert {source.name} to PNG.")
        return out
    page = CACHE_DIR / f"{key}.page.html"
    # Every render goes through this wrapper. Its policy blocks all script, so an untrusted page clicked in the
    # terminal never runs code (Chrome's own script switch also stops headless screenshots, so it can't be used).
    policy = ("<meta http-equiv=\"Content-Security-Policy\" content=\"script-src 'none'; object-src 'none'; "
              "base-uri 'none'\">")
    width, height = RENDER_CSS_WIDTH, 0
    if suffix == ".svg":
        box = _viewbox(source.read_text("utf-8", "replace")) or (1600.0, 1000.0)
        body = f'<img src="{source.as_uri()}" alt="">'
        background = "#ffffff"
        fonts = ""
    else:
        html = source.read_text("utf-8", "replace")
        found = _largest_svg(html)
        if found is None:
            # Not a diagram page: shoot the whole page in a sandboxed frame (no allow-scripts).
            width, height = 1440, 900
            body = f'<iframe sandbox src="{source.as_uri()}" style="border:0;width:{width}px;height:{height}px"></iframe>'
            box, background, fonts = (float(width), float(height)), "#ffffff", ""
        else:
            body, box = found
            fonts = "\n".join(re.findall(r"<link\b[^>]*fonts\.googleapis[^>]*>", html, re.IGNORECASE))
            paper = re.search(r"--color-paper\s*:\s*(#[0-9a-fA-F]{3,8})", html)
            background = paper.group(1) if paper else "#ffffff"
    height = height or max(1, round(width * box[1] / box[0]))
    page.write_text(
        "<!DOCTYPE html><html><head><meta charset=\"utf-8\">" + policy + fonts +
        f"<style>html,body{{margin:0;background:{background}}}"
        f"svg,img{{display:block;width:{width}px;height:{height}px;min-width:0}}</style></head>"
        f"<body>{body}</body></html>",
        encoding="utf-8",
    )
    try:
        _screenshot(page, width, height, out)
    finally:
        page.unlink(missing_ok=True)
    png_size(out)
    return out


# ---------------------------------------------------------------- state

def write_json(path: Path, data: dict) -> None:
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(data), encoding="utf-8")
    temporary.replace(path)        # atomic, so the viewer never reads half a file


def read_json(path: Path) -> dict | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def remember(source: Path) -> None:
    recent = (read_json(RECENT_FILE) or {}).get("items", [])
    recent = [str(source)] + [item for item in recent if item != str(source)]
    write_json(RECENT_FILE, {"items": recent[:20]})


def latest() -> Path | None:
    for item in (read_json(RECENT_FILE) or {}).get("items", []):
        if Path(item).is_file():
            return Path(item)
    return None


# ---------------------------------------------------------------- Herdr app

def app(command: str, args: dict | None = None) -> dict | None:
    """Run a Herdr app command (`herdr-app commands` lists them). None when it fails; the reason is logged."""
    result = subprocess.run([HERDR_APP, "do", command, json.dumps(args or {})],
                            capture_output=True, text=True, timeout=15)
    try:
        data = json.loads(result.stdout) if result.stdout.strip() else {}
    except ValueError:
        data = {}
    if result.returncode != 0 or (isinstance(data, dict) and data.get("error")):
        log(f"herdr-app do {command} {args}: {data.get('error') if isinstance(data, dict) else ''} "
            f"{result.stderr.strip()[:300]}")
        return None
    return data if isinstance(data, dict) else {}
