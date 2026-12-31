#!/usr/bin/env python3
"""agents_md_audit.py - find the lines in CLAUDE.md, AGENTS.md and other agent
instruction files that are no longer true.

An agent trusts its instruction file over the code it reads, so a stale line
does more harm than a missing one. This script checks every instruction file
in a repository against the repository itself:

  A1  dead path       a path the file names does not exist
  A2  dead command    npm/pnpm/yarn/bun script, make or just target, python script that does not exist
  A3  dead import     a Claude Code @import that points at nothing
  A4  wrong tool      the file says npm but the lockfile is pnpm (or yarn, bun, uv, poetry)
  A5  version drift   "Node 18" / "Python 3.10" disagrees with .nvmrc, engines, .python-version or requires-python
  A6  file conflict   two instruction files give different commands for the same job
  A7  shadowed file   AGENTS.md next to a CLAUDE.md that does not import it: Claude Code never reads it
  A8  over budget     a file past the size the harness reads (Codex: 32 KiB combined; Claude Code: 200 lines advised)
  A9  stale by git    the file was last changed N commits ago and files it names were deleted since

Errors (A1-A4) are lines an agent will act on and fail; warnings are drift.
Stdlib only, read-only, no network.

Exit codes: 0 clean, 2 warnings only, 4 at least one error, 1 bad input.

Usage:
  agents_md_audit.py                 # audit the current repository
  agents_md_audit.py --root ~/code/app --output json
  agents_md_audit.py --sample
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import subprocess
import sys
import tempfile

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "target", ".next", "vendor", ".tox", "coverage"}
INSTRUCTION_GLOBS = [
    "CLAUDE.md", "CLAUDE.local.md", ".claude/CLAUDE.md", ".claude/rules/*.md", ".claude/rules/**/*.md",
    "AGENTS.md", "AGENTS.override.md", "GEMINI.md", ".github/copilot-instructions.md", ".github/instructions/*.instructions.md",
    ".cursorrules", ".cursor/rules/*.mdc", ".cursor/rules/**/*.mdc", ".windsurfrules", ".clinerules", "CONVENTIONS.md",
]
NESTED_NAMES = {"CLAUDE.md", "AGENTS.md", "AGENTS.override.md", "GEMINI.md", "CLAUDE.local.md"}
CODEX_MAX_BYTES = 32 * 1024
CLAUDE_ADVISED_LINES = 200

FILE_EXT = r"(?:py|ts|tsx|js|jsx|mjs|cjs|json|ya?ml|toml|md|mdc|sh|go|rs|java|kt|rb|sql|css|scss|html|env|ini|cfg|txt|lock|proto|graphql|tf)"
PATH_TOKEN = re.compile(rf"^(?:\./)?(?:[\w@.~-]+/)*[\w@.-]+(?:\.{FILE_EXT}|/)$")
CODE_SPAN = re.compile(r"`([^`\n]+)`")
MD_LINK = re.compile(r"\]\((?!https?:|mailto:|#)([^)\s#]+)(?:#[^)]*)?\)")
IMPORT = re.compile(r"(?:^|\s)@((?:~|\.{1,2})?/?[\w./-]+\.\w+)")
CMD_START = r"(?:^|&&|;|\|\||\$)\s*"
PM_CMD = re.compile(CMD_START + r"(npm|pnpm|yarn|bun)\s+(?:run\s+)?([\w:.-]+)", re.M)
MAKE_CMD = re.compile(CMD_START + r"(make|just)\s+([\w.-]+)", re.M)
PY_SCRIPT = re.compile(r"\b(?:python3?|uv run|poetry run)\s+(?!-)((?:[\w.-]+/)*[\w.-]+\.py)\b")
NODE_VER = re.compile(r"\bNode(?:\.js)?\s*(?:v|version\s*)?(\d{2})\b", re.I)
PY_VER = re.compile(r"\bPython\s*(3\.\d{1,2})\b")
EXAMPLE_LINE = re.compile(r"(?i)\b(e\.g\.|for example|for instance|example|such as|placeholder|template|you can create|create (a|an|your)|your own|my-|<[a-z-]+>)")
PLACEHOLDER_PART = re.compile(r"(?i)^(domain|name|skill-name|domain-skill|your-[\w-]+|my-[\w-]+|example[\w-]*|foo|bar|xxx|path|to|some-[\w-]+|new-[\w-]+|cs-new-[\w.-]+)$")
TEST_CMD = re.compile(r"(?i)(?:run (?:the )?tests?|tests? (?:with|via|using)|to test)[^`\n]{0,40}`([^`]+)`")
PM_BUILTINS = {"install", "i", "ci", "add", "remove", "rm", "uninstall", "update", "up", "upgrade", "init", "create", "exec", "dlx", "x",
               "publish", "link", "unlink", "audit", "outdated", "ls", "list", "why", "version", "login", "logout", "pack", "cache",
               "config", "set", "info", "view", "help", "run", "install-test", "prune", "dedupe", "rebuild", "workspace",
               "workspaces", "global", "store", "import", "env", "doctor", "fund", "patch", "node", "npx", "pm", "approve-builds"}
LOCKS = {"package-lock.json": "npm", "npm-shrinkwrap.json": "npm", "pnpm-lock.yaml": "pnpm", "yarn.lock": "yarn", "bun.lockb": "bun", "bun.lock": "bun"}
PY_LOCKS = {"uv.lock": "uv", "poetry.lock": "poetry", "Pipfile.lock": "pipenv"}


def walk(root):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS and d not in (".mypy_cache", ".pytest_cache", ".ruff_cache", ".cache", ".idea", ".vscode")]
        for f in fns:
            yield os.path.relpath(os.path.join(dp, f), root).replace("\\", "/")


def find_instruction_files(root, files):
    out = []
    for f in files:
        base = os.path.basename(f)
        if any(fnmatch.fnmatch(f, g) for g in INSTRUCTION_GLOBS) or base in NESTED_NAMES:
            out.append(f)
    return sorted(set(out))


def strip_fences(lines):
    """Yield (lineno, text, in_fence). Instruction files put commands in fences, so those are kept, flagged."""
    fence = False
    for n, ln in enumerate(lines, 1):
        if re.match(r"^\s*(```|~~~)", ln):
            fence = not fence
            continue
        yield n, ln, fence


BAD_JSON = set()


def load_scripts(root, rel_dir):
    """package.json scripts nearest to rel_dir, walking up to the root, plus workspace packages."""
    scripts = set()
    d = rel_dir
    while True:
        p = os.path.join(root, d, "package.json")
        if os.path.isfile(p):
            try:
                with open(p, encoding="utf-8") as fh:
                    scripts |= set((json.load(fh).get("scripts") or {}).keys())
            except (OSError, ValueError):
                BAD_JSON.add(os.path.join(d, "package.json"))
        if not d:
            break
        d = os.path.dirname(d)
    return scripts


def all_package_scripts(root, files):
    s = set()
    for f in files:
        if os.path.basename(f) == "package.json" and "node_modules" not in f:
            try:
                with open(os.path.join(root, f), encoding="utf-8") as fh:
                    s |= set((json.load(fh).get("scripts") or {}).keys())
            except (OSError, ValueError):
                pass
    return s


def make_targets(root, files):
    t = set()
    for f in files:
        base = os.path.basename(f)
        if base in ("Makefile", "makefile", "GNUmakefile") or base.endswith(".mk") or base in ("justfile", "Justfile", ".justfile"):
            try:
                with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
                    for ln in fh:
                        m = re.match(r"^([A-Za-z0-9_.-]+)(?:\s+[^:=]*)?\s*:(?!=)", ln)
                        if m and not m.group(1).startswith("."):
                            t.add(m.group(1))
                        for p in re.findall(r"^\.PHONY:\s*(.+)$", ln):
                            t |= set(p.split())
            except OSError:
                pass
    return t


def exists(root, rel_file, token):
    token = token.strip().rstrip(".,;:")
    if token.startswith("~") or token.startswith("/"):
        return True  # outside the repository: not ours to judge
    d, bases = os.path.dirname(rel_file), []
    while True:  # relative to the file's folder, each parent, then the repo root
        bases.append(d)
        if not d:
            break
        d = os.path.dirname(d)
    for b in bases:
        p = os.path.normpath(os.path.join(root, b, token))
        if os.path.exists(p):
            return True
    return False


def looks_like_path(tok):
    if any(c in tok for c in "*?<>{}$|\"' ") or tok.startswith(("http", "-", "@", "#")) or "://" in tok:
        return False
    if re.match(r"^[\w-]+\.(com|org|io|dev|ai|net)$", tok):
        return False
    return bool(PATH_TOKEN.match(tok)) and ("/" in tok or re.search(rf"\.{FILE_EXT}$", tok))


def subsequence(want, have):
    it = iter(have)
    return all(any(w == h for h in it) for w in want)


def gitignored(root):
    """Return a predicate: is this repo-relative path ignored by git (maintainer-local folders)?"""
    cache = {}

    def check(path):
        if path not in cache:
            try:
                r = subprocess.run(["git", "-C", root, "check-ignore", "-q", path], capture_output=True, timeout=10)
                cache[path] = r.returncode == 0
            except (OSError, subprocess.SubprocessError):
                cache[path] = False
        return cache[path]
    return check


def git(root, *a):
    try:
        r = subprocess.run(["git", "-C", root, *a], capture_output=True, text=True, timeout=30)
        return r.stdout if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def audit(root):
    files = sorted(walk(root))
    fileset = set(files)
    inst = find_instruction_files(root, files)
    # CLAUDE.md -> AGENTS.md symlinks are one file, not two: audit the target once
    real = {}
    for f in inst:
        rp = os.path.realpath(os.path.join(root, f))
        real.setdefault(rp, f)
    links = sorted(f for f in inst if real[os.path.realpath(os.path.join(root, f))] != f)
    inst = [f for f in inst if f not in links]
    findings = []
    per_file = {}
    all_scripts = all_package_scripts(root, files)
    targets = make_targets(root, files)
    lock_pm = sorted({LOCKS[f] for f in fileset if f in LOCKS})
    py_pm = sorted({PY_LOCKS[f] for f in fileset if f in PY_LOCKS})
    node_pin, node_min, py_min = None, False, False
    for name in (".nvmrc", ".node-version"):
        if name in fileset:
            with open(os.path.join(root, name), encoding="utf-8", errors="replace") as fh:
                m = re.search(r"(\d{2})", fh.read())
                node_pin = node_pin or (m.group(1) if m else None)
    if not node_pin and "package.json" in fileset:
        try:
            with open(os.path.join(root, "package.json"), encoding="utf-8") as fh:
                eng = (json.load(fh).get("engines") or {}).get("node", "")
            m = re.search(r"(\d{2})", eng)
            node_pin = m.group(1) if m else None
            node_min = bool(re.search(r">|\^|~|\|\|", eng))
        except (OSError, ValueError):
            pass
    py_pin = None
    if ".python-version" in fileset:
        with open(os.path.join(root, ".python-version"), encoding="utf-8", errors="replace") as fh:
            m = re.search(r"(3\.\d{1,2})", fh.read())
            py_pin = m.group(1) if m else None
    if not py_pin and "pyproject.toml" in fileset:
        with open(os.path.join(root, "pyproject.toml"), encoding="utf-8", errors="replace") as fh:
            m = re.search(r'requires-python\s*=\s*"([^"\d]*)(3\.\d{1,2})', fh.read())
            py_pin = m.group(2) if m else None
            py_min = bool(m and ">" in m.group(1))

    by_base = {}
    dirs = set()
    for x in files:
        by_base.setdefault(os.path.basename(x), []).append(x)
        parts = x.split("/")[:-1]
        for k in range(1, len(parts) + 1):
            dirs.add("/".join(parts[:k]))
    dir_names = {d.rsplit("/", 1)[-1] for d in dirs}
    ignored = gitignored(root)

    cur_file = [""]

    def classify_missing(tok):
        """dead, moved:<path>, or None (a bare generic name, a git-ignored path, an example tree)."""
        t = tok[2:] if tok.startswith("./") else tok
        t = re.sub(r"^(\.\./)+", "", t)
        if "/" not in t.rstrip("/") or ignored(t) or any(PLACEHOLDER_PART.match(p) for p in t.rstrip("/").split("/")):
            return None  # "SKILL.md", "report.json": generic names, not claims about this repo
        if t.endswith("/"):
            d = t.rstrip("/")
            hits = sorted(x for x in dirs if x == d or x.endswith("/" + d))
        else:
            hits = sorted(x for x in by_base.get(os.path.basename(t), []) if x.endswith("/" + t) or x == t)
        if hits:
            here = os.path.dirname(cur_file[0])
            if here and all(h.startswith(here + "/") for h in hits):
                return None  # shorthand relative to a package below this file: the author's intent is clear
            return "moved:" + hits[0]
        same_name = by_base.get(os.path.basename(t), []) if not t.endswith("/") else []
        want = t.split("/")[:-1]
        same_name = [x for x in same_name if subsequence(want, x.split("/")[:-1])]
        if len(same_name) == 1:
            return "moved:" + same_name[0]
        top = t.split("/")[0]
        if top not in dir_names and top not in fileset:
            return None  # a directory this repo never had: an example, a user path or a generated tree
        return "dead"

    def add(code, sev, f, line, msg, fix=""):
        findings.append({"code": code, "severity": sev, "file": f, "line": line, "message": msg, "fix": fix})

    test_cmds = {}
    pm_mentions = {}
    for f in inst:
        path = os.path.join(root, f)
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError as e:
            add("A0", "warning", f, 0, f"cannot read: {e}")
            continue
        if "\x00" in text or text.count("\ufffd") > 20:
            add("A0", "warning", f, 0, "file is binary or not UTF-8; agents read it as noise", "restore the text file")
            per_file[f] = {"bytes": len(text.encode("utf-8")), "lines": 0}
            continue
        lines = text.splitlines()
        per_file[f] = {"bytes": len(text.encode("utf-8")), "lines": len(lines)}
        scripts_here = load_scripts(root, os.path.dirname(f)) | all_scripts
        cur_file[0] = f
        seen = set()
        for n, ln, in_fence in strip_fences(lines):
            # A1 paths in code spans and links
            toks = [m.group(1) for m in CODE_SPAN.finditer(ln)] + [m.group(1) for m in MD_LINK.finditer(ln)]
            if in_fence:
                toks += [t for t in re.split(r"\s+", ln.strip()) if "/" in t]
            for tok in toks:
                tok = tok.strip()
                first = tok.split()[0] if tok.split() else tok
                cand = first if " " in tok else tok
                if looks_like_path(cand) and not exists(root, f, cand) and (f, cand) not in seen:
                    seen.add((f, cand))
                    v = classify_missing(cand)
                    if v == "dead" and EXAMPLE_LINE.search(ln):
                        v = None  # an illustration, not a claim about this repo
                    if v == "dead":
                        add("A1", "error", f, n, f"names `{cand}`, which does not exist", "update the path or delete the line")
                    elif v and v.startswith("moved:"):
                        add("A1", "warning", f, n, f"names `{cand}`, which is not there from the repo root or this file's folder; it is at `{v[6:]}`", "point the line at the current path")
            # A3 @imports (Claude Code skips them inside code spans and fences)
            if not in_fence and f.endswith(".md"):
                bare = CODE_SPAN.sub("", ln)
                for m in IMPORT.finditer(bare):
                    tgt = m.group(1)
                    if not exists(root, f, tgt):
                        add("A3", "error", f, n, f"imports `@{tgt}`, which does not exist", "fix the import path; Claude Code silently drops it")
            # A2 commands
            cmd_text = "\n".join([m.group(1).strip() for m in CODE_SPAN.finditer(ln)] + ([ln.strip()] if in_fence else []))
            for m in PM_CMD.finditer(cmd_text):
                pm, script = m.group(1), m.group(2)
                pm_mentions.setdefault(pm, []).append((f, n))
                if not scripts_here or script.startswith("-"):
                    continue
                explicit_run = "run" in m.group(0).split()[1:2]
                alias = {"t": "test"}.get(script, script)
                if explicit_run or alias in ("test", "start") or (pm != "npm" and script not in PM_BUILTINS):
                    if alias not in scripts_here:
                        add("A2", "error", f, n, f"`{m.group(0)}`: no `{alias}` script in package.json", "rename to an existing script or add it")
            for m in MAKE_CMD.finditer(cmd_text):
                if targets and m.group(2) not in targets and not m.group(2).startswith("-"):
                    add("A2", "error", f, n, f"`{m.group(0)}`: no `{m.group(2)}` target", "rename to an existing target or add it")
                elif not targets and m.group(1) == "make" and not any(os.path.basename(x) in ("Makefile", "makefile", "GNUmakefile") for x in files):
                    add("A2", "error", f, n, f"`{m.group(0)}`: the repository has no Makefile", "replace with the real command")
            for m in PY_SCRIPT.finditer(cmd_text):
                if exists(root, f, m.group(1)) or (f, m.group(1)) in seen:
                    continue
                seen.add((f, m.group(1)))
                v = classify_missing(m.group(1))
                if v == "dead" and not EXAMPLE_LINE.search(ln):
                    add("A2", "error", f, n, f"`{m.group(0)}`: {m.group(1)} does not exist", "update the script path")
                elif v and v.startswith("moved:"):
                    add("A2", "warning", f, n, f"`{m.group(0)}` fails from the repo root or this file's folder; the script is at `{v[6:]}`", "use the current path")
            # A5 versions
            for m in NODE_VER.finditer(ln):
                if node_pin and (int(m.group(1)) < int(node_pin) if node_min else m.group(1) != node_pin):
                    add("A5", "warning", f, n, f"says Node {m.group(1)}; the repo {'needs Node ' + node_pin + ' or later' if node_min else 'pins Node ' + node_pin}", "make the file match the pin")
            for m in PY_VER.finditer(ln):
                lo = tuple(map(int, m.group(1).split("."))) < tuple(map(int, py_pin.split("."))) if py_pin else False
                if py_pin and (lo if py_min else m.group(1) != py_pin) and not re.search(rf"{re.escape(m.group(1))}\s*\+|>=\s*{re.escape(m.group(1))}", ln):
                    add("A5", "warning", f, n, f"says Python {m.group(1)}; the repo {'needs Python ' + py_pin + ' or later' if py_min else 'pins Python ' + py_pin}", "make the file match the pin")
            for m in TEST_CMD.finditer(ln):
                test_cmds.setdefault(f, set()).add(re.sub(r"\s+", " ", m.group(1).strip()))
        # A8 size
        if f.startswith(".claude/") or os.path.basename(f) in ("CLAUDE.md", "CLAUDE.local.md"):
            if len(lines) > CLAUDE_ADVISED_LINES:
                add("A8", "warning", f, 0, f"{len(lines)} lines; Claude Code advises under {CLAUDE_ADVISED_LINES} per file (longer files lower adherence)",
                    "move reference material into files Claude reads on demand")

    # A4 package manager vs lockfile
    if len(lock_pm) == 1:
        actual = lock_pm[0]
        for pm, where in pm_mentions.items():
            if pm != actual:
                f, n = where[0]
                add("A4", "error", f, n, f"says `{pm}` ({len(where)}x) but the lockfile is {actual}'s", f"use `{actual}` commands")
    elif len(lock_pm) > 1:
        add("A4", "warning", "", 0, f"several lockfiles ({', '.join(lock_pm)}); agents will guess the package manager", "delete the ones not in use")
    if py_pm:
        for f in inst:
            try:
                with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
                    t = fh.read()
            except OSError:
                continue
            for n, ln in enumerate(t.splitlines(), 1):
                if re.search(r"`pip install (?!-e|\.|uv|poetry)", ln) and "uv" in py_pm:  # noqa: SEC-AUDITOR - matches instruction text; installs nothing
                    add("A4", "warning", f, n, "says `pip install` but the project is locked with uv", "use `uv add` / `uv sync`")  # noqa: SEC-AUDITOR - message text, installs nothing
                    break

    # A6 conflicting test commands across files
    if len({frozenset(v) for v in test_cmds.values()}) > 1:
        desc = "; ".join(f"{k}: {', '.join(sorted(v))}" for k, v in sorted(test_cmds.items()))
        add("A6", "warning", "", 0, f"instruction files disagree on how to run tests ({desc})", "keep one command in one file and import it")

    # A7 AGENTS.md shadowed by CLAUDE.md
    for f in inst:
        if os.path.basename(f) != "AGENTS.md":
            continue
        d = os.path.dirname(f)
        cm = [x for x in (os.path.join(d, "CLAUDE.md").lstrip("/"), os.path.join(d, ".claude/CLAUDE.md").lstrip("/")) if x in fileset]
        if not cm:
            continue
        cpath = os.path.join(root, cm[0])
        if os.path.islink(cpath) or os.path.islink(os.path.join(root, f)):
            continue
        with open(cpath, encoding="utf-8", errors="replace") as fh:
            ctext = fh.read()
        if not re.search(r"(?:^|\s)@(?:\./)?AGENTS\.md\b", CODE_SPAN.sub("", ctext)):
            add("A7", "warning", f, 0, f"{cm[0]} exists and does not import it, so Claude Code ignores this file by default",
                f"add `@AGENTS.md` to {cm[0]} (or symlink one to the other)")

    # A8 Codex combined size along the root-to-leaf chain
    for f in inst:
        if os.path.basename(f) in ("AGENTS.md", "AGENTS.override.md"):
            chain, d = 0, os.path.dirname(f)
            while True:
                for name in ("AGENTS.override.md", "AGENTS.md"):
                    p = os.path.join(d, name).lstrip("/")
                    if p in per_file:
                        chain += per_file[p]["bytes"]
                        break
                if not d:
                    break
                d = os.path.dirname(d)
            if chain > CODEX_MAX_BYTES:
                add("A8", "warning", f, 0, f"AGENTS.md chain to here is {chain // 1024} KiB; Codex stops reading at 32 KiB (project_doc_max_bytes)",
                    "trim, or raise project_doc_max_bytes in ~/.codex/config.toml")

    # A9 git staleness
    if git(root, "rev-parse", "--git-dir") is not None:
        for f in inst:
            last = git(root, "log", "-1", "--format=%H", "--", f)
            if not last or not last.strip():
                continue
            since = git(root, "rev-list", "--count", f"{last.strip()}..HEAD")
            deleted = git(root, "log", "--diff-filter=D", "--name-only", "--format=", f"{last.strip()}..HEAD") or ""
            gone = sorted({x for x in deleted.splitlines() if x.strip()})
            with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
                txt = fh.read()
            named = [g for g in gone if g in txt or os.path.basename(g) in re.findall(r"[\w.-]+", txt)]
            n_since = int(since.strip()) if since and since.strip().isdigit() else 0
            if named:
                add("A9", "warning", f, 0, f"unchanged for {n_since} commits; since then {len(named)} file(s) it names were deleted ({', '.join(named[:4])})",
                    "review the file against the current tree")

    order = {"error": 0, "warning": 1}
    for pj in sorted(BAD_JSON):
        add("A2", "warning", pj, 0, "package.json does not parse, so its scripts could not be checked (npm will fail too)", "fix the JSON")
    findings.sort(key=lambda x: (order[x["severity"]], x["file"], x["line"]))
    errors = sum(1 for x in findings if x["severity"] == "error")
    warns = len(findings) - errors
    return {"root": root, "instruction_files": per_file, "symlinked": links, "errors": errors, "warnings": warns, "findings": findings,
            "verdict": "STALE" if errors else ("DRIFT" if warns else "CLEAN")}


def render(rep):
    out = []
    files = rep["instruction_files"]
    if not files:
        return "agents-md-audit: no agent instruction files found (CLAUDE.md, AGENTS.md, GEMINI.md, .cursor/rules, copilot-instructions)."
    out.append(f"agents-md-audit: {rep['verdict']} - {rep['errors']} error(s), {rep['warnings']} warning(s) across {len(files)} file(s)")
    for f, m in files.items():
        out.append(f"  {f}  {m['lines']} lines, {m['bytes'] // 1024 if m['bytes'] >= 1024 else m['bytes']}{' KiB' if m['bytes'] >= 1024 else ' B'}")
    for x in rep["findings"]:
        loc = f"{x['file']}:{x['line']}" if x["line"] else (x["file"] or "repo")
        out.append(f"{x['severity'].upper():7} {x['code']} {loc}  {x['message']}")
        if x["fix"]:
            out.append(f"        fix: {x['fix']}")
    return "\n".join(out)


def make_sample(dst):
    tree = {
        "package.json": json.dumps({"name": "demo", "scripts": {"test": "vitest run", "lint": "eslint .", "dev": "vite"}, "engines": {"node": ">=22"}}),
        "pnpm-lock.yaml": "lockfileVersion: '9.0'\n",
        "src/server/index.ts": "export {}\n",
        "CLAUDE.md": "# Demo\n\nRun `npm run test:unit` before pushing. Node 18 is required.\n"
                     "The API lives in `src/api/routes.ts`. See @docs/architecture.md\n\nRun tests with `pnpm test`.\n",
        "AGENTS.md": "# Agents\n\nRun tests with `npm test -- --watch=false`.\nServer entry: `src/server/index.ts`.\n",
    }
    for p, body in tree.items():
        full = os.path.join(dst, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(body)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Audit CLAUDE.md, AGENTS.md and other agent instruction files against the repository (stdlib, read-only).")
    ap.add_argument("--root", default=".", help="repository root (default: current directory)")
    ap.add_argument("--output", choices=["text", "json"], default="text")
    ap.add_argument("--sample", action="store_true", help="audit a built-in sample repository with planted rot")
    a = ap.parse_args(argv)
    if a.sample:
        root = tempfile.mkdtemp(prefix="agents-md-audit-")
        make_sample(root)
    else:
        root = a.root
        if not os.path.isdir(root):
            print(f"agents-md-audit: no such directory: {root}", file=sys.stderr)
            return 1
    rep = audit(root)
    if a.sample:
        rep["root"] = "<sample>"
    print(json.dumps(rep, indent=2) if a.output == "json" else render(rep))
    return {"STALE": 4, "DRIFT": 2, "CLEAN": 0}[rep["verdict"]]


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:  # piped into head
        sys.exit(0)
