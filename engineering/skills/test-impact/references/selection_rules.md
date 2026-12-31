# Selection rules

## Contents

- [How a test is chosen](#how-a-test-is-chosen)
- [Run-all rules](#run-all-rules)
- [What counts as a test file](#what-counts-as-a-test-file)
- [Checking the choice on your repo](#checking-the-choice-on-your-repo)

## How a test is chosen

1. List the changed files: `--files`, or with `--base REF` the diff from the merge base to `HEAD` plus uncommitted and untracked files.
2. Parse every source file once and build the reverse import graph (who imports whom).
3. Walk backwards from each changed file. Every test file reached is selected, and the path that reached it is printed as the reason.
4. Group the selected tests by runner and print one command per runner.

Python: absolute and relative imports, `from pkg import submodule`, every
`__init__.py` on the package path, and `conftest.py` for every test below it.
JS/TS: `import`, `export ... from`, `require`, `import()`, `jest.mock` and
`vi.mock`; extensions and `index` files are tried in order; `.js` specifiers
also match `.ts` files; `tsconfig.json`/`jsconfig.json` `paths` aliases are
read (comments and trailing commas allowed). Go: tests in the changed file's
package, and packages that import it by module path.

## Run-all rules

The selector prefers a false alarm to a missed test. It exits 2 (RUN_ALL) when:

- a manifest or lockfile changed;
- a runner or build config changed, including a root `conftest.py`, `jest.config.*`, `vitest.config.*`, `tsconfig.json`, `Makefile`, `.env*` or a CI workflow;
- a data file changed and no source file names it;
- a changed or traversed file does not parse;
- the change is in a language it does not read;
- the selection is over `--max-tests` files, or over 60% of a suite larger than 5 files.

Docs and other non-code files are ignored; a change of only those exits 3.

## What counts as a test file

Python `test_*.py` and `*_test.py`, files under `tests/`; JS/TS
`*.test.*`, `*.spec.*` and files under `__tests__/`; Go `*_test.go`.

## Checking the choice on your repo

Do this once before you rely on it:

1. Pick a recent commit that broke a test. Run `test_impact.py --files <files it changed>` and check the broken test is in the list.
2. Break one function by hand, run the full suite, and check every failing test file is in the selection.
3. If something is missed, the reason is almost always a dynamic import, a fixture loaded by path or a test that reads a file. Add a plain import, or accept that this area needs the full suite.
