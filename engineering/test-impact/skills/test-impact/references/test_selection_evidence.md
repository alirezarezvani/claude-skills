# Test selection: evidence and this script's mutation test

## Contents

- [Why select tests at all](#why-select-tests-at-all)
- [The studies](#the-studies)
- [Mutation test of this script](#mutation-test-of-this-script)
- [Adversarial inputs tried](#adversarial-inputs-tried)
- [Sources](#sources)

## Why select tests at all

Agents edit, test, edit again. Each full-suite run is a wait the agent spends
idle and a cost the CI pays. Running the tests that can reach the change first
shortens the loop; the full suite still runs before merge.

## The studies

| Source | What it reports | Confidence |
|---|---|---|
| Anthropic, "Agentic coding is straining CI. Here's how we scaled test impact analysis at Anthropic" (Malhotra, 2026-09-14) | CI jobs grew about 25x in six months and tests about 10x as agentic coding spread. Anthropic selects tests from past test history and package relevance. It publishes no skip-rate or miss-rate numbers. "Many of my peers work at organizations where every test is still run on every change." | High on the problem; no numbers on the method |
| TDAD (Alonso, Yovine, Braberman, arXiv 2603.17973v2, 2026-03) | An AST graph of imports and calls given to an agent cut test-level regressions from 6.08% to 1.82% and pass-to-pass failures from 562 to 155 on their benchmark. It notes static analysis "cannot capture dynamic dispatch, monkey-patching, or runtime-generated code." | Medium: one benchmark |

This script uses the static-graph half of that picture. It does not use test
history, because a single repo checkout has none; that is the main thing a
CI-side system adds.

## Mutation test of this script

Run on 2026-12-31 on a 12-module Python fixture (an order, pricing, tax,
discount, inventory and API service with a `rates.json` data file) with 11
test files. For each mutant (a whole module broken, one function broken, or
the data file corrupted) the full pytest suite ran, then the selector ran on
the mutated file.

| Measure | Result |
|---|---|
| Mutants the full suite caught | 22 |
| Of those, caught by a test inside the selection | 22 (no miss) |
| Mean selection size | 22.5% of test files (77.5% skipped) |
| `util/dates.py` (imported by `conftest.py`) | RUN_ALL, as designed |

The first run missed mutants in `api/__init__.py`: the selector did not count
package `__init__` files as imported. That bug is fixed and the run above is
after the fix. A TypeScript fixture with a `@/lib` path alias, a barrel
`index.ts` and a dynamic `import()` found a second bug (a comment-stripping
regex that ate the whole `tsconfig.json`); fixed, it now selects the 2 tests
that reach the change and skips the other 2.

What this does not show: behaviour on a large real codebase with dynamic
imports, plugins or tests that read files at run time. Treat a subset as the
fast loop and keep the full run before merge.

## Adversarial inputs tried

A file with a syntax error on the path gives RUN_ALL. A deleted file is found
through files that name it. `--base` outside a git repo and a missing `--root`
exit 1. An unknown YAML file gives RUN_ALL. A Rust file gives RUN_ALL. The
whole of this repository (thousands of files) is scanned in 2.7 s.

## Sources

1. Malhotra, S. "Agentic coding is straining CI. Here's how we scaled test impact analysis at Anthropic." Claude blog, 2026-09-14. https://claude.com/resources/articles/agentic-coding-is-straining-ci-heres-how-we-scaled-test-impact-analysis-at-anthropic
2. Alonso, Yovine, Braberman. "TDAD." arXiv:2603.17973v2, 2026. https://arxiv.org/abs/2603.17973
3. pytest docs, conftest.py scoping. https://docs.pytest.org/en/stable/reference/fixtures.html
4. TypeScript handbook, `paths` module resolution. https://www.typescriptlang.org/tsconfig/#paths
