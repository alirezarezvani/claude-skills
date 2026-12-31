---
name: log-distill
description: "Use when a test run, build or CI job failed and its log is too long to read or paste (pytest, jest, vitest, go test, cargo, tsc, eslint, GitHub Actions). Cuts the log to the failures that explain it: deduplicated, grouped by cause, with the failing step and project frames. log_distill.py, stdlib."
argument-hint: "<log file | - for stdin> [--budget 2000] [--output json]"
license: MIT
metadata:
  version: 1.0.0
  build_pattern: "One deterministic stdlib script: strip ANSI, timestamps and progress bars, detect the runner, parse failure units, deduplicate repeated reports, group by a masked error signature, keep project frames, render to a token budget"
  distinct_from: "incident-commander and observability-designer (production logs and alerting); focused-fix (repairs a feature); agent-run-forensics (agent transcripts, not build logs)"
---

# Log Distill

> **Portability:** one stdlib Python script, no network, no model calls. Works on any text log from any harness or CI system.

A failed CI job is usually one or two causes printed hundreds of times between
thousands of lines of setup. Pasting the whole log into an agent costs tokens
and buries the cause: the LogDx-CI benchmark found the raw log scored worst of
every strategy it tried, at 14x the tokens of a targeted extract
(`references/log_reduction_evidence.md`). `log_distill.py` keeps what explains
the failure and drops the rest, so the first thing the agent reads is the cause.

## Workflow

1. Get the log into a file. GitHub Actions: `gh run view <run-id> --log-failed > ci.log`. Local: `npm test 2>&1 | tee test.log`.
2. Distill it:
   ```bash
   python3 scripts/log_distill.py ci.log            # or: some-command 2>&1 | python3 scripts/log_distill.py -
   ```
3. Read the groups in order. `xN` is how many times the same cause appeared, so fix the largest group first: one fix often clears it.
4. Need a frame or line that was cut? `grep` the full log for the text in the group title. The full log is never modified.
5. After the fix, rerun the failing tests only, then the suite.

## Worked example

The bundled sample is real jest output from a small fixture project (40 failing tests), wrapped in GitHub Actions output:

```text
$ python3 scripts/log_distill.py --sample
log-distill: 40 failure(s), 2 distinct, from 1057 lines (~8877 tokens) of assets/sample_gha_jest.log [jest, github-actions]
summary: Tests:       40 failed, 1 passed, 41 total

## failing step (exit 1): npx jest --ci

[1] x1 test-failure: expect(received).toBe(expected) // Object.is equality Expected: 201 Received: 202
    at test/math.test.js:3

[2] x39 test-failure: TypeError: Cannot read properties of undefined (reading 'f39')
    at src/config.js:2
    in feature 39 is gated, feature 38 is gated, feature 37 is gated, feature 35 is gated and 35 more
    |     > 2 | module.exports.getFlag = (name) => settings.flags[name];

kept ~416 of ~8877 tokens (21.3x smaller).
```

Thirty-nine of the forty failures are one missing `flags` key in `settings.json`,
which is invisible when you scroll the raw log. Measured on real logs
(`references/log_reduction_evidence.md`): a failed GitHub Actions job went from
~9,565 tokens to ~109 (88x), a pytest run from ~4,833 to ~363 with 38 failures
in 3 groups, and a 3 MB, 63,000-line log ran in 0.5 s.

## What it keeps

| Kept | Dropped |
|---|---|
| The failing step and its exit code (GitHub Actions) | ANSI colour, timestamps, `\r` progress bars |
| One copy of each distinct failure, with a count | Repeats of the same failure, including jest's second summary |
| Project frames and the source excerpt | Runtime, `node_modules` and `site-packages` frames |
| Test names that hit each failure | Passing tests, setup and install output |
| The runner's own summary line | Lines over 2,000 chars are cut in the middle |

Runners recognised: pytest (including tracebacks), jest, vitest, go test, cargo
test, tsc, eslint, GitHub Actions. Anything else falls back to generic error
lines.

## Exit codes and output

| Exit | Verdict | Meaning |
|---|---|---|
| 0 | `FAILURES_FOUND` | Failures grouped and printed |
| 0 | `PASSED` | The runner reported success |
| 3 | `NO_FAILURE_MARKERS` | Nothing looked like a failure; the last lines are printed instead |
| 1 | | Empty, binary or missing input |

`--budget N` (tokens, default 2000, minimum 200) caps the output; groups past
the budget are listed by title only. A log that is already small is printed
cleaned rather than distilled. `--output json` gives the same data for a script.

## Limits

- It cannot see a cause that never reached the log, such as an out-of-memory kill with no message. Exit 3 tells you that.
- Grouping masks numbers, paths and quoted strings, so two different `KeyError`s on different keys can land in one group; the group lists every location.
- It reads the log; it does not rerun anything.

## References

- `references/log_reduction_evidence.md`: what the studies measured, and this script's own measurements.
- `references/reading_ci_failures.md`: per-runner signals and how to get the log out of each CI system.
