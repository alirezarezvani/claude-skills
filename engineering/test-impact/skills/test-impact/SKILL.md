---
name: test-impact
description: "Use before running tests on a change, or when the full suite is too slow to run after every edit: picks the test files that can reach the changed code through imports (Python, JS/TS, Go), with the import chain for each and the command to run them. Says run-all when it can't be sure. test_impact.py, stdlib."
argument-hint: "[--base origin/main | --files a.py b.ts] [--root .] [--output json]"
license: MIT
metadata:
  version: 1.0.0
  build_pattern: "One deterministic stdlib script: static import graph (Python ast, JS/TS import/require/dynamic import/jest.mock with tsconfig paths, Go packages), reverse BFS from the changed files to test files, explicit run-all rules for config, lockfile, data and unparsable changes"
  distinct_from: "tdd-guide and qa skills (write tests); ci-cd-pipeline-builder (builds pipelines); playwright-pro (end-to-end browser tests)"
---

# Test Impact

> **Portability:** one stdlib Python script, read-only, no network. Python, JavaScript/TypeScript and Go projects.

An agent that runs the whole suite after every edit waits minutes for the
answer to a question that a handful of test files could answer in seconds.
`test_impact.py` reads the import graph, finds the test files that can reach
what changed, and prints why each one was chosen. When it cannot be sure it
says so and tells you to run everything: a missed test is worse than a slow run.

## Workflow

1. Select:
   ```bash
   python3 scripts/test_impact.py --base origin/main      # committed, uncommitted and untracked changes
   python3 scripts/test_impact.py --files src/pricing.py  # or name the files
   ```
2. Run the printed command. Exit 0 means a subset, 2 means run the full suite, 3 means no test can reach the change.
3. Iterate on the subset while you work.
4. Before you call the work done, run the full suite once, or let CI do it. The subset is the fast loop, not the merge gate.

## Worked example

```text
$ python3 scripts/test_impact.py --sample
test-impact: SUBSET - 3 of 5 test files can reach this change (40% skipped)
  tests/test_orders.py
      because app/pricing.py -> app/orders.py -> tests/test_orders.py
  tests/test_pricing.py
      because app/pricing.py -> tests/test_pricing.py
  web/src/cart.test.ts
      because web/src/money.ts -> web/src/cart.ts -> web/src/cart.test.ts
run:
  python -m pytest tests/test_orders.py tests/test_pricing.py
  npx jest web/src/cart.test.ts
A subset run is a fast first check, not the merge gate: CI still runs the full suite.
```

**Measured with mutation testing** (`references/test_selection_evidence.md`):
on a 12-module Python project with 11 test files, every module, function and
data-file mutation that the full suite caught (22 of 22) was caught by a test
inside the selection, while the selection averaged 22.5% of the test files.
The same run found a real bug in the selector (package `__init__.py` files were
not counted), which is fixed.

## When it says run-all (exit 2)

| Change | Why |
|---|---|
| Manifest or lockfile (`package.json`, `pyproject.toml`, `go.mod`, ...) | Dependencies can change anything |
| Runner or build config (`jest.config.*`, `conftest.py` at the root, `tsconfig.json`, `.github/workflows`) | Every test runs under it |
| A data file no source file mentions by name | Can't trace who reads it |
| A file that does not parse | Its imports are unknown |
| A language it does not read (Rust, Java, ...) | No graph |
| More than `--max-tests` (150) files, or over 60% of the tests | The subset would not save time |

Deleted files are matched by name mention. Docs-only changes select nothing (exit 3).

## What it reads

- **Python:** `import`, `from x import y` (including submodules and relative imports); every package `__init__.py` on the path; a `conftest.py` counts as imported by every test below it. Dynamic `importlib` calls are reported as a warning.
- **JS/TS:** `import`, `export ... from`, `require`, dynamic `import()`, `jest.mock`/`vi.mock`; relative paths with extension and `index` fallback, `.js` imports of `.ts` files, `tsconfig`/`jsconfig` `paths` aliases. Runner from `package.json`: vitest, jest or mocha.
- **Go:** the module path from `go.mod`; tests in the same package as the change.

## Limits

Static analysis cannot see dynamic dispatch, monkey-patching, reflection or
generated code (the TDAD study names the same blind spot). Tests that read
files at run time, call a server or use a fixture outside the import graph can
be missed. That is why step 4 exists.

## References

- `references/test_selection_evidence.md`: what Anthropic and the TDAD paper report, and this script's mutation test.
- `references/selection_rules.md`: every rule the selector applies, and how to check its choice on your repo.
