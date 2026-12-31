# agents-md-audit

Find the lines in CLAUDE.md, AGENTS.md, GEMINI.md, Cursor rules and Copilot instructions that no longer match the repository. One read-only stdlib script checks every named path (and finds where moved files went), npm/pnpm/yarn/bun scripts, make and just targets, python script paths, Claude Code @imports, package manager vs lockfile, Node and Python versions vs pins, conflicting test commands across files, an AGENTS.md Claude Code will not read, size limits and files deleted after the instructions were last edited. Ships /cs-agents-md-audit and 2 cited references.

## Install

```bash
/plugin marketplace add alirezarezvani/claude-skills
/plugin install agents-md-audit@claude-code-skills
```

Then run `/cs-agents-md-audit`, or ask in plain words; the skill loads on its own. The script also runs on its own:

```bash
python3 skills/agents-md-audit/scripts/agents_md_audit.py --sample
```

## Contents

- `skills/agents-md-audit/SKILL.md`: workflow, worked example, checks and limits
- `skills/agents-md-audit/scripts/`: the stdlib script (`--help`, `--sample`, `--output json`)
- `skills/agents-md-audit/references/`: evidence with sources, and the rules the script applies
- `commands/cs-agents-md-audit.md`: the slash command
- `hooks/`: optional skill router (one hint line when a prompt matches; off with `SKILL_ROUTER=0`)

MIT licensed.
