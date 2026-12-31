---
name: agents-md-audit
description: "Use when an agent follows a CLAUDE.md, AGENTS.md or GEMINI.md instruction that no longer works (a moved path, a renamed npm script, the wrong package manager), or before trusting an instruction file in an unfamiliar repo. Checks every file the instructions name against the repo. agents_md_audit.py, stdlib, read-only."
argument-hint: "[--root .] [--output json]"
license: MIT
metadata:
  version: 1.0.0
  build_pattern: "One deterministic stdlib script: finds every agent instruction file, extracts paths, commands, @imports and version claims, and checks each against the working tree, package.json scripts, Makefile/justfile targets, lockfiles, version pins and git history"
  distinct_from: "codebase-onboarding (writes onboarding docs); self-improving-agent (promotes learnings into CLAUDE.md); agent-memory (memory tiers); readme-polish (README prose)"
---

# Agents.md Audit

> **Portability:** one stdlib Python script, read-only, no network. Reads CLAUDE.md, AGENTS.md, GEMINI.md, `.cursor/rules`, `.github/copilot-instructions.md` and `.claude/rules`.

Instruction files go stale quietly. The code moves, the file still says
`src/api/routes.ts`, and every agent session obeys it. Treude and Baltes found
at least one stale reference in 23% of 356 repositories with an agent
instruction file (`references/context_rot_evidence.md`). `agents_md_audit.py`
checks each concrete claim the files make against the repository, so the file
gets fixed once instead of misleading every session.

## Workflow

1. Run it at the repo root:
   ```bash
   python3 scripts/agents_md_audit.py
   ```
2. Fix every ERROR: each one is an instruction that cannot work as written. A WARNING with "it is at `...`" gives the likely new path.
3. Rerun until it exits 0, or until what remains is deliberate (an example in a code block, a path created at run time).
4. Put it in CI or a pre-commit hook if the repo changes often: exit 4 fails the job.

## Worked example

```text
$ python3 scripts/agents_md_audit.py --sample
agents-md-audit: STALE - 4 error(s), 3 warning(s) across 2 file(s)
ERROR   A4 AGENTS.md:3  says `npm` (2x) but the lockfile is pnpm's
ERROR   A2 CLAUDE.md:3  `npm run test:unit`: no `test:unit` script in package.json
ERROR   A1 CLAUDE.md:4  names `src/api/routes.ts`, which does not exist
ERROR   A3 CLAUDE.md:4  imports `@docs/architecture.md`, which does not exist
        fix: fix the import path; Claude Code silently drops it
WARNING A6 repo  instruction files disagree on how to run tests (AGENTS.md: npm test -- --watch=false; CLAUDE.md: pnpm test)
WARNING A7 AGENTS.md  CLAUDE.md exists and does not import it, so Claude Code ignores this file by default
WARNING A5 CLAUDE.md:3  says Node 18; the repo needs Node 22 or later
```

On real repositories: this library's own instruction files gave 14 errors, and
10 of them were real (`engineering-team/CLAUDE.md` names six scripts that no
longer exist anywhere, and `playwright-pro/CLAUDE.md` points at a folder that
was renamed); `openai/codex` and `astral-sh/uv` came out clean.
Precision numbers are in `references/context_rot_evidence.md`.

## Checks

| Code | Severity | Finds |
|---|---|---|
| A1 | error / warning | A path that does not exist; a warning with the new location when the file moved |
| A2 | error | An `npm/pnpm/yarn/bun run` script, `make` or `just` target, or `python script.py` that does not exist |
| A3 | error | An `@path` import (Claude Code) that resolves to nothing; Claude Code drops it silently |
| A4 | error | `npm` instructions in a pnpm/yarn/bun repo, or `pip` in a uv repo |
| A5 | warning | A Node or Python version that contradicts `.nvmrc`, `engines`, `.python-version` or `requires-python` |
| A6 | warning | Two instruction files that give different test commands |
| A7 | warning | An AGENTS.md that Claude Code will not read (a CLAUDE.md exists and does not `@AGENTS.md` it) |
| A8 | warning | A CLAUDE.md over 200 lines, or an AGENTS.md chain over Codex's 32 KiB default |
| A9 | warning | A file the instructions name that git shows was deleted after the instructions were last edited |

To keep noise down it skips bare file names, git-ignored paths, placeholders
(`<name>`, `your-app`), lines that say "example" or "e.g.", and paths whose top
folder never existed in the repo. Exit 0 clean, 2 warnings only, 4 errors, 1 bad input.

## Limits

It checks claims it can verify mechanically. It cannot tell whether advice is
still good ("prefer the v1 client"), and paths built at run time look missing.
Read each ERROR before deleting the line: a few will be intentional.

## References

- `references/context_rot_evidence.md`: the studies, what they measured, and this script's precision on real repos.
- `references/instruction_file_loading.md`: which file each harness loads, in what order, and the size limits.
