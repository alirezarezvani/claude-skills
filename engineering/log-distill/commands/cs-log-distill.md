---
disable-model-invocation: true
description: "Cut a failed test, build or CI log to the failures that explain it, grouped by cause with counts."
argument-hint: "<log file | - > [--budget 2000]"
---

# /cs-log-distill

Distill the log in `$ARGUMENTS` (a file path, or `-` with the log piped in):

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/log-distill/scripts/log_distill.py <log>
```

No log file yet? For a GitHub Actions run: `gh run view <run-id> --log-failed > ci.log`. For a local command: `<command> 2>&1 | tee run.log`.

## Report

Lead with the largest group: its cause, the project frame and the fix you propose. List the other groups in one line each. Exit 3 means the log has no failure markers: say so and show the tail it printed.
