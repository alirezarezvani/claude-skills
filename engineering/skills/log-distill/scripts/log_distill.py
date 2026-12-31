#!/usr/bin/env python3
"""log_distill.py - cut a test, build or CI log down to the failures an agent needs.

Reads a log (file or stdin) from pytest, jest/vitest, go test, cargo test, tsc,
eslint, a Python traceback, npm, Maven/Gradle or a GitHub Actions job, and
prints only what explains the failure:

  * each distinct failure once, with how many times it repeated and where
    (39 copies of one TypeError become one block with "x39" and the files);
  * the first occurrence in full (trimmed), because the first error is the
    usual root cause;
  * the runner's own summary line ("2 failed, 1 passed, 36 errors");
  * for GitHub Actions, the failing step's command and its last output lines,
    which catches tools whose errors match no pattern.

It never calls a model or the network. When nothing in the log looks like a
failure it says so, prints the tail and exits 3, so an agent knows to read
the log another way instead of trusting an empty summary.

Exit codes: 0 failures distilled (or the runner reports a pass), 3 no failure
markers found (tail printed), 1 bad input.

Usage:
  log_distill.py build.log
  pytest 2>&1 | log_distill.py -
  log_distill.py ci.log --budget 1500 --output json
  log_distill.py --sample
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

# --------------------------------------------------------------------------- cleaning

ANSI = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07|\x1b[@-Z\\-_]")
GHA_TS = re.compile(r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?Z ?")
GENERIC_TS = re.compile(r"^\[?\d{4}-\d\d-\d\d[ T]\d\d:\d\d:\d\d(?:[.,]\d+)?(?:Z|[+-]\d\d:?\d\d)?\]? ?")


MAX_LINE = 2000


def clean_lines(text: str) -> list[str]:
    out = []
    for raw in text.replace("\r\n", "\n").split("\n"):
        if "\r" in raw:  # progress bars redraw with \r: keep what was left on screen
            raw = raw.rsplit("\r", 1)[-1]
        line = ANSI.sub("", raw)
        line = GHA_TS.sub("", line)
        line = GENERIC_TS.sub("", line).rstrip()
        if len(line) > MAX_LINE:  # minified bundles and base64 blobs: keep both ends
            line = f"{line[:MAX_LINE // 2]} ...[{len(line) - MAX_LINE} chars cut]... {line[-MAX_LINE // 2:]}"
        out.append(line)
    while out and not out[-1]:
        out.pop()
    return out


def tokens(text: str) -> int:
    """Rough token count (chars / 4). Good enough for a budget, not for billing."""
    return (len(text) + 3) // 4


# --------------------------------------------------------------------------- signatures

QUOTED = re.compile(r"'[^']*'|\"[^\"]*\"|`[^`]*`")
HEX = re.compile(r"\b0x[0-9a-fA-F]+\b")
PATHISH = re.compile(r"(?:[A-Za-z]:)?[\w.~-]*(?:[/\\][\w.@~-]+)+")
NUM = re.compile(r"\b\d+(?:\.\d+)?\b")


def signature(msg: str) -> str:
    """Error identity: the message with names, paths and numbers masked.

    "Cannot read properties of undefined (reading 'f38')" and the same message
    with 'f39' are one failure; the source file does not make it unique.
    """
    s = QUOTED.sub("<s>", msg)
    s = HEX.sub("<hex>", s)
    s = PATHISH.sub("<path>", s)
    s = NUM.sub("<n>", s)
    return re.sub(r"\s+", " ", s).strip().lower()[:200]


LOC = re.compile(
    r"(?P<file>(?:[A-Za-z]:)?[\w./\\@~-]*[\w-]\.(?:py|pyi|ts|tsx|js|jsx|mjs|cjs|go|rs|java|kt|kts|scala|rb|cs|c|cc|cpp|h|hpp|swift|php|vue|svelte))"
    r"(?:[:(](?P<line>\d+)(?:[:,](?P<col>\d+))?\)?)"
)
PY_LOC = re.compile(r'File "(?P<file>[^"]+)", line (?P<line>\d+)')


def first_location(lines: list[str], prefer_project: bool = True) -> str | None:
    found = []
    for ln in lines:
        for m in PY_LOC.finditer(ln):
            found.append(f"{m['file']}:{m['line']}")
        for m in LOC.finditer(ln):
            found.append(f"{m['file']}:{m['line']}")
    if not found:
        return None
    if prefer_project:
        for f in found:
            if not re.search(r"node_modules|site-packages|/usr/(lib|local)|\.cargo/registry|/go\d*[.\d]*/src/|hostedtoolcache", f):
                return f
    return found[0]


# --------------------------------------------------------------------------- units

class Unit:
    __slots__ = ("kind", "title", "anchor", "body", "loc", "start")

    def __init__(self, kind, title, anchor, body, loc, start):
        self.kind, self.title, self.anchor, self.body, self.loc, self.start = kind, title, anchor, body, loc, start


def _section(lines, i, stop):
    j = i + 1
    while j < len(lines) and not stop(lines[j]):
        j += 1
    return j


def parse_pytest(lines):
    units, summary = [], []
    hdr = re.compile(r"^_{3,} (.+?) _{3,}$")
    big = re.compile(r"^={5,} .* ={5,}$")
    for i, ln in enumerate(lines):
        if re.match(r"^=+ .*\b(\d+ (failed|error|errors|passed)).* =*$", ln) or re.match(r"^\d+ (failed|passed|error)", ln):
            summary.append(ln.strip("= "))
        m = hdr.match(ln)
        if not m:
            continue
        j = _section(lines, i, lambda s: bool(hdr.match(s) or big.match(s)))
        body = lines[i + 1:j]
        e_lines = [b[1:].strip() for b in body if b.startswith("E ")]
        anchor = e_lines[0] if e_lines else next((b.strip() for b in reversed(body) if b.strip()), m.group(1))
        # the exception type usually sits on the last "path:N: Exc" line
        tail = next((b for b in reversed(body) if re.match(r"^\S+:\d+: \w", b)), "")
        if tail and ":" in anchor and not re.match(r"^\w+(Error|Exception|Warning)\b", anchor):
            pass
        kind = "pytest-error" if "ERROR at" in m.group(1) else "pytest-failure"
        units.append(Unit(kind, m.group(1), anchor, body, first_location([tail] + body) if tail else first_location(body), i))
    return units, summary


def parse_jest(lines):
    units, summary = [], []
    bullet = re.compile(r"^\s{0,4}● (?!Console)(.+)$")
    for i, ln in enumerate(lines):
        if re.match(r"^(Tests|Test Suites|Test Files):\s", ln.strip()):
            summary.append(ln.strip())
        m = bullet.match(ln)
        if not m:
            continue
        j = _section(lines, i, lambda s: bool(bullet.match(s) or re.match(r"^(PASS|FAIL) ", s) or re.match(r"^\s*(Tests|Test Suites|Test Files):", s)))
        body = lines[i + 1:j]
        msgs = [b.strip() for b in body if b.strip() and not b.strip().startswith(("at ", ">", "|")) and not re.match(r"^\d+ \|", b.strip())]
        anchor = msgs[0] if msgs else m.group(1)
        if anchor.startswith("expect(") and len(msgs) > 1:
            anchor = " ".join(msgs[:3])
        units.append(Unit("test-failure", m.group(1).strip(), anchor, body, first_location(body), i))
    return units, summary


def parse_go(lines):
    units, summary = [], []
    for i, ln in enumerate(lines):
        if re.match(r"^(FAIL|ok)\s+\S+\s+[\d.]+s", ln) or ln.strip() == "FAIL":
            summary.append(ln.strip())
        m = re.match(r"^\s*--- FAIL: (\S+)", ln)
        if m:
            j = _section(lines, i, lambda s: bool(re.match(r"^\s*--- (FAIL|PASS|SKIP):|^(FAIL|ok|PASS)\b|^=== RUN", s)))
            body = lines[i + 1:j]
            anchor = next((b.strip() for b in body if b.strip()), "test failed")
            if body and body[0].lstrip().startswith("panic:"):
                anchor = body[0].strip()
            units.append(Unit("test-failure", m.group(1), re.sub(r"^\S+\.go:\d+: ", "", anchor), body, first_location(body) or first_location([anchor]), i))
        elif ln.startswith("panic: ") and not any(u.start < i <= u.start + 3 for u in units):
            j = _section(lines, i, lambda s: bool(re.match(r"^(FAIL|ok)\b", s)))
            body = lines[i:j]
            units.append(Unit("panic", "panic", ln.strip(), body, first_location(body), i))
    return units, summary


def parse_cargo(lines):
    units, summary = [], []
    hdr = re.compile(r"^---- (\S+) stdout ----$")
    for i, ln in enumerate(lines):
        if ln.startswith("test result: "):
            summary.append(ln.strip())
        m = hdr.match(ln)
        if m:
            j = _section(lines, i, lambda s: bool(hdr.match(s) or s.strip() == "failures:" or s.startswith("test result:")))
            body = lines[i + 1:j]
            k = next((n for n, b in enumerate(body) if "panicked at" in b), None)
            anchor = "test failed"
            loc = None
            if k is not None:
                pm = re.search(r"panicked at (.+?):\s*$", body[k])
                loc = pm.group(1) if pm else None
                rest = [b.strip() for b in body[k + 1:] if b.strip() and not b.startswith("note:")]
                anchor = " ".join(rest[:3]) or body[k].strip()
            units.append(Unit("test-failure", m.group(1), anchor, body, loc, i))
        em = re.match(r"^error(\[E\d+\])?: (.+)$", ln)
        if em and not ln.startswith("error: test failed"):
            j = _section(lines, i, lambda s: not s.strip() or s.startswith(("error", "warning")))
            body = lines[i:j]
            units.append(Unit("compile-error", ln.strip(), ln.strip(), body, first_location(body), i))
    return units, summary


TSC = re.compile(r"^(?P<file>[^\s(]+)\((?P<line>\d+),(?P<col>\d+)\): error (?P<code>TS\d+): (?P<msg>.+)$")
TSC2 = re.compile(r"^(?P<file>\S+):(?P<line>\d+):(?P<col>\d+) - error (?P<code>TS\d+): (?P<msg>.+)$")


def parse_tsc(lines):
    units, summary = [], []
    for i, ln in enumerate(lines):
        m = TSC.match(ln) or TSC2.match(ln)
        if m:
            units.append(Unit("type-error", m["code"], f"{m['code']}: {m['msg']}", [ln], f"{m['file']}:{m['line']}", i))
        if re.match(r"^Found \d+ errors?", ln):
            summary.append(ln.strip())
    return units, summary


ESLINT_ROW = re.compile(r"^\s+(\d+):(\d+)\s+(error|warning)\s+(.+?)\s{2,}(\S+)$")


def parse_eslint(lines):
    units, summary, current = [], [], None
    for i, ln in enumerate(lines):
        if re.match(r"^(/|[A-Za-z]:\\|\./|\w).*\.(js|jsx|ts|tsx|mjs|cjs|vue)$", ln):
            current = ln.strip()
            continue
        m = ESLINT_ROW.match(ln)
        if m and current and m.group(3) == "error":
            units.append(Unit("lint-error", m.group(5), f"{m.group(5)}: {m.group(4)}", [f"{current}:{m.group(1)}:{m.group(2)}  {m.group(4)}  {m.group(5)}"], f"{current}:{m.group(1)}", i))
        if re.match(r"^✖ \d+ problems?", ln.strip()):
            summary.append(ln.strip())
    return units, summary


def parse_traceback(lines):
    units = []
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("Traceback (most recent call last)"):
            j = i + 1
            while j < len(lines) and (lines[j].startswith((" ", "\t")) or not lines[j].strip()):
                j += 1
            end = min(j + 1, len(lines))
            body = lines[i:end]
            anchor = lines[j].strip() if j < len(lines) else body[-1].strip()
            units.append(Unit("traceback", anchor.split(":")[0], anchor, body, first_location(body[::-1]), i))
            i = end
        else:
            i += 1
    return units, []


GENERIC_ERR = re.compile(
    r"(?:^|\s|\[)(?:error|ERROR|Error|FATAL|fatal|FAILED|FAILURE|Exception|panic)\b[\]:!]?\s"
    r"|^npm (?:ERR!|error)\s|^\[ERROR\]\s|^E\d{4}\b|^##\[error\]|^::error\b|BUILD FAILED|failed to solve|Segmentation fault|"
    r"\bAssertionError\b|\bUnhandled(?:PromiseRejection)?\b|command not found|No such file or directory|Permission denied|Killed\b|OOMKilled|exit code [1-9]\d*"
)
NOT_ERR = re.compile(r"\b0 (errors?|failed|failures?)\b|\bno errors?\b|errors?: 0\b|\berror_?handl|\bif .*error|echo .*error|::error::.*refusing|\bwarn(ing)?s? as errors|-Werror|--fail-fast|on-error", re.I)


def parse_generic(lines, taken: set[int]):
    units = []
    i = 0
    while i < len(lines):
        ln = lines[i]
        if i in taken or not GENERIC_ERR.search(ln) or NOT_ERR.search(ln) or re.match(r"^##\[(group|endgroup)\]", ln):
            i += 1
            continue
        if re.match(r"^##\[error\]Process completed with exit code", ln):
            i += 1
            continue
        body = lines[max(0, i - 2): i + 4]
        anchor = re.sub(r"^(##\[error\]|::error[^:]*::|npm (ERR!|error)\s+|\[ERROR\]\s+)", "", ln.strip())
        units.append(Unit("error-line", anchor[:80], anchor, body, first_location([ln]), i))
        i += 1
    return units


def gha_failing_steps(lines, tail_n=15):
    """GitHub Actions: the step whose output ends in 'Process completed with exit code N'."""
    steps = []
    for i, ln in enumerate(lines):
        m = re.match(r"^##\[error\]Process completed with exit code (\d+)", ln)
        if not m:
            continue
        start = next((k for k in range(i - 1, -1, -1) if lines[k].startswith("##[group]Run ")), None)
        if start is None:
            continue
        cmd = lines[start][len("##[group]Run "):].strip()
        end_grp = next((k for k in range(start, i) if lines[k].startswith("##[endgroup]")), start)
        out = [x for x in lines[end_grp + 1:i] if x.strip()]
        steps.append({"command": cmd, "exit_code": int(m.group(1)), "last_output": out[-tail_n:], "line": i + 1})
    return steps


NOISE = re.compile(
    r"node_modules/|site-packages/|node:internal|/usr/local/go[\d.]*/src/|/usr/lib/go|\.cargo/registry|hostedtoolcache|"
    r"^\s*(testing\.tRunner|testing\.\(\*T\)|runtime\.|panic\(|created by testing|goroutine \d+ \[)|^(_ )+_?$|^\s*\^+\s*$"
)


def trim_body(body: list[str], limit: int) -> list[str]:
    """First occurrence minus runtime frames, pytest separators and caret underlines."""
    keep = [b for b in body if b.strip() and not NOISE.search(b)]
    return keep[:limit]


# --------------------------------------------------------------------------- detect and assemble

DETECTORS = [
    ("pytest", lambda t: re.search(r"^=+ (FAILURES|ERRORS|short test summary info) =+$|^=+ test session starts =+$", t, re.M)),
    ("jest", lambda t: re.search(r"^\s*● .+|^Tests:\s+\d+ failed|^\s*Test Files\s+\d+ failed", t, re.M)),
    ("go", lambda t: re.search(r"^\s*--- FAIL: |^FAIL\s+\S+\s+[\d.]+s", t, re.M)),
    ("cargo", lambda t: re.search(r"^test result: |^---- \S+ stdout ----$|^error\[E\d+\]", t, re.M)),
    ("tsc", lambda t: re.search(r"\(\d+,\d+\): error TS\d+|:\d+:\d+ - error TS\d+", t)),
    ("eslint", lambda t: re.search(r"^\s+\d+:\d+\s+error\s+.+\s{2,}\S+$|^✖ \d+ problems?", t, re.M)),
]
PARSERS = {"pytest": parse_pytest, "jest": parse_jest, "go": parse_go, "cargo": parse_cargo, "tsc": parse_tsc, "eslint": parse_eslint}


PASS_SUMMARY = re.compile(r"\b\d+ passed\b|\bok\s+\S+\s+[\d.]+s|test result: ok\b|Tests:\s+\d+ passed", re.I)
FAIL_SUMMARY = re.compile(r"\b[1-9]\d* (failed|errors?)\b|\bFAIL\b|FAILED", re.I)


def distill(text: str, budget: int = 2000, max_unit_lines: int = 18, source: str | None = None) -> dict:
    lines = clean_lines(text)
    joined = "\n".join(lines)
    tools = [name for name, det in DETECTORS if det(joined)]
    is_gha = bool(re.search(r"^##\[(group|error|endgroup)\]", joined, re.M))
    if is_gha:
        tools.append("github-actions")

    units, summary = [], []
    for name in tools:
        if name in PARSERS:
            u, s = PARSERS[name](lines)
            units += u
            summary += s
    tb, _ = parse_traceback(lines)
    covered = {u.start for u in units}
    units += [u for u in tb if not any(abs(u.start - c) < 40 for c in covered)] if units else tb
    steps = gha_failing_steps(lines) if is_gha else []

    if not units:
        taken = set()
        units = parse_generic(lines, taken)

    # jest and others print each failure twice (inline, then a summary): count a test once
    seen, uniq = set(), []
    for u in sorted(units, key=lambda x: x.start):
        k = (u.kind, u.title, signature(u.anchor))
        if u.kind not in ("error-line",) and k in seen:
            continue
        seen.add(k)
        uniq.append(u)

    # group by error identity
    groups: dict[tuple, dict] = {}
    for u in uniq:
        key = (u.kind.split("-")[0], signature(u.anchor))
        g = groups.get(key)
        if g is None:
            groups[key] = g = {"kind": u.kind, "message": u.anchor.strip(), "count": 0, "locations": [], "tests": [],
                                "first_line": u.start + 1, "first": trim_body(u.body, max_unit_lines)}
        g["count"] += 1
        if u.loc and u.loc not in g["locations"]:
            g["locations"].append(u.loc)
        if u.title and u.kind not in ("error-line", "type-error", "lint-error") and u.title not in g["tests"]:
            g["tests"].append(u.title)

    ordered = list(groups.values())
    summary = list(dict.fromkeys(summary))
    report = {
        "source": source,
        "tools": tools,
        "input_lines": len(lines),
        "input_tokens": tokens(joined),
        "failures": sum(g["count"] for g in ordered),
        "distinct": len(ordered),
        "groups": ordered,
        "summary": summary,
        "failing_steps": steps,
        "verdict": "FAILURES_FOUND" if (ordered or steps) else ("PASSED" if summary and PASS_SUMMARY.search(" ".join(summary)) and not FAIL_SUMMARY.search(" ".join(summary)) else "NO_FAILURE_MARKERS"),
    }
    report["cleaned"] = joined if tokens(joined) <= budget else None
    if report["verdict"] == "NO_FAILURE_MARKERS":
        report["tail"] = [x for x in lines if x.strip()][-40:]
    return report


def render_text(rep: dict, budget: int) -> str:
    out = []
    src = rep["source"] or "stdin"
    if rep["verdict"] == "NO_FAILURE_MARKERS":
        out.append(f"log-distill: no failure markers in {rep['input_lines']} lines of {src}. Last 40 lines follow; read the log another way before concluding it passed.")
        out += rep.get("tail", [])
        return "\n".join(out)
    if rep["verdict"] == "PASSED":
        out.append(f"log-distill: the runner reports a pass in {rep['input_lines']} lines of {src}.")
        out += [f"summary: {x}" for x in rep["summary"][:4]]
        return "\n".join(out)
    what = (f"{rep['failures']} failure(s), {rep['distinct']} distinct" if rep["failures"]
            else f"{len(rep['failing_steps'])} failing step(s), no test failures parsed")
    out.append(f"log-distill: {what}, from {rep['input_lines']} lines (~{rep['input_tokens']} tokens) of {src}"
               f" [{', '.join(rep['tools']) or 'generic'}]")
    for s in rep["summary"][:4]:
        out.append(f"summary: {s}")
    for st in rep["failing_steps"]:
        out.append("")
        out.append(f"## failing step (exit {st['exit_code']}): {st['command'][:160]}")
        out += [f"  {x}" for x in (st["last_output"][-6:] if rep["groups"] else st["last_output"])]
    full_mode = True
    shown = 0
    for n, g in enumerate(rep["groups"], 1):
        head = f"[{n}] x{g['count']} {g['kind']}: {g['message'][:300]}"
        locs = g["locations"]
        where = ""
        if locs:
            where = "    at " + ", ".join(locs[:5]) + (f" and {len(locs) - 5} more" if len(locs) > 5 else "")
        tests = ""
        if g["tests"] and g["count"] > 1:
            tests = "    in " + ", ".join(g["tests"][:4]) + (f" and {len(g['tests']) - 4} more" if len(g["tests"]) > 4 else "")
        block = [head] + ([where] if where else []) + ([tests] if tests else [])
        if full_mode:
            detail = ["    | " + b for b in g["first"]]
            if tokens("\n".join(out + block + detail)) > budget:
                full_mode = False
            else:
                block += detail
        if not full_mode and tokens("\n".join(out + block)) > budget * 1.25:
            rest = len(rep["groups"]) - shown
            out.append(f"... {rest} more distinct failure(s) over the {budget}-token budget; rerun with --budget {budget * 2} or --output json")
            break
        out.append("")
        out += block
        shown += 1
    kept = tokens("\n".join(out))
    if rep.get("cleaned") and kept >= tokens(rep["cleaned"]):
        return (f"log-distill: {rep['failures']} failure(s) in a log that is already small (~{tokens(rep['cleaned'])} tokens); "
                f"here it is with colour codes and timestamps removed.\n" + rep["cleaned"])
    out.append("")
    ratio = rep["input_tokens"] / kept if kept else 0
    out.append(f"kept ~{kept} of ~{rep['input_tokens']} tokens ({ratio:.1f}x smaller). Full log: {src} (grep it for any frame not shown).")
    return "\n".join(out)


SAMPLE = """\
2026-12-31T07:21:25.4674090Z ##[group]Run npx jest --ci
2026-12-31T07:21:25.4674569Z \x1b[36;1mnpx jest --ci\x1b[0m
2026-12-31T07:21:25.4704273Z ##[endgroup]
FAIL test/feature1.test.js
  \u25cf feature 1 is gated

    TypeError: Cannot read properties of undefined (reading 'f1')

      1 | const settings = require("./settings.json");
    > 2 | module.exports.getFlag = (name) => settings.flags[name];

      at getFlag (src/config.js:2:52)
      at Object.<anonymous> (test/feature1.test.js:2:46)

FAIL test/feature2.test.js
  \u25cf feature 2 is gated

    TypeError: Cannot read properties of undefined (reading 'f2')

      at getFlag (src/config.js:2:52)
      at Object.<anonymous> (test/feature2.test.js:2:46)

FAIL test/math.test.js
  \u25cf adds big

    expect(received).toBe(expected) // Object.is equality

    Expected: 201
    Received: 202

      at Object.toBe (test/math.test.js:3:46)

Tests:       3 failed, 1 passed, 4 total
2026-12-31T07:21:25.7949098Z ##[error]Process completed with exit code 1.
"""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Distill a test, build or CI log to the failures that explain it (stdlib only).")
    ap.add_argument("log", nargs="?", help="log file, or - for stdin")
    ap.add_argument("--budget", type=int, default=2000, help="target size of the text output in tokens (default 2000)")
    ap.add_argument("--max-unit-lines", type=int, default=18, help="lines kept from the first occurrence of each failure (default 18)")
    ap.add_argument("--output", choices=["text", "json"], default="text")
    ap.add_argument("--sample", action="store_true", help="run on a built-in GitHub Actions + jest sample")
    a = ap.parse_args(argv)

    if a.budget < 200:
        ap.error("--budget must be at least 200 tokens")
    if a.sample:
        fx = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "sample_gha_jest.log")
        if os.path.isfile(fx):
            with open(fx, encoding="utf-8") as fh:
                text, src = fh.read(), "assets/sample_gha_jest.log"
        else:
            text, src = SAMPLE, "sample"
    elif not a.log:
        ap.error("give a log file, - for stdin, or --sample")
    elif a.log == "-":
        text, src = sys.stdin.buffer.read().decode("utf-8", "replace"), None
    else:
        if not os.path.isfile(a.log):
            print(f"log-distill: no such file: {a.log}", file=sys.stderr)
            return 1
        with open(a.log, "rb") as fh:
            data = fh.read()
        if b"\x00" in data[:4096]:
            print(f"log-distill: {a.log} looks binary, not a text log", file=sys.stderr)
            return 1
        text, src = data.decode("utf-8", "replace"), a.log
    if not text.strip():
        print("log-distill: the log is empty", file=sys.stderr)
        return 1

    rep = distill(text, a.budget, a.max_unit_lines, src)
    if a.output == "json":
        print(json.dumps(rep, indent=2, ensure_ascii=False))
    else:
        print(render_text(rep, a.budget))
    return 3 if rep["verdict"] == "NO_FAILURE_MARKERS" else 0


if __name__ == "__main__":
    sys.exit(main())
