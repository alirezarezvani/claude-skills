# test-impact

Run only the tests a change can break while you iterate. One deterministic stdlib script builds a static import graph (Python ast with package __init__ and conftest scoping, JS/TS import/require/dynamic import/jest.mock with tsconfig paths aliases, Go packages), walks back from the changed files (git --base or --files) to the test files, prints the import chain for each and one command per runner, and returns run-all for config, lockfile, unparsable or untraceable changes. Mutation-tested: 22 of 22 caught mutants inside the selection at 22.5% of test files. Ships /cs-test-impact and 2 cited references.

## Install

```bash
/plugin marketplace add alirezarezvani/claude-skills
/plugin install test-impact@claude-code-skills
```

Then run `/cs-test-impact`, or ask in plain words; the skill loads on its own. The script also runs on its own:

```bash
python3 skills/test-impact/scripts/test_impact.py --sample
```

## Contents

- `skills/test-impact/SKILL.md`: workflow, worked example, checks and limits
- `skills/test-impact/scripts/`: the stdlib script (`--help`, `--sample`, `--output json`)
- `skills/test-impact/references/`: evidence with sources, and the rules the script applies
- `commands/cs-test-impact.md`: the slash command
- `hooks/`: optional skill router (one hint line when a prompt matches; off with `SKILL_ROUTER=0`)

MIT licensed.
