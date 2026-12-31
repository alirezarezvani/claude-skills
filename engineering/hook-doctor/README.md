# hook-doctor

Find out why a Claude Code hook does not fire. One stdlib script reads user, project, local, managed and plugin hook files and reports invalid JSON, unknown or miscased events, list-valued matchers (which stop a whole file applying under PreToolUse), lowercase tool names, matchers on events that ignore them, missing nested hooks arrays, bad handler fields, missing or non-executable scripts, cwd-relative paths, disableAllHooks, hooks in ~/.claude.json and untrusted project folders; --probe prints a sample-event test line per hook without running it. Read-only. Failure modes checked against Claude Code 2.1.358. Ships /cs-hook-doctor and 2 cited references.

## Install

```bash
/plugin marketplace add alirezarezvani/claude-skills
/plugin install hook-doctor@claude-code-skills
```

Then run `/cs-hook-doctor`, or ask in plain words; the skill loads on its own. The script also runs on its own:

```bash
python3 skills/hook-doctor/scripts/hook_doctor.py --sample
```

## Contents

- `skills/hook-doctor/SKILL.md`: workflow, worked example, checks and limits
- `skills/hook-doctor/scripts/`: the stdlib script (`--help`, `--sample`, `--output json`)
- `skills/hook-doctor/references/`: evidence with sources, and the rules the script applies
- `commands/cs-hook-doctor.md`: the slash command
- `hooks/`: optional skill router (one hint line when a prompt matches; off with `SKILL_ROUTER=0`)

MIT licensed.
