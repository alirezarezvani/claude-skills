#!/usr/bin/env python3
"""Render a figure to a PNG that an agent can look at or a terminal viewer can show.

Takes an HTML diagram page, SVG, PNG, JPG, GIF or WebP, as a path or a file:// URL. For an HTML page the
largest inline <svg> is rendered on its own with the page's fonts and paper colour; a page without an SVG is
shot whole. Rendering runs a local Chrome, Chromium or Edge headless with page scripts blocked. A PNG within
the pixel cap is used as is and needs no browser.

Exit codes: 0 rendered; 2 failed (bad target, no browser, render error).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import tempfile
import urllib.parse
import zlib
from pathlib import Path

HOME = Path(os.environ.get("FIGURE_VIEW_HOME")
            or Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "figure-view")
CACHE_DIR = HOME / "renders"
ALLOWED_EXTENSIONS = {".html", ".htm", ".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp"}
RASTER_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp"}
MAX_SOURCE_BYTES = 64 * 1024 * 1024
# 16 MB of RGBA: some multiplexers (herdr) refuse larger images. FIGURE_VIEW_MAX_PIXELS overrides it.
DEFAULT_MAX_PIXELS = int(os.environ.get("FIGURE_VIEW_MAX_PIXELS") or 4_000_000)
RENDER_CSS_WIDTH = 2048            # CSS px for vector figures, before the device scale
RENDER_VERSION = "3"
BROWSER_ENV = "FIGURE_VIEW_BROWSER"
MAC_BROWSERS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
)
PATH_BROWSERS = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser",
                 "microsoft-edge", "msedge", "chrome")
# The wrapper page every render goes through: no script runs, whatever page was clicked.
POLICY = ("<meta http-equiv=\"Content-Security-Policy\" "
          "content=\"script-src 'none'; object-src 'none'; base-uri 'none'; connect-src 'none'\">")


class FigureError(Exception):
    """A problem the person should see, worded for them."""


# ---------------------------------------------------------------- target

def resolve_source(target: str) -> Path:
    """A file:// URL or a path, validated: terminal links are untrusted, so only local figure files pass."""
    target = target.strip()
    if not target:
        raise FigureError("No figure given.")
    if "://" in target:
        parts = urllib.parse.urlsplit(target)
        if parts.scheme.lower() != "file":
            raise FigureError(f"Only file:// links are figures here, not {parts.scheme}://.")
        host = (parts.hostname or "").lower()
        local = {"", "localhost", socket.gethostname().lower(), socket.gethostname().split(".")[0].lower()}
        if host not in local:
            raise FigureError(f"The link points at another machine ({host}).")
        raw = urllib.parse.unquote(parts.path)
    else:
        raw = os.path.expanduser(target)
    if "\x00" in raw:
        raise FigureError("The path holds a NUL byte.")
    path = Path(raw)
    if not path.is_absolute():
        path = Path.cwd() / path
    path = path.resolve()
    if path.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise FigureError(f"{path.name} is not a figure (html, svg, png, jpg, gif, webp).")
    if not path.is_file():
        raise FigureError(f"{path} does not exist.")
    if path.stat().st_size > MAX_SOURCE_BYTES:
        raise FigureError(f"{path.name} is larger than 64 MB.")
    return path


# ---------------------------------------------------------------- image sizes

def png_size(path: Path) -> tuple[int, int]:
    with path.open("rb") as handle:
        header = handle.read(24)
    if header[:8] != b"\x89PNG\r\n\x1a\n" or header[12:16] != b"IHDR":
        raise FigureError(f"{path.name} is not a valid PNG.")
    return struct.unpack(">II", header[16:24])


def raster_size(path: Path) -> tuple[int, int]:
    """Pixel size of a PNG, GIF, WebP or JPEG from its header."""
    data = path.read_bytes()[:1 << 20]
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return png_size(path)
    if data[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", data[6:10])
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        kind = data[12:16]
        if kind == b"VP8X":
            return (int.from_bytes(data[24:27], "little") + 1, int.from_bytes(data[27:30], "little") + 1)
        if kind == b"VP8L":
            bits = int.from_bytes(data[21:25], "little")
            return ((bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1)
        if kind == b"VP8 ":
            width, height = struct.unpack("<HH", data[26:30])
            return width & 0x3FFF, height & 0x3FFF
    if data[:2] == b"\xff\xd8":
        index = 2
        while index + 9 < len(data):
            if data[index] != 0xFF:
                index += 1
                continue
            marker = data[index + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                height, width = struct.unpack(">HH", data[index + 5:index + 9])
                return width, height
            index += 2 + struct.unpack(">H", data[index + 2:index + 4])[0]
    raise FigureError(f"Could not read the size of {path.name}.")


def _viewbox(svg_text: str) -> tuple[float, float] | None:
    tag = re.search(r"<svg\b[^>]*>", svg_text, re.IGNORECASE | re.DOTALL)
    if not tag:
        return None
    box = re.search(r"viewBox\s*=\s*[\"']\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)", tag.group(0))
    width = re.search(r"\bwidth\s*=\s*[\"']([\d.]+)(px)?[\"']", tag.group(0))
    height = re.search(r"\bheight\s*=\s*[\"']([\d.]+)(px)?[\"']", tag.group(0))
    pair = box.groups() if box else (width.group(1), height.group(1)) if width and height else None
    try:
        size = (float(pair[0]), float(pair[1])) if pair else None
    except ValueError:  # e.g. viewBox="0 0 . ."
        return None
    return size if size and size[0] > 0 and size[1] > 0 else None


def _largest_svg(html: str) -> tuple[str, tuple[float, float]] | None:
    best = None
    for match in re.finditer(r"<svg\b.*?</svg>", html, re.IGNORECASE | re.DOTALL):
        box = _viewbox(match.group(0))
        if box and (best is None or box[0] * box[1] > best[1][0] * best[1][1]):
            best = (match.group(0), box)
    return best


# ---------------------------------------------------------------- browser

def find_browser(explicit: str | None = None) -> str:
    """The browser to render with: --browser, then $FIGURE_VIEW_BROWSER, then the usual installs."""
    for chosen in (explicit, os.environ.get(BROWSER_ENV)):
        if chosen:
            resolved = shutil.which(chosen) or chosen
            if not os.access(resolved, os.X_OK):
                raise FigureError(f"The browser {chosen!r} is not an executable.")
            return resolved
    for candidate in MAC_BROWSERS:
        if os.access(candidate, os.X_OK):
            return candidate
    for name in PATH_BROWSERS:
        found = shutil.which(name)
        if found:
            return found
    raise FigureError("No Chrome, Chromium or Edge found to render HTML, SVG, JPG, GIF or WebP figures. "
                      f"Install one, or pass --browser /path/to/chrome (or set {BROWSER_ENV}).")


def _screenshot(browser: str, page: Path, width: int, height: int, scale: float, out: Path) -> None:
    with tempfile.TemporaryDirectory(prefix="figure-view-profile-") as profile:
        command = [
            browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
            "--no-default-browser-check", "--disable-extensions", "--mute-audio",
            f"--user-data-dir={profile}",
            f"--force-device-scale-factor={scale:.4f}",
            f"--window-size={width},{height}",
            "--virtual-time-budget=4000",       # lets web fonts arrive before the shot
            f"--screenshot={out}",
            page.as_uri(),
        ]
        try:
            subprocess.run(command, check=True, capture_output=True, timeout=60)
        except subprocess.TimeoutExpired as error:
            raise FigureError("The browser took longer than 60 s to render the figure.") from error
        except subprocess.CalledProcessError as error:
            tail = error.stderr.decode("utf-8", "replace").strip().splitlines()[-1:] or ["no output"]
            raise FigureError(f"The browser could not render the figure: {tail[0][:300]}") from error
    if not out.is_file():
        raise FigureError("The browser produced no image.")


# ---------------------------------------------------------------- render

def render(source: Path, browser: str | None = None, max_pixels: int = DEFAULT_MAX_PIXELS) -> dict:
    """Render the figure; returns {source, png, width, height, cached}. Renders are cached by content stamp."""
    stat = source.stat()
    suffix = source.suffix.lower()
    if suffix == ".png":
        width, height = png_size(source)
        if width * height <= max_pixels:
            return {"source": str(source), "png": str(source), "width": width, "height": height, "cached": True}
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.chmod(0o700)  # renders can hold private diagrams
    stamp = f"{RENDER_VERSION}|{source}|{stat.st_size}|{stat.st_mtime_ns}|{max_pixels}"
    out = CACHE_DIR / f"{hashlib.sha1(stamp.encode()).hexdigest()[:20]}.png"
    if out.is_file():
        width, height = png_size(out)
        return {"source": str(source), "png": str(out), "width": width, "height": height, "cached": True}
    # Vector figures render at a fixed CSS width (sharp at any size); bitmaps and page shots keep their own.
    fonts, background, cap, vector = "", "#ffffff", 2.0, True
    if suffix in RASTER_EXTENSIONS:
        width, height = raster_size(source)
        body, cap, vector = f'<img src="{source.as_uri()}" alt="">', 1.0, False   # never upscale a bitmap
    elif suffix == ".svg":
        width, height = _viewbox(source.read_text("utf-8", "replace")) or (1600.0, 1000.0)
        body = f'<img src="{source.as_uri()}" alt="">'
    else:
        html = source.read_text("utf-8", "replace")
        found = _largest_svg(html)
        if found is None:
            width, height, vector = 1440, 900, False
            body = f'<iframe sandbox src="{source.as_uri()}" style="border:0;width:1440px;height:900px"></iframe>'
        else:
            body, (width, height) = found
            # Rebuild font links from their href only, so a crafted <link> cannot pull in other hosts.
            hrefs = re.findall(r"<link\b[^>]*\bhref\s*=\s*[\"'](https://fonts\.googleapis\.com/[^\"'<>\s]*)[\"']",
                               html, re.IGNORECASE)
            fonts = "\n".join(f'<link rel="stylesheet" href="{href}">' for href in hrefs)
            paper = re.search(r"--color-paper\s*:\s*(#[0-9a-fA-F]{3,8})", html)
            background = paper.group(1) if paper else background
    if vector:
        css_w, css_h = RENDER_CSS_WIDTH, max(1, round(RENDER_CSS_WIDTH * height / width))
    else:
        css_w, css_h = int(width), int(height)
    scale = min(cap, (max_pixels / (css_w * css_h)) ** 0.5)
    page = CACHE_DIR / f"{out.stem}.page.html"
    page.write_text(
        "<!DOCTYPE html><html><head><meta charset=\"utf-8\">" + POLICY + fonts +
        f"<style>html,body{{margin:0;background:{background}}}"
        f"svg,img{{display:block;width:{css_w}px;height:{css_h}px;min-width:0}}</style></head>"
        f"<body>{body}</body></html>", encoding="utf-8")
    try:
        _screenshot(find_browser(browser), page, css_w, css_h, scale, out)
    finally:
        page.unlink(missing_ok=True)
    width, height = png_size(out)
    return {"source": str(source), "png": str(out), "width": width, "height": height, "cached": False}


def sample_png(path: Path) -> None:
    """A 64 x 32 PNG for --sample, so the JSON output can be checked without a browser."""
    def chunk(kind: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    rows = b"".join(b"\x00" + bytes([191, 69, 32]) * 64 for _ in range(32))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 64, 32, 8, 2, 0, 0, 0))
                     + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b""))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("target", nargs="?", help="figure path or file:// URL")
    parser.add_argument("--out", type=Path, help="also copy the PNG here")
    parser.add_argument("--browser", help=f"Chrome, Chromium or Edge executable (default: ${BROWSER_ENV}, then "
                                          "the usual install locations)")
    parser.add_argument("--max-pixels", type=int, default=DEFAULT_MAX_PIXELS,
                        help=f"pixel cap for the PNG (default {DEFAULT_MAX_PIXELS})")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    parser.add_argument("--sample", action="store_true", help="render an embedded sample PNG (no browser needed)")
    parser.add_argument("--check", action="store_true", help="only validate the target; print its resolved path")
    args = parser.parse_args()
    sample_dir = tempfile.TemporaryDirectory() if args.sample else None
    try:
        if sample_dir:
            target = Path(sample_dir.name) / "sample.png"
            sample_png(target)
            args.target = str(target)
        if not args.target:
            parser.error("give a figure path or file:// URL (or --sample)")
        source = resolve_source(args.target)
        if args.check:
            result = {"source": str(source), "png": None}
        else:
            result = render(source, args.browser, args.max_pixels)
        if args.out and result["png"]:
            shutil.copyfile(result["png"], args.out)
            result["png"] = str(args.out.resolve())
        code = 0
    except (FigureError, OSError, ValueError, ZeroDivisionError) as error:
        result, code = {"target": args.target, "error": str(error)}, 2
    if args.json:
        print(json.dumps(result, indent=2))
    elif code:
        print(f"render_figure: {result['error']}", file=sys.stderr)
    else:
        print(result["png"] or result["source"])
    return code


if __name__ == "__main__":
    sys.exit(main())
