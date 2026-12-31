# Log reduction: what the evidence says

## Contents

- [Why not paste the whole log](#why-not-paste-the-whole-log)
- [The studies](#the-studies)
- [This script, measured](#this-script-measured)
- [Adversarial inputs tried](#adversarial-inputs-tried)
- [Sources](#sources)

## Why not paste the whole log

A failed job prints its cause once or a few times, then repeats it, then wraps
it in setup, install and teardown output. A model reading the raw log spends
most of its tokens on lines that do not bear on the failure, and the studies
below find it also diagnoses worse.

## The studies

| Source | What it measured | Result | Confidence |
|---|---|---|---|
| LogDx-CI (Qin, NUS, arXiv 2605.28876, May 2026) | 35 real CI failure cases, several log-reduction strategies, one model | Raw log: score 0.353 at ~275k tokens and ~$0.39 per case. Last 200 lines: 0.614. Grep for error lines: 0.639 at ~88k tokens. Grep plus tail: 0.670 at ~20k tokens. Above ~120k tokens the model often abstained | Medium: one benchmark, 35 cases |
| GitAuto (Wes Nishio, dev.to) | One production incident | 39 copies of one jest `TypeError` sent to the model; deduplicating cut 390k characters to under 10k. Reported cost about $300. "The error content, not the source file, determines uniqueness" | Low: one team's write-up |
| GitHub, "Improving token efficiency in GitHub Agentic Workflows" (Cox, Kiefer, May 2026) | Token use in agentic workflows | About MCP tool pruning, not logs; cited only for the general point that input size drives cost | Not about logs |

What the evidence supports: keep error lines plus a little context, drop
repeats, keep the end of the failing step. What it does not support: any
specific compression ratio for your logs. Measure on your own.

## This script, measured

All runs on 2026-12-31 with `--budget 2000`. Token counts are the script's
estimate (characters / 4).

| Log | Lines | Before | After | Smaller | Found |
|---|---|---|---|---|---|
| Real failed GitHub Actions job (this repo's CI Quality Gate, run 52922690175) | 668 | ~9,565 | ~109 | 88x | The version-bump failure and its step; ignored the `::error::` text echoed by the script source |
| jest output from a fixture project, 40 failures, wrapped as GHA (`assets/sample_gha_jest.log`) | 1,057 | ~8,877 | ~416 | 21x | 2 causes, one of them x39 |
| pytest output from a fixture project, 38 failures | 644 | ~4,833 | ~363 | 13x | 3 causes: `KeyError: DATABASE_URL` x36, a float assert, a `ValueError` |
| go test output from a fixture | small | | | | The panic and `Total() = 8, want 10` |
| cargo test output from a fixture | small | | | | divide-by-zero panic and an assertion |
| tsc output from a fixture, 4 errors | small | | | | Printed cleaned: distilling would not shrink it |
| 63,180-line jest log (3 MB, the fixture output repeated) | 63,180 | ~531k | under budget | | Ran in 0.5 s |

## Adversarial inputs tried

Empty file, binary file, missing file and `--budget 5` exit 1 with a message.
A log with no failure markers exits 3 and prints its tail. CRLF line endings,
invalid UTF-8, stdin, npm `ERR!` blocks, docker build failures and bare Python
tracebacks are handled. A 2 MB single line used to hang the parser; lines are
now cut to 2,000 characters (both ends kept) and the same input takes 0.1 s.

## Sources

1. Qin, B. "LogDx-CI." arXiv:2605.28876, 2026. https://arxiv.org/abs/2605.28876
2. Nishio, W. "How 39 duplicate Jest errors burned $300 in Claude API costs." dev.to. https://dev.to/gitautoai/how-39-duplicate-jest-errors-burned-300-in-claude-api-costs-47cd
3. Cox, Kiefer. "Improving token efficiency in GitHub Agentic Workflows." GitHub Blog, 2026-05-07. https://github.blog/ai-and-ml/github-copilot/improving-token-efficiency-in-github-agentic-workflows/
4. GitHub CLI manual, `gh run view --log-failed`. https://cli.github.com/manual/gh_run_view
