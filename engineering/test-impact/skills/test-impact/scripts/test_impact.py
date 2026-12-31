#!/usr/bin/env python3
"""test_impact.py - pick the tests a change can break, or say when to run them all.

Builds a static import graph for Python, JavaScript/TypeScript and Go, walks it
backwards from the changed files and prints the test files that can reach a
change, with the import chain that links each one, plus the command to run
them. It is conservative on purpose: when a change can affect tests the graph
cannot see (a dependency manifest, a test-runner config, a lockfile, a data
file nothing references, a language it cannot parse), it says RUN_ALL and why.

Stdlib only. Never runs your tests and never uses the network.

Exit codes: 0 a subset was selected, 2 run the full suite (reason printed),
3 no test can be affected (docs-only change), 1 bad input.

Usage:
  test_impact.py --base origin/main            # changes since the merge base, plus uncommitted
  test_impact.py --files src/app/db.py src/ui/Button.tsx
  test_impact.py --base HEAD~1 --output json
  test_impact.py --sample
"""
from __future__ import annotations

import argparse
import ast
import fnmatch
import json
import os
import re
import subprocess
import sys
import warnings
from collections import deque

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "env", "__pycache__", ".tox", ".nox", "dist", "build", "target",
             ".next", ".nuxt", "coverage", ".mypy_cache", ".pytest_cache", ".ruff_cache", "vendor", ".gradle", ".idea", "site-packages"}
PY = (".py",)
JS = (".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".vue", ".svelte")
GO = (".go",)
DOC = (".md", ".mdx", ".rst", ".txt", ".adoc", ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico", ".pdf")
DOC_NAMES = {"LICENSE", "LICENSE.md", "CHANGELOG.md", "README.md", "CODEOWNERS", "AUTHORS", ".gitignore", ".editorconfig",
             "CLAUDE.md", "AGENTS.md", "GEMINI.md", ".prettierrc", ".prettierignore"}
# files that change what every test sees: dependencies, runner config, build config
RUN_ALL_PATTERNS = [
    "package.json", "package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lockb", "bun.lock", "npm-shrinkwrap.json",
    "pyproject.toml", "setup.py", "setup.cfg", "requirements*.txt", "Pipfile", "Pipfile.lock", "poetry.lock", "uv.lock",
    "tox.ini", "pytest.ini", "noxfile.py", ".coveragerc", "go.mod", "go.sum", "go.work", "Cargo.toml", "Cargo.lock",
    "jest.config.*", "jest.setup.*", "vitest.config.*", "vitest.setup.*", "vite.config.*", "vitest.workspace.*",
    "tsconfig*.json", "babel.config.*", ".babelrc*", ".swcrc", "webpack.config.*", "karma.conf.*", "playwright.config.*",
    ".env", ".env.test", "Makefile", ".nvmrc", ".python-version", ".tool-versions",
]
DYNAMIC_PY = re.compile(r"\b(importlib\.import_module|__import__)\s*\(")
DYNAMIC_JS = re.compile(r"\b(require|import)\s*\(\s*(?![\"'`])")


def is_test_file(rel: str) -> bool:
    base = os.path.basename(rel)
    parts = rel.replace("\\", "/").split("/")
    if base.endswith(PY):
        return base.startswith("test_") or base.endswith("_test.py") or (("tests" in parts[:-1] or "test" in parts[:-1]) and base.startswith("test"))
    if base.endswith(JS):
        return bool(re.search(r"\.(test|spec)\.[cm]?[jt]sx?$", base)) or "__tests__" in parts[:-1]
    if base.endswith(GO):
        return base.endswith("_test.go")
    return False


def walk(root: str):
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in SKIP_DIRS and not d.startswith(".")]
        for f in fns:
            yield os.path.relpath(os.path.join(dp, f), root).replace("\\", "/")


# --------------------------------------------------------------------------- python

def py_roots(files):
    roots = {""}
    for f in files:
        if f.endswith(PY):
            parts = f.split("/")
            if parts[0] in ("src", "lib", "python"):
                roots.add(parts[0])
    return sorted(roots, key=len, reverse=True)


def py_module_index(files):
    idx = {}
    roots = py_roots(files)
    for f in files:
        if not f.endswith(PY):
            continue
        for r in roots:
            if r and not f.startswith(r + "/"):
                continue
            rel = f[len(r) + 1:] if r else f
            mod = rel[:-3].replace("/", ".")
            if mod.endswith(".__init__"):
                mod = mod[: -len(".__init__")]
            idx.setdefault(mod, f)
            break
    return idx


def py_imports(root, rel, idx, notes):
    try:
        with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as fh:
            src = fh.read()
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # a project's own SyntaxWarnings are not ours to print
            tree = ast.parse(src)
    except (SyntaxError, ValueError) as e:
        notes["unparsable"].append(f"{rel}: {e.__class__.__name__}")
        return set()
    if DYNAMIC_PY.search(src):
        notes["dynamic"].append(rel)
    here = rel[:-3].replace("/", ".").split(".")
    pkg = here[:-1] if not rel.endswith("__init__.py") else here[:-1]
    out = set()

    def add(mod):
        # "import a.b.c" runs a/__init__.py, a/b/__init__.py and a/b/c.py: every known prefix counts
        parts = mod.split(".") if mod else []
        for k in range(len(parts), 0, -1):
            pre = ".".join(parts[:k])
            if pre in idx:
                out.add(idx[pre])

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                add(a.name)
        elif isinstance(node, ast.ImportFrom):
            if node.level:
                base = pkg[: len(pkg) - (node.level - 1)] if node.level > 1 else pkg
                # strip any source root prefix (src.app -> app)
                base_mod = ".".join(base)
                for r in ("src.", "lib.", "python."):
                    if base_mod.startswith(r):
                        base_mod = base_mod[len(r):]
                mod = f"{base_mod}.{node.module}" if node.module else base_mod
            else:
                mod = node.module or ""
            for a in node.names:
                if mod and f"{mod}.{a.name}" in idx:
                    out.add(idx[f"{mod}.{a.name}"])
            add(mod)
    out.discard(rel)
    return out


# --------------------------------------------------------------------------- javascript / typescript

JS_SPEC = re.compile(
    r"""(?:\bimport\s+(?:type\s+)?(?:[\w*{}\s,$]+\s+from\s+)?|\bexport\s+(?:type\s+)?[\w*{}\s,$]*\s+from\s+|\brequire\s*\(\s*|\bimport\s*\(\s*|\bjest\.mock\s*\(\s*|\bvi\.mock\s*\(\s*)["'`]([^"'`]+)["'`]"""
)
JS_EXTS = [".ts", ".tsx", ".js", ".jsx", ".mjs", ".cjs", ".mts", ".cts", ".vue", ".svelte", ".json"]


def load_ts_paths(root):
    """compilerOptions.paths aliases from tsconfig.json / jsconfig.json (comments tolerated)."""
    for name in ("tsconfig.json", "jsconfig.json"):
        p = os.path.join(root, name)
        if not os.path.isfile(p):
            continue
        try:
            with open(p, encoding="utf-8") as fh:
                txt = fh.read()
            txt = re.sub(r"/\*.*?\*/", "", txt, flags=re.S)
            txt = re.sub(r"(?m)^\s*//[^\n]*$", "", txt)
            txt = re.sub(r",(\s*[}\]])", r"\1", txt)
            co = json.loads(txt).get("compilerOptions", {})
        except (OSError, ValueError):
            continue
        base = co.get("baseUrl", ".")
        return [(k, [os.path.normpath(os.path.join(base, t)).replace("\\", "/") for t in v]) for k, v in (co.get("paths") or {}).items()]
    return []


def js_resolve(spec, rel, fileset, aliases):
    cands = []
    if spec.startswith("."):
        cands.append(os.path.normpath(os.path.join(os.path.dirname(rel), spec)).replace("\\", "/"))
    else:
        for pat, targets in aliases:
            if pat.endswith("/*") and spec.startswith(pat[:-1]):
                rest = spec[len(pat) - 1:]
                cands += [t[:-1] + rest if t.endswith("/*") else t for t in targets]
            elif spec == pat:
                cands += targets
        if not cands:
            return None  # a package from node_modules
    for c in cands:
        stem = re.sub(r"\.(js|jsx|mjs|cjs)$", "", c)  # TS "nodenext" imports ./x.js for ./x.ts
        for p in (c, *[stem + e for e in JS_EXTS], *[c + "/index" + e for e in JS_EXTS]):
            if p in fileset:
                return p
    return None


def js_imports(root, rel, fileset, aliases, notes):
    try:
        with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as fh:
            src = fh.read()
    except OSError:
        return set()
    if DYNAMIC_JS.search(src):
        notes["dynamic"].append(rel)
    out = set()
    for m in JS_SPEC.finditer(src):
        r = js_resolve(m.group(1), rel, fileset, aliases)
        if r and r != rel:
            out.add(r)
    return out


# --------------------------------------------------------------------------- go

def go_module(root):
    p = os.path.join(root, "go.mod")
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as fh:
            m = re.search(r"^module\s+(\S+)", fh.read(), re.M)
            return m.group(1) if m else None
    return None


GO_IMPORT_BLOCK = re.compile(r"^import\s*\((.*?)\)", re.S | re.M)
GO_IMPORT_ONE = re.compile(r'^import\s+(?:\w+\s+)?"([^"]+)"', re.M)


def go_imports(root, rel, gomod, go_dirs):
    try:
        with open(os.path.join(root, rel), encoding="utf-8", errors="replace") as fh:
            src = fh.read()
    except OSError:
        return set()
    specs = GO_IMPORT_ONE.findall(src)
    for blk in GO_IMPORT_BLOCK.findall(src):
        specs += re.findall(r'"([^"]+)"', blk)
    out = set()
    for s in specs:
        if gomod and (s == gomod or s.startswith(gomod + "/")):
            d = s[len(gomod):].lstrip("/") or "."
            out |= go_dirs.get(d, set())
    # same package: every file in a directory sees every other
    d = os.path.dirname(rel) or "."
    out |= {f for f in go_dirs.get(d, set()) if not f.endswith("_test.go")}
    out.discard(rel)
    return out


# --------------------------------------------------------------------------- graph

def build_graph(root):
    files = sorted(walk(root))
    fileset = set(files)
    notes = {"unparsable": [], "dynamic": []}
    idx = py_module_index(files)
    aliases = load_ts_paths(root)
    gomod = go_module(root)
    go_dirs = {}
    for f in files:
        if f.endswith(GO):
            go_dirs.setdefault(os.path.dirname(f) or ".", set()).add(f)
    deps = {}
    for f in files:
        if f.endswith(PY):
            deps[f] = py_imports(root, f, idx, notes)
        elif f.endswith(JS):
            deps[f] = js_imports(root, f, fileset, aliases, notes)
        elif f.endswith(GO):
            deps[f] = go_imports(root, f, gomod, go_dirs)
    # pytest: a conftest.py is in effect for every test below its directory
    for c in [f for f in files if os.path.basename(f) == "conftest.py"]:
        d = os.path.dirname(c)
        for t in files:
            if t.endswith(PY) and is_test_file(t) and (not d or t.startswith(d + "/")):
                deps.setdefault(t, set()).add(c)
    rdeps = {}
    for f, ds in deps.items():
        for d in ds:
            rdeps.setdefault(d, set()).add(f)
    return files, fileset, deps, rdeps, notes


def referencing_files(root, files, target):
    """Source files that mention a data file by name (open('x.yaml'), fixtures, templates)."""
    base = os.path.basename(target)
    hits = []
    for f in files:
        if f.endswith(PY + JS + GO):
            try:
                with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
                    if base in fh.read():
                        hits.append(f)
            except OSError:
                pass
    return hits


def changed_from_git(root, base):
    def git(*a):
        r = subprocess.run(["git", "-C", root, *a], capture_output=True, text=True)
        if r.returncode:
            raise RuntimeError(r.stderr.strip() or f"git {' '.join(a)} failed")
        return [x for x in r.stdout.splitlines() if x.strip()]
    top = git("rev-parse", "--show-toplevel")[0]
    prefix = os.path.relpath(os.path.abspath(root), top).replace("\\", "/")
    names = git("diff", "--name-only", f"{base}...HEAD") + git("diff", "--name-only", "HEAD") + git("ls-files", "--others", "--exclude-standard")
    out = []
    for n in dict.fromkeys(names):
        if prefix not in (".", ""):
            if not n.startswith(prefix + "/"):
                continue
            n = n[len(prefix) + 1:]
        out.append(n)
    return out


def runner_commands(root, tests):
    py = sorted(t for t in tests if t.endswith(PY))
    js = sorted(t for t in tests if t.endswith(JS))
    go = sorted({"./" + os.path.dirname(t) if os.path.dirname(t) else "." for t in tests if t.endswith(GO)})
    cmds = []
    if py:
        cmds.append("python -m pytest " + " ".join(py))
    if js:
        runner = "npx jest"
        pj = os.path.join(root, "package.json")
        if os.path.isfile(pj):
            try:
                with open(pj, encoding="utf-8") as fh:
                    pkg = json.load(fh)
                allp = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
                if "vitest" in allp:
                    runner = "npx vitest run"
                elif "jest" not in allp and "mocha" in allp:
                    runner = "npx mocha"
            except (OSError, ValueError):
                pass
        cmds.append(f"{runner} " + " ".join(js))
    if go:
        cmds.append("go test " + " ".join(go))
    return cmds


def analyse(root, changed, max_tests=150):
    files, fileset, deps, rdeps, notes = build_graph(root)
    tests_all = [f for f in files if is_test_file(f)]
    rep = {"root": root, "changed": changed, "test_files_total": len(tests_all), "selected": [], "reasons": {},
           "run_all": [], "ignored": [], "warnings": [], "commands": []}
    seeds = []
    for c in changed:
        base = os.path.basename(c)
        if any(fnmatch.fnmatch(base, p) for p in RUN_ALL_PATTERNS) or c.startswith(".github/workflows/"):
            rep["run_all"].append(f"{c}: dependency, runner or build config; it can change every test")
            continue
        if c.endswith(DOC) or base in DOC_NAMES or c.startswith(("docs/", "doc/")):
            rep["ignored"].append(c)
            continue
        if c.endswith(PY + JS + GO):
            if c not in fileset:
                # deleted or renamed: whoever imported it breaks
                rep["warnings"].append(f"{c} no longer exists; tests that imported it are found by name only")
                stem = os.path.splitext(base)[0]
                for f in files:
                    if f.endswith(PY + JS + GO):
                        try:
                            with open(os.path.join(root, f), encoding="utf-8", errors="replace") as fh:
                                if re.search(rf"\b{re.escape(stem)}\b", fh.read()):
                                    seeds.append((f, f"mentions deleted {c}"))
                        except OSError:
                            pass
                continue
            seeds.append((c, "changed"))
            continue
        if not os.path.splitext(base)[1] and c not in fileset:
            rep["ignored"].append(c)
            continue
        # data, template, SQL, fixture or a language this script has no graph for
        if base.endswith((".rs", ".java", ".kt", ".scala", ".rb", ".cs", ".swift", ".php", ".c", ".cc", ".cpp", ".h", ".hpp")):
            rep["run_all"].append(f"{c}: no import graph for {os.path.splitext(base)[1]} files")
            continue
        refs = referencing_files(root, files, c)
        if js_resolve("./" + base, os.path.join(os.path.dirname(c), "x.js"), fileset, []) == c:
            refs = refs or [c]
        if not refs:
            rep["run_all"].append(f"{c}: no source file names it, so a test could read it in a way the graph cannot see")
        for r in refs:
            seeds.append((r, f"reads {c}"))

    # breadth-first walk up the reverse import graph; parent[] keeps the shortest chain
    parent, why = {}, {}
    q = deque()
    for f, w in seeds:
        if f not in parent:
            parent[f], why[f] = None, w
            q.append(f)
    while q:
        f = q.popleft()
        for g in sorted(rdeps.get(f, ())):
            if g not in parent:
                parent[g] = f
                q.append(g)
    chain = parent

    def path(t):
        nodes = [t]
        while parent[nodes[-1]] is not None:
            nodes.append(parent[nodes[-1]])
        seed = nodes[-1]
        label = seed if why[seed] == "changed" else f"{seed} ({why[seed]})"
        return " -> ".join([label] + nodes[-2::-1]) if len(nodes) > 1 else f"{label} (the test itself changed)" if why[seed] == "changed" else label

    selected = sorted(f for f in chain if is_test_file(f))
    rep["selected"] = selected
    rep["reasons"] = {t: path(t) for t in selected}
    dyn = sorted(set(notes["dynamic"]) & set(chain))
    if dyn:
        rep["warnings"].append("dynamic imports on the path (the graph may miss what they load): " + ", ".join(dyn[:5]))
    if notes["unparsable"]:
        bad = [u for u in notes["unparsable"] if u.split(":")[0] in chain or u.split(":")[0] in changed]
        if bad:
            rep["run_all"].append("cannot parse " + "; ".join(bad[:3]))
    if len(selected) > max_tests or (len(tests_all) > 5 and len(selected) > 0.6 * len(tests_all)):
        rep["run_all"].append(f"{len(selected)} of {len(tests_all)} test files are affected; the full suite is simpler")
    if not tests_all:
        rep["warnings"].append("no test files found under the root; check --root")
    if rep["run_all"]:
        rep["verdict"] = "RUN_ALL"
    elif selected:
        rep["verdict"] = "SUBSET"
        rep["commands"] = runner_commands(root, selected)
    else:
        rep["verdict"] = "NONE"
        if seeds:
            rep["warnings"].append("the changed code is imported by no test: it is untested, or reached in a way the graph cannot see")
    return rep


def render(rep):
    out = []
    v = rep["verdict"]
    n, tot = len(rep["selected"]), rep["test_files_total"]
    if v == "RUN_ALL":
        out.append(f"test-impact: RUN_ALL - run the full suite ({tot} test files). Why:")
        out += [f"  - {r}" for r in rep["run_all"]]
    elif v == "SUBSET":
        pct = 100 * (1 - n / tot) if tot else 0
        out.append(f"test-impact: SUBSET - {n} of {tot} test files can reach this change ({pct:.0f}% skipped)")
        out += [f"  {t}\n      because {rep['reasons'][t]}" for t in rep["selected"][:60]]
        if n > 60:
            out.append(f"  ... and {n - 60} more (--output json lists all)")
        out.append("run:")
        out += [f"  {c}" for c in rep["commands"]]
    else:
        out.append(f"test-impact: NONE - no test file can reach this change ({len(rep['changed'])} file(s), {len(rep['ignored'])} docs or assets)")
    for w in rep["warnings"]:
        out.append(f"warning: {w}")
    if v == "SUBSET":
        out.append("A subset run is a fast first check, not the merge gate: CI still runs the full suite.")
    return "\n".join(out)


def make_sample(dst):
    tree = {
        "app/__init__.py": "",
        "app/db.py": "import os\n\ndef connect():\n    return os.environ.get('DATABASE_URL', 'sqlite://')\n",
        "app/pricing.py": "def apply_discount(price, pct):\n    return round(price * (1 - pct / 100), 2)\n",
        "app/orders.py": "from app.pricing import apply_discount\nfrom .db import connect\n\ndef total(p):\n    return apply_discount(p, 10)\n",
        "tests/conftest.py": "import pytest\nfrom app.db import connect\n\n@pytest.fixture\ndef db():\n    return connect()\n",
        "tests/test_pricing.py": "from app.pricing import apply_discount\n\ndef test_d():\n    assert apply_discount(100, 15) == 85.0\n",
        "tests/test_orders.py": "from app.orders import total\n\ndef test_t():\n    assert total(100) == 90.0\n",
        "tests/test_health.py": "def test_ok():\n    assert True\n",
        "web/src/money.ts": "export const fmt = (n: number) => `$${n.toFixed(2)}`;\n",
        "web/src/cart.ts": "import { fmt } from './money.js';\nexport const label = (n: number) => fmt(n);\n",
        "web/src/cart.test.ts": "import { label } from './cart';\ntest('label', () => expect(label(1)).toBe('$1.00'));\n",
        "web/src/other.test.ts": "test('x', () => expect(1).toBe(1));\n",
        "README.md": "# demo\n",
    }
    for p, body in tree.items():
        full = os.path.join(dst, p)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as fh:
            fh.write(body)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Select the tests a change can break from a static import graph (Python, JS/TS, Go). Stdlib only.")
    ap.add_argument("--root", default=".", help="project root (default: current directory)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--base", help="git ref to diff against (merge base ... HEAD, plus uncommitted and untracked files)")
    g.add_argument("--files", nargs="+", help="changed files, relative to --root")
    ap.add_argument("--max-tests", type=int, default=150, help="above this many selected files, recommend the full suite (default 150)")
    ap.add_argument("--output", choices=["text", "json"], default="text")
    ap.add_argument("--sample", action="store_true", help="run on a built-in Python + TypeScript sample project")
    a = ap.parse_args(argv)

    if a.sample:
        import tempfile
        tmp = tempfile.mkdtemp(prefix="test-impact-")
        make_sample(tmp)
        root, changed = tmp, ["app/pricing.py", "web/src/money.ts", "README.md"]
    else:
        root = a.root
        if not os.path.isdir(root):
            print(f"test-impact: no such directory: {root}", file=sys.stderr)
            return 1
        if a.files:
            changed = [f.replace("\\", "/")[2:] if f.startswith("./") else f.replace("\\", "/") for f in a.files]
        else:
            try:
                changed = changed_from_git(root, a.base or "HEAD")
            except (RuntimeError, FileNotFoundError, IndexError) as e:
                print(f"test-impact: git failed: {e}. Pass --files instead.", file=sys.stderr)
                return 1
    if not changed:
        print("test-impact: no changed files", file=sys.stderr)
        return 3
    rep = analyse(root, changed, a.max_tests)
    if a.sample:
        rep["root"] = "<sample>"
    print(json.dumps(rep, indent=2) if a.output == "json" else render(rep))
    return {"SUBSET": 0, "RUN_ALL": 2, "NONE": 3}[rep["verdict"]]


if __name__ == "__main__":
    sys.exit(main())
