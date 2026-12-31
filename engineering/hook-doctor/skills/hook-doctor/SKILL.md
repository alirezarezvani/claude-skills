---
name: hook-doctor
description: "Use when a Claude Code hook does not fire, fires on the wrong tool, or its output is ignored: checks every settings.json and plugin hooks.json for the mistakes Claude Code drops silently (wrong event case, list matchers, lowercase tool names, missing nested hooks, bad paths, untrusted folder). hook_doctor.py, stdlib."
argument-hint: "[--root .] [--file path/hooks.json] [--probe] [--output json]"
license: MIT
metadata:
  version: 1.0.0
  build_pattern: "One deterministic stdlib script: reads user, project, local, managed and plugin hook files, validates JSON, event names, matcher shape and values, handler fields and command paths; optional --probe prints a shell line per command hook that feeds it a sample event; it never executes a hook itself"
  distinct_from: "update-config (writes settings); security-guidance (a hook, not a hook checker); skill-retro (grades sessions)"
---

# Hook Doctor

> **Portability:** one stdlib Python script, read-only, no network. It never runs your hooks; `--probe` prints the command to test one by hand.

A hook that never fires gives no error in the session. Claude Code drops an
unknown event, ignores a matcher that names no tool, and refuses the whole file
when one matcher is a list. `hook_doctor.py` reads every file that can carry
hooks and says which entry is wrong, why it is skipped and what to type instead.

## Workflow

1. Run it in the project:
   ```bash
   python3 scripts/hook_doctor.py                     # project, local, user and managed settings
   python3 scripts/hook_doctor.py --file my-plugin/hooks/hooks.json
   ```
2. Fix the errors from the top. A file-level error (H1 invalid JSON, H4 list matcher under PreToolUse) disables everything else in that file, so fix it first and rerun.
3. Still silent? Add `--probe`: for each command hook it prints a shell line that pipes a sample event into it. Run the one you suspect and read its exit code and output against the rules in `references/hook_settings_reference.md` (exit 2 blocks, other non-zero codes are ignored, JSON must be one object).
4. Confirm in a session with `/hooks` (what loaded) or `claude --debug`.

## Worked example

```text
$ python3 scripts/hook_doctor.py --sample
hook-doctor: BROKEN - 8 error(s), 3 warning(s); 3 command hook(s) in 1 file(s)
ERROR   H7 .claude/settings.json @ hooks.PreToolUse[0].matcher
        "bash" matches no tool (matchers are case-sensitive)
        fix: use "Bash"
ERROR   H4 .claude/settings.json @ hooks.PreToolUse[1]
        a list-valued matcher under PreToolUse or PermissionRequest stops the whole file from applying: none of the other 4 hook group(s) run, and its permissions are not applied either (verified on Claude Code 2.1.358)
ERROR   H5 .claude/settings.json @ hooks.Stop[0]
        handler is directly in the event list, without the nested "hooks" array; it never runs
ERROR   H3 .claude/settings.json @ hooks.postToolUse
        unknown event "postToolUse"; its hooks never run
        fix: rename it to "PostToolUse"
WARNING H6 .claude/settings.json @ hooks.UserPromptSubmit[0].matcher
        UserPromptSubmit ignores matchers; "deploy" filters nothing
```

**Checked against the real thing.** A settings file with these mistakes was run
through Claude Code 2.1.358 (`references/hook_failure_modes.md`): with a list
matcher under PreToolUse, none of the file's hooks fired, including the correct ones (under PostToolUse only that entry was dropped); after
fixing it, `"bash"` and `"postToolUse"` stayed silent while `"Bash"` and
`"PostToolUse"` fired; and project hooks were ignored until the folder was
trusted. Every plugin `hooks.json` in this repository (22 files) comes out clean.

## Checks

| Code | Finds |
|---|---|
| H1 | Invalid JSON (trailing comma, comment): the whole file is ignored |
| H2 | `hooks`, an event or a group with the wrong shape |
| H3 | Unknown or miscased event name, with the closest real one |
| H4 | Matcher given as a list: the entry never runs; under PreToolUse or PermissionRequest the whole file stops applying |
| H5 | Handler placed without the nested `"hooks": [...]` array |
| H6 | Matcher on an event that ignores matchers (`UserPromptSubmit`, `Stop`, ...) |
| H7 | Matcher that names no tool (`bash`, `edit`) or a value the event never sends |
| H8 | Comma-separated matcher (read only from Claude Code 2.1.191) |
| H9 | Matcher that is not a valid regular expression |
| H10 | Unknown handler type, missing command/url/prompt, bad timeout, unknown keys |
| H11 | Command script missing, not executable, or relative to a cwd that changes |
| H12 | `disableAllHooks: true` |
| H13 | Hooks put in `~/.claude.json`, which is never read for hooks |
| H14 | Project hooks in a folder not yet trusted: they are ignored |

Exit 0 clean, 2 warnings only, 4 errors, 1 bad input.

## Limits

Claude Code's hook schema changes between releases; the event list and rules
here were checked against the hooks reference and Claude Code 2.1.358 on
2026-12-31. A matcher can be valid and still not match what you expect: a `--probe` line
sends a `Bash` tool event, not your real traffic. Static checks cannot see what
a script does at run time; `--probe` and `claude --debug` can.

## References

- `references/hook_failure_modes.md`: each silent failure, the documented rule, and the real-run results.
- `references/hook_settings_reference.md`: where hooks live, precedence, events, matcher rules and exit codes.
