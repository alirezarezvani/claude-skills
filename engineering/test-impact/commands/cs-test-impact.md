---
disable-model-invocation: true
description: "Pick the test files a change can break (Python, JS/TS, Go) and print the command to run them."
argument-hint: "[--base origin/main | --files a.py b.ts]"
---

# /cs-test-impact

Select the tests for the current change (`$ARGUMENTS` may give `--base <ref>` or `--files ...`; default `--base origin/main`, or `--base HEAD` if that ref does not exist):

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/test-impact/scripts/test_impact.py --base origin/main
```

Exit 0: run the printed commands. Exit 2 (RUN_ALL): run the full suite and say why. Exit 3: no test reaches the change.

## Report

The verdict line, the commands you ran and their result. Remind once that the full suite still runs before merge.
