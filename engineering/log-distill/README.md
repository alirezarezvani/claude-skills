# log-distill

Cut a failed test, build or CI log to the failures that explain it before an agent reads it. One deterministic stdlib script strips ANSI, timestamps and progress bars, detects the runner (pytest, jest, vitest, go test, cargo, tsc, eslint, GitHub Actions), deduplicates repeated reports, groups failures by a masked error signature with counts, keeps project frames and the failing step, and renders to a token budget. Measured 88x smaller on a real failed GitHub Actions job. Ships /cs-log-distill and 2 cited references. No network, no model calls.

## What it buys you

Fewer tokens and the same answer every time, not a better answer. In our with/without eval on Sonnet, the agent found the same root cause with and without the skill on one real failed GitHub Actions log; the skill cut that log from about 9,565 to about 109 tokens. That 88x figure is one log; the jest and pytest fixtures shrank 21x and 13x.

## Install

```bash
/plugin marketplace add alirezarezvani/claude-skills
/plugin install log-distill@claude-code-skills
```

Then run `/cs-log-distill`, or ask in plain words; the skill loads on its own. The script also runs on its own:

```bash
python3 skills/log-distill/scripts/log_distill.py --sample
```

## Contents

- `skills/log-distill/SKILL.md`: workflow, worked example, checks and limits
- `skills/log-distill/scripts/`: the stdlib script (`--help`, `--sample`, `--output json`)
- `skills/log-distill/references/`: evidence with sources, and the rules the script applies
- `commands/cs-log-distill.md`: the slash command
- `hooks/`: optional skill router (one hint line when a prompt matches; off with `SKILL_ROUTER=0`)

MIT licensed.
