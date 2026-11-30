#!/usr/bin/env python3
"""Open a figure, enlarged, in the viewer pane beside a terminal in the Herdr app.

link.js runs this on a Cmd+click on a local figure link; it also works from a shell:
    python3 open.py [file:///path/fig.html | /path/fig.png] [--pane <app pane id>]
With no target it reopens the most recent figure.

Exit codes: 0 shown; 2 not a figure this viewer takes, so the app's next handler or opener gets the click; 1 failed.
Rendering runs in a detached child (--render), so a click returns at once and the pane shows "Rendering…".
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

import figure
from figure import FigureError


def _live_pane() -> str | None:
    """The app pane of a running viewer, if there is one."""
    viewer = figure.read_json(figure.VIEWER_FILE) or {}
    try:
        os.kill(int(viewer.get("pid", 0)), 0)
    except (OSError, ValueError):
        return None
    return (figure.read_json(figure.PANE_FILE) or {}).get("pane")


def _show_pane(anchor: str | None) -> None:
    """Reuse the viewer pane, else split one to the right of the clicked terminal's pane, and focus it."""
    pane = _live_pane()
    if pane and figure.app("pane.focus", {"pane": pane}) is not None:
        return
    args = {"direction": "right", "argv": [sys.executable, str(figure.MOD_DIR / "viewer.py")]}
    if anchor:
        args["pane"] = anchor
    result = figure.app("pane.split", args)
    if result is None and anchor:              # the clicked pane may have closed: split the focused one
        args.pop("pane")
        result = figure.app("pane.split", args)
    if not result or not result.get("pane"):
        raise FigureError("The Herdr app could not open the viewer pane; see the figure-view log.")
    figure.write_json(figure.PANE_FILE, {"pane": result["pane"], "terminal": result.get("terminal")})
    figure.app("pane.rename", {"pane": result["pane"], "name": "Figure"})
    figure.app("pane.focus", {"pane": result["pane"]})   # the person clicked to look: keys go to the viewer


def _render(source: Path) -> None:
    """The detached child: render, then tell the viewer through current.json."""
    try:
        png = figure.render(source)
        figure.write_json(figure.CURRENT_FILE, {"source": str(source), "png": str(png), "at": time.time()})
    except FigureError as error:
        figure.log(f"render {source}: {error}")
        figure.write_json(figure.CURRENT_FILE, {"source": str(source), "png": None, "error": str(error),
                                                "at": time.time()})


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("target", nargs="?", default="")
    parser.add_argument("--pane", help="the app pane that was clicked; the viewer opens beside it")
    parser.add_argument("--render", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.render:
        _render(Path(args.render))
        return 0
    try:
        source = figure.resolve_source(args.target) if args.target else figure.latest()
        if source is None:
            raise FigureError("No figure has been opened yet.")
    except FigureError as error:
        print(f"figure-view: {error}", file=sys.stderr)
        return 2
    try:
        figure.remember(source)
        figure.write_json(figure.CURRENT_FILE, {"source": str(source), "png": None, "at": time.time()})
        _show_pane(args.pane)
        subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "--render", str(source)],
                         cwd=figure.MOD_DIR, start_new_session=True, stdin=subprocess.DEVNULL,
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return 0
    except FigureError as error:
        figure.log(f"open {source}: {error}")
        figure.write_json(figure.CURRENT_FILE, {"source": str(source), "png": None, "error": str(error),
                                                "at": time.time()})
        print(f"figure-view: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
