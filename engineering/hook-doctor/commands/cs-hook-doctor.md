---
disable-model-invocation: true
description: "Find why a Claude Code hook does not fire: checks every settings file and plugin hooks.json, optionally runs each hook once."
argument-hint: "[--file path/hooks.json] [--probe]"
---

# /cs-hook-doctor

Check the hook configuration (`$ARGUMENTS` may name `--file <hooks.json>` or `--probe`):

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/hook-doctor/scripts/hook_doctor.py
```

`--probe` prints a test command per hook; it runs nothing. Run a probe only if the user agrees, since it executes their hook.

## Report

The verdict line, then each error with its file, JSON path and the exact fix. Fix file-level errors (H1, H4) first. Offer to apply the edits; do not change settings files without a yes.
