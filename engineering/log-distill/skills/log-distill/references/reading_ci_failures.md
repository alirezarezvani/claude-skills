# Reading CI failures by runner

## Contents

- [Getting the log out](#getting-the-log-out)
- [What each runner prints](#what-each-runner-prints)
- [Patterns worth knowing](#patterns-worth-knowing)

## Getting the log out

| System | Command |
|---|---|
| GitHub Actions | `gh run view <run-id> --log-failed > ci.log` (only failed steps), or `--log` for everything |
| GitHub Actions, one job | `gh run view --job <job-id> --log > ci.log` |
| GitLab CI | `glab ci trace <job-id> > ci.log`, or download the raw job log |
| Local | `<command> 2>&1 \| tee run.log`, then `python3 scripts/log_distill.py run.log` |

Use `--log-failed` when you can: the script works either way, but a smaller
input is faster and leaves less room for a misleading line.

## What each runner prints

| Runner | Failure marker the script uses | Watch for |
|---|---|---|
| pytest | `FAILED path::test`, `E   ` lines, tracebacks, `_ _ _` separators | The short summary at the end lists every failure once |
| jest | `●` blocks; the summary repeats each one | The script counts each failure once, not twice |
| vitest | `FAIL` lines and `AssertionError` blocks | Same duplication as jest |
| go test | `--- FAIL:`, `panic:`, `want ... got` | A panic stops the package; later tests never ran |
| cargo test | `---- name stdout ----`, `panicked at` | `failures:` section repeats the names |
| tsc | `file(line,col): error TSnnnn` | Output is short; it is printed cleaned, not grouped |
| eslint | `file` then `line:col error rule` | Counted per rule and file |
| GitHub Actions | `##[group]Run <cmd>`, `##[error]Process completed with exit code N` | The step's last lines usually say why |

## Patterns worth knowing

- **One cause, many failures.** A group with a large `xN` and one project frame is usually missing config, a bad fixture or a shared helper. Fix it first.
- **The first error is not always the cause.** Install and setup steps can print errors and still succeed; the failing step is the one with the non-zero exit.
- **Echoed scripts.** A workflow that prints its own source shows `::error::` text that never ran; the script only trusts the runner's `##[error]` marker.
- **Flaky or late failures.** If a failure appears only in the last of several retries, suspect shared state between tests, not the code under test.
- **Nothing found (exit 3).** Look for an out-of-memory kill, a timeout set by the CI system, or a step cancelled by a concurrency rule: those often leave no error line.
