# Which instruction file each harness loads

## Contents

- [Claude Code](#claude-code)
- [Codex](#codex)
- [Other harnesses](#other-harnesses)
- [Sharing one file across harnesses](#sharing-one-file-across-harnesses)

Checked against each vendor's docs on 2026-12-31. These change between
releases; check the linked page before relying on a detail.

## Claude Code

- Loads `~/.claude/CLAUDE.md`, then the project's `CLAUDE.md` or `.claude/CLAUDE.md`, `CLAUDE.local.md`, and `.claude/rules/*.md` (a rule with `paths` frontmatter loads only for matching files). Files in subfolders load when Claude reads files there.
- `@path` imports another file, up to 4 hops deep. Imports inside code spans and fenced blocks are not followed. A missing import is dropped without an error, which is why A3 is an error.
- Advises under 200 lines per CLAUDE.md. `/status` warns above 40,000 characters; files over 4 MiB are skipped.
- Reads `AGENTS.md` only when no CLAUDE.md exists, unless the setting asks for both. With a CLAUDE.md present, an AGENTS.md is ignored unless CLAUDE.md imports it (A7).

## Codex

- Reads `~/.codex/AGENTS.md` (or `$CODEX_HOME`), then walks from the repo root down to the working folder, taking one file per folder: `AGENTS.override.md`, else `AGENTS.md`, else a name from `project_doc_fallback_filenames`.
- Concatenates them root first. Stops at `project_doc_max_bytes`, 32 KiB by default, across the chain (A8).

## Other harnesses

| Harness | File |
|---|---|
| Gemini CLI | `GEMINI.md` (configurable to read `AGENTS.md`) |
| Cursor | `.cursor/rules/*.mdc`, `AGENTS.md` |
| GitHub Copilot | `.github/copilot-instructions.md`, `AGENTS.md` |
| opencode, Amp and others | `AGENTS.md` |

## Sharing one file across harnesses

Keep the content in `AGENTS.md` and make `CLAUDE.md` one line: `@AGENTS.md`,
plus anything Claude-specific. A symlink also works. The audit treats a
symlinked pair as one file and does not report A7 for it.
