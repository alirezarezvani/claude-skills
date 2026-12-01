#!/usr/bin/env python3
"""Install, check or remove the figure-view mod for the Herdr desktop app.

The mod makes a Cmd+click on a local figure link (file://...html, svg, png, jpg, gif, webp) open the
figure enlarged in a split pane beside the terminal, instead of the browser.

Exit codes: 0 installed and checked; 1 installed with warnings (no herdr-app to check it, no Chromium
browser, or the active layout does not list the mod yet); 2 failed.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MOD_NAME = "figure-view"
MOD_FILES = ("mod.json", "link.js", "open.py", "figure.py", "viewer.py")
SOURCE = Path(__file__).resolve().parent.parent / "assets" / "herdr-app-mod"
BROWSERS = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
)


def app_home() -> Path:
    return Path(os.environ.get("HERDR_APP_HOME") or Path.home() / ".config" / "herdr-app")


def herdr_app() -> str | None:
    for candidate in (shutil.which("herdr-app"), Path.home() / ".local/bin/herdr-app"):
        if candidate and Path(candidate).is_file():
            return str(candidate)
    return None


def layout_lists_mod(binary: str) -> bool | None:
    """True when the window's layout routes links to the mod; None when that cannot be read."""
    try:
        status = json.loads(subprocess.run([binary, "status"], capture_output=True, text=True,
                                           timeout=15).stdout or "{}")
        layout = json.loads((app_home() / "layouts" / f"{status['layout']}.json").read_text("utf-8"))
    except (OSError, ValueError, KeyError, subprocess.TimeoutExpired):
        return None
    return MOD_NAME in (layout.get("link_handlers") or [])


def install(dest: Path, dry_run: bool, check: bool) -> dict:
    report = {"action": "install", "dest": str(dest), "dry_run": dry_run, "files": [], "warnings": []}
    missing = [name for name in MOD_FILES if not (SOURCE / name).is_file()]
    if missing:
        raise RuntimeError(f"mod sources missing from {SOURCE}: {', '.join(missing)}")
    if sys.platform != "darwin":
        report["warnings"].append("the mod is written for macOS (sips, Chrome paths, /usr/bin/open)")
    if not any(os.access(path, os.X_OK) for path in BROWSERS):
        report["warnings"].append("no Chrome, Edge or Chromium in /Applications: HTML and SVG figures will not render")
    for name in MOD_FILES:
        report["files"].append(str(dest / name))
    if dry_run:
        return report
    dest.mkdir(parents=True, exist_ok=True)
    for name in MOD_FILES:
        shutil.copy2(SOURCE / name, dest / name)
    binary = herdr_app()
    if not check:
        return report
    if binary is None:
        report["warnings"].append("herdr-app not found: run `herdr-app check` on the mod once the app is installed")
        return report
    result = subprocess.run([binary, "check", str(dest)], capture_output=True, text=True, timeout=120)
    report["check"] = (result.stdout + result.stderr).strip()
    if result.returncode != 0:
        raise RuntimeError(f"herdr-app check failed: {report['check']}")
    listed = layout_lists_mod(binary)
    if listed is False:
        report["warnings"].append("the active layout does not list figure-view in link_handlers yet; the app adds "
                                  "it to personal layouts on first sight, shipped layouts need layout.clone first")
    return report


def uninstall(dest: Path, dry_run: bool) -> dict:
    report = {"action": "uninstall", "dest": str(dest), "dry_run": dry_run, "files": [], "warnings": []}
    for name in MOD_FILES:
        if (dest / name).exists():
            report["files"].append(str(dest / name))
            if not dry_run:
                (dest / name).unlink()
    if not dry_run and dest.is_dir() and not any(dest.iterdir()):
        dest.rmdir()
    elif dest.is_dir() and not dry_run:
        report["warnings"].append(f"{dest} still holds other files; left in place")
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="Install, check or remove the figure-view Herdr app mod.")
    parser.add_argument("--dest", type=Path, help="mod folder (default: $HERDR_APP_HOME or ~/.config/herdr-app, "
                                                  "then mods/figure-view)")
    parser.add_argument("--uninstall", action="store_true", help="remove the mod's files")
    parser.add_argument("--dry-run", action="store_true", help="show what would change, change nothing")
    parser.add_argument("--no-check", action="store_true", help="skip `herdr-app check` after copying")
    parser.add_argument("--json", action="store_true", help="print the report as JSON")
    parser.add_argument("--sample", action="store_true",
                        help="dry-run install into a throwaway folder, with no app check (CI JSON-output gate)")
    args = parser.parse_args()
    sample_dir = tempfile.TemporaryDirectory() if args.sample else None
    if sample_dir:
        args.dest, args.dry_run, args.no_check, args.uninstall = Path(sample_dir.name) / MOD_NAME, True, True, False
    dest = args.dest or app_home() / "mods" / MOD_NAME
    try:
        report = uninstall(dest, args.dry_run) if args.uninstall else install(dest, args.dry_run, not args.no_check)
        code = 1 if report["warnings"] else 0
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        report, code = {"action": "uninstall" if args.uninstall else "install", "dest": str(dest),
                        "error": str(error)}, 2
    report["exit_code"] = code
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        verb = "Would " + report["action"] if args.dry_run else report["action"].capitalize() + "ed"
        print(report.get("error") and f"figure-view {report['action']} failed: {report['error']}"
              or f"{verb} figure-view at {dest} ({len(report['files'])} files)")
        for line in report.get("warnings", []):
            print(f"warning: {line}")
        if report.get("check"):
            print(report["check"])
    return code


if __name__ == "__main__":
    sys.exit(main())
