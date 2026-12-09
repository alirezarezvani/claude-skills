#!/usr/bin/env python3
"""test_vendor_materialization.py — vendor/ trees must be real files, not symlinks.

A plugin ships a `vendor/` tree so it keeps working when it is installed on its
own (a marketplace install only copies the plugin directory, so a `../../`
reference to a sibling plugin resolves to nothing). Those trees were relative
symlinks, which a checkout made with `core.symlinks=false` — what
`claude plugin marketplace add` produces on Windows — writes as a 30-60 byte
pointer file. Every `${CLAUDE_PLUGIN_ROOT}/vendor/...` command in
`compliance-os`, `c-level-agents` and `engineering/write-a-skill` then points at
a file where a directory is expected (issue #1196).

Guards:
  V1  no tracked entry under any `*/vendor/` is a symlink (git mode 120000)
  V2  every `${CLAUDE_PLUGIN_ROOT}/vendor/...` reference resolves to a real
      path inside its own plugin, on any checkout setting

Run: python3 scripts/test_vendor_materialization.py
"""

import json
import os
import re
import subprocess
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RE_PLUGIN_ROOT = re.compile(r"\$\{CLAUDE_PLUGIN_ROOT\}/([A-Za-z0-9_\-./]+)")
MARKETPLACE = os.path.join(".claude-plugin", "marketplace.json")


def vendor_symlinks():
    """Tracked paths under any */vendor/ whose git mode is a symlink (120000)."""
    try:
        out = subprocess.run(
            ["git", "ls-files", "-s"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            timeout=120,
        )
    except (OSError, subprocess.SubprocessError):
        return None
    if out.returncode != 0:
        return None
    found = []
    for line in out.stdout.splitlines():
        if "\t" not in line:
            continue
        meta, path = line.split("\t", 1)
        if meta.split(" ")[0] == "120000" and "/vendor/" in path:
            found.append(path)
    return found


def plugin_sources():
    """(name, absolute source dir) for every plugin the marketplace lists locally."""
    path = os.path.join(REPO_ROOT, MARKETPLACE)
    with open(path, encoding="utf-8") as fh:
        data = json.load(fh)
    plugins = data.get("plugins", data if isinstance(data, list) else [])
    out = []
    for plugin in plugins:
        source = str(plugin.get("source") or plugin.get("path") or "")
        if not source.startswith("./"):
            continue
        out.append((plugin.get("name") or source, os.path.join(REPO_ROOT, source[2:])))
    return out


def markdown_files(root, stop_dirs=()):
    """Markdown under a plugin root, without descending into a nested plugin.

    `${CLAUDE_PLUGIN_ROOT}` is the owning plugin, so a bundle plugin like
    `./engineering` must not claim the files of `./engineering/write-a-skill`.
    """
    stop = {os.path.normcase(os.path.abspath(d)) for d in stop_dirs if d != root}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d
            for d in dirnames
            if d not in {".git", "node_modules"}
            and os.path.normcase(os.path.abspath(os.path.join(dirpath, d))) not in stop
        ]
        for name in filenames:
            if name.endswith(".md"):
                yield os.path.join(dirpath, name)


class TestVendorMaterialization(unittest.TestCase):
    def test_no_vendor_symlinks(self):
        """V1: a vendor tree shipped as a symlink breaks on core.symlinks=false."""
        found = vendor_symlinks()
        if found is None:
            self.skipTest("git ls-files unavailable")
        self.assertEqual(
            [],
            found,
            f"{len(found)} vendor entr(ies) are still symlinks; a Windows checkout "
            f"writes them as pointer files: {found[:10]}",
        )

    def test_plugin_vendor_refs_resolve_inside_plugin(self):
        """V2: every ${CLAUDE_PLUGIN_ROOT}/vendor/... ref must land on something real."""
        broken = []
        sources = [(name, root) for name, root in plugin_sources() if os.path.isdir(root)]
        all_roots = [root for _, root in sources]
        for name, root in sources:
            for path in markdown_files(root, stop_dirs=all_roots):
                with open(path, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
                for ref in RE_PLUGIN_ROOT.findall(text):
                    if "vendor/" not in ref:
                        continue
                    target = os.path.normpath(os.path.join(root, ref.rstrip("/")))
                    if not os.path.exists(target):
                        broken.append(f"{os.path.relpath(path, REPO_ROOT)}: {ref}")
        self.assertEqual([], broken, f"{len(broken)} vendor reference(s) do not resolve: {broken[:10]}")


if __name__ == "__main__":
    unittest.main(verbosity=2)
