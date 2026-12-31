# Stale instruction files: evidence and precision

## Contents

- [How often instruction files go stale](#how-often-instruction-files-go-stale)
- [How big they are](#how-big-they-are)
- [Claims to treat with care](#claims-to-treat-with-care)
- [This script on real repositories](#this-script-on-real-repositories)
- [Adversarial inputs tried](#adversarial-inputs-tried)
- [Sources](#sources)

## How often instruction files go stale

Treude and Baltes, "Context Rot" (arXiv 2606.09090), checked references in
agent instruction files against the repositories they describe:

| Measure | Value |
|---|---|
| Repositories with at least one stale reference | 23.0% of 356 (95% CI 18.8 to 27.2%) |
| Stale references among all checked | 230 of 18,048 (1.27%) |
| Hits confirmed genuine in a manual check of 50 | 64% |

The low per-reference rate is the point: a file is mostly right and wrong in a
few places, so nobody notices until an agent follows the wrong line. The 64%
manual precision is also a warning for any checker, this one included: read
each finding before acting.

## How big they are

The "Agent READMEs" study (arXiv 2511.12884) collected 2,303 context files.
Median sizes: CLAUDE.md 485 words, AGENTS.md 335.5, Copilot instructions 535.
Claude Code's docs advise under 200 lines per CLAUDE.md; Codex reads at most
32 KiB of AGENTS.md text by default (`project_doc_max_bytes`).

## Claims to treat with care

A figure that agents "follow a stale instruction file 90.1% of the time" is
quoted in blog posts, attributed to Xu and Wu (arXiv 2610.30571). We could only
reach it secondhand and have not verified it; it is not used in this skill.
Vendor blogs on the topic report no measurements of their own.

## This script on real repositories

Run 2026-12-31.

| Repository | Result | Read by hand |
|---|---|---|
| alirezarezvani/claude-skills (24 instruction files) | 14 errors, 47 warnings | 10 of the 14 errors are real: six scripts that no longer exist, a script under the wrong skill, a renamed folder, a removed folder, a `hooks.json` at the wrong path. The 4 false ones: an example path, an example `npm run migrate`, and two paths created at run time |
| openai/codex | Clean | |
| astral-sh/uv | Clean | |
| pydantic/pydantic-ai (26 files) | 0 errors, 33 warnings | Moved-path warnings (most point at the right new file), one `pip` in a uv repo, and size warnings; no false errors |

Precision rules that came from these runs: skip bare file names, git-ignored
paths, placeholders and example lines; resolve a path from the file's folder,
each parent and the root; call a path "moved" only when a unique file with the
same name sits under a matching parent folder; treat `>=22` as a minimum, not a
pin.

## Adversarial inputs tried

An empty repository and a repository with no instruction files exit 0 with a
message. A folder that is not a git repo still runs (A9 is skipped). A
`package.json` that does not parse is reported instead of silently passing. A
binary file named CLAUDE.md is reported as binary. A missing `--root` exits 1.

## Sources

1. Treude, C., Baltes, S. "Context Rot." arXiv:2606.09090, 2026. https://arxiv.org/abs/2606.09090
2. "Agent READMEs: An empirical study of context files for agentic coding." arXiv:2511.12884. https://arxiv.org/abs/2511.12884
3. Claude Code docs, memory and CLAUDE.md. https://code.claude.com/docs/en/memory
4. OpenAI Codex docs, AGENTS.md. https://developers.openai.com/codex/guides/agents-md
5. buildmvpfast blog (secondhand source of the 90.1% figure). https://www.buildmvpfast.com/blog/outdated-claude-md-agents-md-stale-instruction-files-2026
