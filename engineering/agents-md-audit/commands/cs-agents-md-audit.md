---
disable-model-invocation: true
description: "Check CLAUDE.md, AGENTS.md and other agent instruction files for paths, commands and versions that no longer match the repo."
argument-hint: "[--root .]"
---

# /cs-agents-md-audit

Audit the instruction files in the repository (`$ARGUMENTS` may give `--root <dir>`):

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/skills/agents-md-audit/scripts/agents_md_audit.py
```

## Report

The verdict line, then each ERROR with the line and the fix. Where a WARNING names the new location of a moved file, propose the edit. Offer to apply the fixes; do not edit the instruction files without a yes.
