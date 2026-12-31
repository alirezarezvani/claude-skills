# Hook failure modes

## Contents

- [Real-run results](#real-run-results)
- [Silent failures, by check](#silent-failures-by-check)
- [Adversarial inputs tried](#adversarial-inputs-tried)
- [Sources](#sources)

## Real-run results

Run on 2026-12-31 with Claude Code 2.1.358 in `-p` mode, a clean config
folder, and hooks that append a word to a file when they fire. Prompt: run
`echo hi` with Bash.

| Setup | What fired |
|---|---|
| Hooks in an untrusted project's `.claude/settings.json` | Nothing. Claude Code printed: "This folder is not trusted, so these settings in its .claude files are ignored ... hooks" |
| Same hooks in user settings, one PreToolUse matcher written as `["Edit","Write"]` | Nothing at all, including the correct `PostToolUse` hook. Error: "a PreToolUse/PermissionRequest hook that cannot be loaded may be what guards the permissions declared beside it, so nothing it sits in is applied until the entry is fixed or removed" |
| PreToolUse fixed; a list matcher added under PostToolUse instead | The other hooks fired; only the list-matcher entry was dropped ("matcher ignored") |
| List matcher fixed to `"Edit\|Write"` | `"Bash"` fired, `"bash"` did not; `"PostToolUse"` fired, `"postToolUse"` did not ("Unknown hook event ... was ignored") |

The first two cases printed an error to stderr in `-p` mode. A lowercase tool
name printed nothing: the hook just never ran.

## Silent failures, by check

| Check | The mistake | What Claude Code does |
|---|---|---|
| H1 | Trailing comma or comment in JSON | Ignores the file |
| H3 | `preToolUse`, `PostToolUsage` | Ignores the event (with a warning on 2.1.358) |
| H4 | `"matcher": ["Edit", "Write"]` | Drops the entry; under PreToolUse or PermissionRequest nothing in the file applies, permissions included (observed above) |
| H5 | `{"type": "command", ...}` directly under the event | Entry has no `hooks` array; nothing runs |
| H6 | `matcher` on `UserPromptSubmit` or `Stop` | Matcher ignored; the hook runs on everything |
| H7 | `"bash"`, `"edit"` | Matches no tool; never fires, no message |
| H8 | `"Edit,Write"` | Works from 2.1.191 only; older versions treat it as one name |
| H11 | `.claude/hooks/x.sh` | Resolved against the session's cwd, which moves when Claude runs `cd` |
| H11 | Script not executable | Exits 126; logged as a non-blocking error |
| H13 | Hooks in `~/.claude.json` | That file is app state; hooks there are never read |
| H14 | Project hooks before the trust prompt | Ignored (observed above) |
| probe | `{"additionalContext": "..."}` at top level | Ignored; it belongs in `hookSpecificOutput` |
| probe | Plain text on stdout for `PreToolUse` | Not read as a decision |

## Adversarial inputs tried

Trailing commas, comments, empty files, binary files, a top-level list,
`hooks` as a list, an invalid regex, an unclosed shell quote, an unknown type,
`timeout: true`, `null` handlers, 5,000 hook groups, missing files and a
missing root all give a finding or exit 1, never a traceback. A binary file
first crashed the reader; it now reports H1. All 22 plugin `hooks.json` files
in this repository pass with no finding.

## Sources

1. Claude Code docs, hooks guide. https://code.claude.com/docs/en/hooks-guide
2. Claude Code docs, debug your configuration. https://code.claude.com/docs/en/debug-your-config
3. Claude Code docs, settings. https://code.claude.com/docs/en/settings
4. Claude Code docs, plugins reference (plugin hooks). https://code.claude.com/docs/en/plugins-reference

## Why it does not run your hooks

An earlier draft ran each command hook with a sample event. The repository's
skill security audit flags `shell=True` as critical, and a hook command is a
shell string by definition, so running it means running arbitrary shell. The
script now prints the probe line and leaves the decision to run it with you.
