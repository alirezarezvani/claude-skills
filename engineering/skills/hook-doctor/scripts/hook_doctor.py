#!/usr/bin/env python3
"""hook_doctor.py - find out why a Claude Code hook does not fire, before you
spend an afternoon adding echo statements.

Most hook failures are silent: Claude Code drops an invalid entry, or a whole
file, and the hook just never runs. This script reads every settings file that
can carry hooks and reports each problem with the file, the JSON path and the fix:

  H1  file is not valid JSON (trailing comma, comment): the whole file is ignored
  H2  "hooks" or an event is the wrong shape
  H3  unknown event name ("preToolUse", "PostToolUsage") with the closest real one
  H4  matcher is a list, not a string: the entry never runs, and under PreToolUse,
      PermissionRequest or PreSkillShellCommand nothing else in the file applies
  H5  handler sits directly in the event list, without the nested "hooks" array
  H6  matcher on an event that ignores matchers
  H7  matcher names a tool that does not exist or has the wrong case ("bash")
  H8  comma-separated matcher (only Claude Code 2.1.191 and later read it)
  H9  matcher is not a valid regular expression
  H10 handler type unknown, command missing, timeout not a positive number
  H11 command script missing, not executable, or given as a relative path
  H12 disableAllHooks is on
  H13 hooks put in ~/.claude.json, which holds app state and is never read for hooks
  H14 project hooks in a folder Claude Code has not been told to trust: they are ignored

With --probe it also prints, for each command hook, a shell line that feeds it
a sample event on stdin, so you can run one hook by hand and see its exit code
and output. The script itself never executes a hook.

Stdlib only, read-only, no network. Exit codes: 0 clean, 2 warnings only, 4 errors, 1 bad input.

Usage:
  hook_doctor.py                       # project .claude/settings*.json and ~/.claude/settings.json
  hook_doctor.py --file plugin/hooks/hooks.json
  hook_doctor.py --probe --output json
  hook_doctor.py --sample
"""
from __future__ import annotations

import argparse
import difflib
import json
import os
import re
import shlex
import sys
import tempfile

EVENTS = [
    "SessionStart", "Setup", "UserPromptSubmit", "UserPromptExpansion", "PreSkillShellCommand", "PreToolUse",
    "PermissionRequest", "PermissionDenied", "PostToolUse", "PostToolUseFailure", "PostToolBatch", "Notification",
    "MessageDisplay", "SubagentStart", "SubagentStop", "TaskCreated", "TaskCompleted", "Stop", "StopFailure",
    "Interrupt", "TeammateIdle", "InstructionsLoaded", "ConfigChange", "CwdChanged", "DirectoryAdded", "FileChanged",
    "WorktreeCreate", "WorktreeRemove", "PreCompact", "PostCompact", "PreModelSwitch", "PostModelSwitch",
    "Elicitation", "ElicitationResult", "SessionEnd",
]
TOOL_EVENTS = {"PreToolUse", "PostToolUse", "PostToolUseFailure", "PermissionRequest", "PermissionDenied"}
NO_MATCHER = {"UserPromptSubmit", "PostToolBatch", "Stop", "TeammateIdle", "TaskCreated", "TaskCompleted",
              "WorktreeCreate", "WorktreeRemove", "CwdChanged", "MessageDisplay"}
FILE_BREAKERS = {"PreToolUse", "PermissionRequest", "PreSkillShellCommand"}
MATCHER_VALUES = {
    "SessionStart": {"startup", "resume", "clear", "compact", "fork"},
    "Setup": {"init", "maintenance"},
}
TOOLS = {"Bash", "Read", "Write", "Edit", "MultiEdit", "Glob", "Grep", "LS", "WebFetch", "WebSearch", "Task", "Agent",
         "NotebookEdit", "NotebookRead", "TodoWrite", "TodoRead", "Skill", "ExitPlanMode", "EnterPlanMode", "BashOutput",
         "KillShell", "KillBash", "SlashCommand", "AskUserQuestion", "Monitor", "TaskCreate", "TaskUpdate", "TaskGet",
         "TaskList", "TaskStop", "ToolSearch", "LSP", "Workflow", "SendMessage", "ScheduleWakeup", "CronCreate"}
TYPES = {"command", "http", "mcp_tool", "prompt", "agent"}
HANDLER_KEYS = {"type", "command", "timeout", "if", "prompt", "model", "url", "headers", "allowedEnvVars", "args",
                "onFailure", "async", "statusMessage", "once", "server", "tool", "input", "shell", "env"}
INTERPRETERS = {"python", "python3", "node", "bash", "sh", "zsh", "ruby", "perl", "deno", "bun", "uv", "npx", "pwsh", "powershell"}


def find_sources(root, include_user=True):
    srcs = []
    for rel in (".claude/settings.json", ".claude/settings.local.json"):
        p = os.path.join(root, rel)
        if os.path.isfile(p):
            srcs.append(("project" if "local" not in rel else "local", p))
    home = os.path.expanduser("~")
    cfg = os.environ.get("CLAUDE_CONFIG_DIR") or os.path.join(home, ".claude")
    if include_user:
        p = os.path.join(cfg, "settings.json")
        if os.path.isfile(p):
            srcs.append(("user", p))
    for p in ("/etc/claude-code/managed-settings.json", "/Library/Application Support/ClaudeCode/managed-settings.json"):
        if os.path.isfile(p):
            srcs.append(("managed", p))
    pl = os.path.join(root, "hooks", "hooks.json")
    if os.path.isfile(pl):
        srcs.append(("plugin", pl))
    return srcs


def json_hint(text, err):
    line = text.splitlines()[err.lineno - 1] if err.lineno - 1 < len(text.splitlines()) else ""
    if re.search(r"^\s*(//|#)", line) or "/*" in line:
        return "JSON has no comments; delete the comment"
    prev = text[: err.pos].rstrip()
    if prev.endswith(",") and text[err.pos: err.pos + 1] in "}]":
        return "trailing comma before a closing bracket"
    return "fix the syntax at this position"


class Doctor:
    def __init__(self, root="."):
        self.findings = []
        self.handlers = []
        self.root = os.path.abspath(root)

    def add(self, code, sev, src, path, msg, fix):
        self.findings.append({"code": code, "severity": sev, "file": src, "path": path, "message": msg, "fix": fix})

    def check_file(self, scope, path):
        try:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError) as e:
            self.add("H1", "error", path, "", f"cannot read as UTF-8 text: {e}", "settings files must be UTF-8 JSON")
            return
        if not text.strip():
            return
        try:
            data = json.loads(text)
        except json.JSONDecodeError as e:
            self.add("H1", "error", path, f"line {e.lineno} col {e.colno}",
                     f"not valid JSON ({e.msg}); Claude Code ignores every setting in this file", json_hint(text, e))
            return
        if not isinstance(data, dict):
            self.add("H2", "error", path, "", "top level is not an object", "wrap the settings in { }")
            return
        if os.path.basename(path) == ".claude.json":
            if "hooks" in data:
                self.add("H13", "error", path, "hooks", "hooks in ~/.claude.json are never read (that file holds app state)",
                         "move the hooks object into ~/.claude/settings.json")
            return
        if data.get("disableAllHooks") is True:
            self.add("H12", "warning", path, "disableAllHooks", "disableAllHooks is true: no hook in any file runs", "remove it or set it to false")
        hooks = data.get("hooks") if os.path.basename(path) != "hooks.json" or "hooks" in data else data
        if hooks is None:
            return
        if not isinstance(hooks, dict):
            self.add("H2", "error", path, "hooks", f"\"hooks\" is a {type(hooks).__name__}, not an object keyed by event name",
                     'use {"hooks": {"PreToolUse": [ ... ]}}')
            return
        file_breakers = []
        for event, groups in hooks.items():
            jp = f"hooks.{event}"
            if event not in EVENTS:
                near = difflib.get_close_matches(event, EVENTS, n=1, cutoff=0.6) or [e for e in EVENTS if e.lower() == event.lower()]
                self.add("H3", "error", path, jp, f"unknown event \"{event}\"; its hooks never run",
                         f"rename it to \"{near[0]}\"" if near else "use an event name from the hooks reference (they are case-sensitive)")
                continue
            if not isinstance(groups, list):
                self.add("H2", "error", path, jp, f"value is a {type(groups).__name__}, not a list of matcher groups",
                         f'use "{event}": [{{"matcher": "...", "hooks": [{{"type": "command", "command": "..."}}]}}]')
                continue
            for gi, grp in enumerate(groups):
                gp = f"{jp}[{gi}]"
                if not isinstance(grp, dict):
                    self.add("H2", "error", path, gp, "matcher group is not an object", 'use {"matcher": "...", "hooks": [ ... ]}')
                    continue
                if "hooks" not in grp and ("command" in grp or "type" in grp):
                    self.add("H5", "error", path, gp, "handler is directly in the event list, without the nested \"hooks\" array; it never runs",
                             f'wrap it: {{"matcher": "{grp.get("matcher", "")}", "hooks": [{{"type": "{grp.get("type", "command")}", "command": ...}}]}}')
                    continue
                self.check_matcher(path, event, gp, grp, file_breakers)
                hs = grp.get("hooks")
                if not isinstance(hs, list) or not hs:
                    self.add("H2", "error", path, f"{gp}.hooks", "\"hooks\" must be a non-empty list of handlers", 'add [{"type": "command", "command": "..."}]')
                    continue
                for hi, h in enumerate(hs):
                    self.check_handler(scope, path, event, f"{gp}.hooks[{hi}]", h)
        if file_breakers:
            others = sum(len(v) for k, v in hooks.items() if isinstance(v, list)) - len(file_breakers)
            if others > 0:
                self.add("H4", "error", path, ", ".join(file_breakers),
                         f"a list-valued matcher under PreToolUse or PermissionRequest stops the whole file from applying: none of the other {others} hook group(s) run, and its permissions are not applied either (verified on Claude Code 2.1.358)",
                         "fix that matcher first; the rest of the file comes back with it")

    def check_matcher(self, path, event, gp, grp, file_breakers):
        if "matcher" not in grp:
            return
        m = grp["matcher"]
        if not isinstance(m, str):
            self.add("H4", "error", path, f"{gp}.matcher", f"matcher is a {type(m).__name__}; it must be one string (\"Edit|Write\"); this entry never runs",
                     f"use \"{'|'.join(map(str, m))}\"" if isinstance(m, list) else "use a string")
            if event in FILE_BREAKERS:
                file_breakers.append(gp)
            return
        if event in NO_MATCHER and m not in ("", "*"):
            self.add("H6", "warning", path, f"{gp}.matcher", f"{event} ignores matchers; \"{m}\" filters nothing", "delete the matcher, or filter inside the script")
            return
        if m in ("", "*"):
            return
        if "," in m and "|" not in m:
            self.add("H8", "warning", path, f"{gp}.matcher", f"comma-separated matcher \"{m}\" works only in Claude Code 2.1.191 and later", f"use \"{m.replace(',', '|').replace(' ', '')}\"")
        try:
            re.compile(m)
        except re.error as e:
            self.add("H9", "error", path, f"{gp}.matcher", f"matcher \"{m}\" is not a valid regular expression ({e})", "escape the special characters")
            return
        if event in MATCHER_VALUES:
            bad = [p for p in re.split(r"[|,]", m) if p.strip() and p.strip() not in MATCHER_VALUES[event] and not re.search(r"[.*+?\[\]()]", p)]
            if bad:
                self.add("H7", "error", path, f"{gp}.matcher", f"{event} matches on {', '.join(sorted(MATCHER_VALUES[event]))}; \"{'|'.join(bad)}\" never occurs",
                         f"use one of {', '.join(sorted(MATCHER_VALUES[event]))}")
            return
        if event in TOOL_EVENTS:
            for part in re.split(r"[|,]", m):
                p = part.strip()
                if not p or re.search(r"[.*+?\[\]()^$\\]", p) or p.startswith("mcp__"):
                    continue
                if p not in TOOLS:
                    near = [t for t in TOOLS if t.lower() == p.lower()] or difflib.get_close_matches(p, sorted(TOOLS), n=1, cutoff=0.75)
                    if near:
                        self.add("H7", "error", path, f"{gp}.matcher", f"\"{p}\" matches no tool (matchers are case-sensitive)", f"use \"{near[0]}\"")
                    else:
                        self.add("H7", "warning", path, f"{gp}.matcher", f"\"{p}\" is not a built-in tool name; if it is an MCP tool, write mcp__<server>__<tool>", "check the name with /hooks")

    def check_handler(self, scope, path, event, hp, h):
        if not isinstance(h, dict):
            self.add("H2", "error", path, hp, "handler is not an object", '{"type": "command", "command": "..."}')
            return
        t = h.get("type", "command")
        if t not in TYPES:
            self.add("H10", "error", path, f"{hp}.type", f"unknown handler type \"{t}\"", f"use one of {', '.join(sorted(TYPES))}")
            return
        unknown = sorted(set(h) - HANDLER_KEYS)
        if unknown:
            self.add("H10", "warning", path, hp, f"unrecognised key(s) {', '.join(unknown)} are ignored", "check the spelling against the hooks reference")
        if "timeout" in h and (not isinstance(h["timeout"], (int, float)) or isinstance(h["timeout"], bool) or h["timeout"] <= 0):
            self.add("H10", "error", path, f"{hp}.timeout", f"timeout {h['timeout']!r} is not a positive number of seconds", "use a number such as 30")
        elif isinstance(h.get("timeout"), (int, float)) and h["timeout"] > 600:
            self.add("H10", "warning", path, f"{hp}.timeout", f"timeout {h['timeout']}s: a stuck hook holds the session that long", "keep it under 60s unless the hook really needs more")
        if t == "command":
            cmd = h.get("command")
            if not isinstance(cmd, str) or not cmd.strip():
                if not h.get("args"):
                    self.add("H10", "error", path, f"{hp}.command", "command handler has no command", "add the command to run")
                return
            self.check_command(scope, path, hp, cmd)
            self.handlers.append((path, event, hp, cmd, h.get("timeout")))
        elif t == "http" and not h.get("url"):
            self.add("H10", "error", path, f"{hp}.url", "http handler has no url", "add the url")
        elif t in ("prompt", "agent") and not h.get("prompt"):
            self.add("H10", "error", path, f"{hp}.prompt", f"{t} handler has no prompt", "add the prompt")

    def check_command(self, scope, path, hp, cmd):
        try:
            toks = shlex.split(cmd)
        except ValueError as e:
            self.add("H11", "error", path, f"{hp}.command", f"command does not parse as shell words ({e})", "fix the quoting")
            return
        if not toks:
            return
        prog = toks[0]
        script = None
        if os.path.basename(prog) in INTERPRETERS and len(toks) > 1:
            rest = [x for x in toks[1:] if not x.startswith("-")]
            if rest and re.search(r"\.(py|js|mjs|cjs|ts|sh|rb|pl)$|/", rest[0]):
                script = rest[0]
        elif "/" in prog or prog.startswith(("$", "~", ".")):
            script = prog
        if not script:
            return
        plugin_root = os.path.dirname(os.path.dirname(os.path.abspath(path))) if os.path.basename(path) == "hooks.json" else None
        expanded = (script.replace("${CLAUDE_PROJECT_DIR}", self.root).replace("$CLAUDE_PROJECT_DIR", self.root)
                    .replace("${CLAUDE_PLUGIN_ROOT}", plugin_root or "${CLAUDE_PLUGIN_ROOT}").replace("$CLAUDE_PLUGIN_ROOT", plugin_root or "$CLAUDE_PLUGIN_ROOT"))
        expanded = os.path.expanduser(expanded)
        if "$" in expanded:
            return  # another variable: can't resolve it statically
        if not os.path.isabs(expanded):
            self.add("H11", "warning", path, f"{hp}.command", f"\"{script}\" is relative: it resolves against the session's current directory, which changes when Claude cd's",
                     f"use \"$CLAUDE_PROJECT_DIR\"/{script[2:] if script.startswith('./') else script}" + (" (or ${CLAUDE_PLUGIN_ROOT} in a plugin)" if scope == "plugin" else ""))
            expanded = os.path.join(self.root, expanded)
        if not os.path.exists(expanded):
            self.add("H11", "error", path, f"{hp}.command", f"script \"{script}\" does not exist ({expanded})", "fix the path")
        elif script == prog and not os.access(expanded, os.X_OK):
            self.add("H11", "error", path, f"{hp}.command", f"\"{script}\" is run directly but is not executable", f"chmod +x {expanded}, or run it through its interpreter")

    def probes(self):
        """One shell line per command hook that feeds it a sample event. Printed, never run here."""
        sample = {"session_id": "hook-doctor", "transcript_path": "", "cwd": self.root, "permission_mode": "default"}
        out = []
        for path, event, hp, cmd, timeout in self.handlers:
            payload = dict(sample, hook_event_name=event)
            if event in TOOL_EVENTS:
                payload.update(tool_name="Bash", tool_input={"command": "echo hook-doctor", "description": "hook-doctor probe"})
            if event == "UserPromptSubmit":
                payload["prompt"] = "hook-doctor probe"
            env = f"CLAUDE_PROJECT_DIR={shlex.quote(self.root)}"
            if os.path.basename(path) == "hooks.json":
                env += f" CLAUDE_PLUGIN_ROOT={shlex.quote(os.path.dirname(os.path.dirname(os.path.abspath(path))))}"
            line = f"printf '%s' {shlex.quote(json.dumps(payload))} | {env} sh -c {shlex.quote(cmd)}; echo \"exit=$?\""
            out.append({"file": path, "path": hp, "event": event, "timeout": timeout, "command": line})
        return out


def check_trust(doc, root, srcs):
    proj = [p for s, p in srcs if s in ("project", "local")]
    if not proj:
        return
    try:
        with open(proj[0], encoding="utf-8") as fh:
            if "hooks" not in json.load(fh):
                return
    except (OSError, json.JSONDecodeError):
        return
    cfg = os.environ.get("CLAUDE_CONFIG_DIR")
    state = os.path.join(cfg, ".claude.json") if cfg else os.path.expanduser("~/.claude.json")
    try:
        with open(state, encoding="utf-8") as fh:
            projects = json.load(fh).get("projects", {})
    except (OSError, json.JSONDecodeError, AttributeError):
        return
    here = os.path.realpath(root)
    trusted = any(v.get("hasTrustDialogAccepted") for k, v in projects.items()
                  if isinstance(v, dict) and (here == os.path.realpath(k) or here.startswith(os.path.realpath(k) + os.sep)))
    if not trusted:
        doc.add("H14", "warning", proj[0], "", "this folder is not marked trusted in " + state + "; Claude Code ignores hooks in its .claude files until it is",
                "start `claude` here once and accept the trust prompt, or put the hooks in ~/.claude/settings.json")


def render(rep):
    out = []
    srcs = rep["sources"]
    if not srcs:
        return "hook-doctor: no settings file with hooks found (looked in .claude/settings.json, .claude/settings.local.json, ~/.claude/settings.json, hooks/hooks.json)."
    out.append(f"hook-doctor: {rep['verdict']} - {rep['errors']} error(s), {rep['warnings']} warning(s); {rep['command_hooks']} command hook(s) in {len(srcs)} file(s)")
    for s in srcs:
        out.append(f"  {s['scope']:8} {s['path']}")
    for f in rep["findings"]:
        where = f"{f['file']}" + (f" @ {f['path']}" if f["path"] else "")
        out.append(f"{f['severity'].upper():7} {f['code']} {where}")
        out.append(f"        {f['message']}")
        out.append(f"        fix: {f['fix']}")
    for p in rep.get("probes", []):
        out.append(f"probe   {p['file']} @ {p['path']} ({p['event']})")
        out.append(f"        {p['command']}")
    if rep.get("probes"):
        out.append("Run a probe yourself to test one hook: exit 0 allows, 2 blocks (stderr goes to Claude), anything else is a logged error. "
                   "JSON on stdout must be one object; extra context belongs in hookSpecificOutput.additionalContext.")
    if rep["verdict"] == "CLEAN":
        out.append("Static checks pass. If a hook still does not fire, try --probe, then `claude --debug` and look for the hook name; /hooks lists what loaded.")
    return "\n".join(out)


SAMPLE = {
    ".claude/settings.json": """{
  "hooks": {
    "PreToolUse": [
      { "matcher": "bash", "hooks": [ { "type": "command", "command": ".claude/hooks/guard.sh" } ] },
      { "matcher": ["Edit", "Write"], "hooks": [ { "type": "command", "command": "python3 .claude/hooks/fmt.py", "timeout": "30" } ] }
    ],
    "postToolUse": [ { "matcher": "Edit", "hooks": [ { "type": "command", "command": "echo done" } ] } ],
    "Stop": [ { "type": "command", "command": "say finished" } ],
    "UserPromptSubmit": [ { "matcher": "deploy", "hooks": [ { "type": "command", "command": "$CLAUDE_PROJECT_DIR/.claude/hooks/ctx.sh" } ] } ]
  }
}
""",
    ".claude/hooks/guard.sh": "#!/bin/sh\nexit 0\n",
    ".claude/hooks/ctx.sh": "#!/bin/sh\necho context\n",
}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Find why a Claude Code hook does not fire: static checks of every settings file, optional dry run (stdlib only).")
    ap.add_argument("--root", default=".", help="project root (default: current directory)")
    ap.add_argument("--file", action="append", help="check only this file (settings.json or a plugin hooks/hooks.json); repeatable")
    ap.add_argument("--no-user", action="store_true", help="skip ~/.claude/settings.json")
    ap.add_argument("--probe", action="store_true", help="also print, for each command hook, a shell line that feeds it a sample event (nothing is run)")
    ap.add_argument("--output", choices=["text", "json"], default="text")
    ap.add_argument("--sample", action="store_true", help="check a built-in settings file with planted mistakes")
    a = ap.parse_args(argv)

    if a.sample:
        root = tempfile.mkdtemp(prefix="hook-doctor-")
        for rel, body in SAMPLE.items():
            p = os.path.join(root, rel)
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(body)
        os.chmod(os.path.join(root, ".claude/hooks/ctx.sh"), 0o755)
        srcs = [("project", os.path.join(root, ".claude/settings.json"))]
    else:
        root = a.root
        if not os.path.isdir(root):
            print(f"hook-doctor: no such directory: {root}", file=sys.stderr)
            return 1
        if a.file:
            missing = [f for f in a.file if not os.path.isfile(f)]
            if missing:
                print(f"hook-doctor: no such file: {', '.join(missing)}", file=sys.stderr)
                return 1
            srcs = [("plugin" if os.path.basename(f) == "hooks.json" else "file", f) for f in a.file]
        else:
            srcs = find_sources(root, not a.no_user)
            legacy = os.path.expanduser("~/.claude.json")
            if not a.no_user and os.path.isfile(legacy):
                srcs.append(("app-state", legacy))

    doc = Doctor(root=root)
    for scope, p in srcs:
        doc.check_file(scope, p)
    if not a.sample:
        check_trust(doc, root, srcs)
    order = {"error": 0, "warning": 1}
    doc.findings.sort(key=lambda f: (order[f["severity"]], f["file"], f["path"]))
    errors = sum(f["severity"] == "error" for f in doc.findings)
    warns = len(doc.findings) - errors
    rep = {"sources": [{"scope": s, "path": (p.replace(root, "<sample>") if a.sample else p)} for s, p in srcs if s != "app-state" or os.path.isfile(p)],
           "command_hooks": len(doc.handlers), "errors": errors, "warnings": warns,
           "findings": [dict(f, file=f["file"].replace(root, "<sample>"), fix=f["fix"].replace(root, "<sample>"), message=f["message"].replace(root, "<sample>")) for f in doc.findings] if a.sample else doc.findings,
           "verdict": "BROKEN" if errors else ("SUSPECT" if warns else "CLEAN")}
    if a.probe:
        rep["probes"] = doc.probes()
    print(json.dumps(rep, indent=2) if a.output == "json" else render(rep))
    return 4 if errors else (2 if warns else 0)


if __name__ == "__main__":
    sys.exit(main())
