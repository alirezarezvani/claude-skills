# Hook settings reference

## Contents

- [Where hooks live](#where-hooks-live)
- [Shape](#shape)
- [Events](#events)
- [Matchers](#matchers)
- [Exit codes and output](#exit-codes-and-output)

Checked against the Claude Code hooks reference on 2026-12-31 and against
Claude Code 2.1.358. Hook rules change between releases.

## Where hooks live

| File | Scope |
|---|---|
| `~/.claude/settings.json` | Every project for this user |
| `.claude/settings.json` | This project, committed (needs the folder trusted) |
| `.claude/settings.local.json` | This project, not committed |
| Managed settings | Set by an administrator; wins over all others |
| `<plugin>/hooks/hooks.json` | Installed with a plugin; use `${CLAUDE_PLUGIN_ROOT}` in paths |

Not read for hooks: `~/.claude.json`, or any standalone file you name yourself.
`disableAllHooks: true` in any of these turns every hook off.

## Shape

```json
{
  "hooks": {
    "PreToolUse": [
      {
        "matcher": "Edit|Write",
        "hooks": [
          { "type": "command", "command": "\"$CLAUDE_PROJECT_DIR\"/.claude/hooks/format.sh", "timeout": 30 }
        ]
      }
    ]
  }
}
```

Handler types: `command`, `http`, `mcp_tool`, `prompt`, `agent` (experimental).
`timeout` is in seconds.

## Events

SessionStart, Setup, UserPromptSubmit, UserPromptExpansion, PreSkillShellCommand,
PreToolUse, PermissionRequest, PermissionDenied, PostToolUse, PostToolUseFailure,
PostToolBatch, Notification, MessageDisplay, SubagentStart, SubagentStop,
TaskCreated, TaskCompleted, Stop, StopFailure, Interrupt, TeammateIdle,
InstructionsLoaded, ConfigChange, CwdChanged, DirectoryAdded, FileChanged,
WorktreeCreate, WorktreeRemove, PreCompact, PostCompact, PreModelSwitch,
PostModelSwitch, Elicitation, ElicitationResult, SessionEnd. Names are
case-sensitive.

## Matchers

- One string. A list drops the entry; under PreToolUse or PermissionRequest it stops the whole file applying.
- Case-sensitive regular expression; `|` separates alternatives. Commas work from 2.1.191.
- Matched against the tool name for PreToolUse, PostToolUse, PostToolUseFailure, PermissionRequest and PermissionDenied; MCP tools are `mcp__<server>__<tool>`.
- Matched against the start source for SessionStart (`startup`, `resume`, `clear`, `compact`) and the reason for SessionEnd.
- Ignored on UserPromptSubmit, Stop and several other events; filter inside the script instead.
- Empty or `*` matches everything.

## Exit codes and output

| Exit | Effect |
|---|---|
| 0 | No decision; stdout JSON is read if it starts with `{` |
| 2 | Block; stderr is shown to Claude; stdout JSON is ignored |
| Other | Non-blocking error, logged; the action goes ahead |

Hook input arrives as JSON on stdin with `session_id`, `cwd`,
`hook_event_name`, and for tool events `tool_name` and `tool_input`. Extra
context for Claude goes in `{"hookSpecificOutput": {"hookEventName": ...,
"additionalContext": ...}}`; a top-level `additionalContext` is dropped.
