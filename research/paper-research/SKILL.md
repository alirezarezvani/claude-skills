---
name: "paper-research"
description: "Use when checking research idea novelty, running multi-source academic literature reviews across arXiv, OpenAlex, Crossref, OpenReview, and Europe PMC, exporting deduplicated BibTeX/RIS/PRISMA 2020 outputs, or mechanically verifying paper draft citations."
---

# Paper Research

## Overview

`paper-research` is an end-to-end, **zero-dependency Python 3.10+ standard-library** academic research workflow that keeps every search, matrix, bibliography, extracted full-text file, and novelty report inside a single topic-isolated folder (`paper-research/<topic-slug>/`) without cluttering the workspace root or requiring paid API keys.

- Upstream repository (MIT License): `https://github.com/justluan1/paper-research`
- Bundled stdlib scripts: [scripts/search_papers.py](scripts/search_papers.py) · [scripts/build_bib.py](scripts/build_bib.py)
- Detailed guides (load on demand):
  - See [references/paper_outline.md](references/paper_outline.md) for the novelty report template, 3-tier metric extraction rules, and academic drafting checklist.
  - See [references/reviewer_rubric.md](references/reviewer_rubric.md) when asked to review a draft, simulate Reviewer 2, or write a rebuttal.
  - See [references/benchmark_insights.md](references/benchmark_insights.md) for architectural rationale synthesized from 55+ open-source research tools.

## Proactive Triggers

Invoke this skill automatically when the user asks to:
1. Check whether a research idea is novel or identify concrete research gaps against real published papers.
2. Search and deduplicate academic literature across arXiv, OpenAlex, Crossref, OpenReview, or Europe PMC with backward/forward citation snowballing.
3. Build or maintain a clean, LaTeX-escaped `references.bib`, Zotero `papers.ris`, or PRISMA 2020 screening summary (`prisma_summary.md`).
4. Extract clean full-text Markdown from arXiv HTML5 papers without external PDF libraries and audit quantitative claims.
5. Verify that every `\cite{...}` or `[@key]` in a Markdown/LaTeX manuscript exists in `references.bib` and is not flagged `[RETRACTED]`.

## Core Workflow

### Phase 1 — Multi-Source Discovery & Snowballing

Decompose the research question into 2–4 concise English queries, choose a kebab-case `--topic <topic-slug>` to isolate outputs, and run `search_papers.py` (uses same-day caching in `.cache/` and prints 1 compact line/paper to stdout while storing full abstracts in JSON):

```bash
python3 scripts/search_papers.py \
  --query "<academic query>" \
  --source all \
  --limit 10 \
  --year-from 2021 \
  --min-citations 5 \
  --topic "<topic-slug>" \
  --fetch-fulltext \
  --out-dir paper-research

# Follow-up queries or OpenAlex backward + forward snowballing on the same topic
python3 scripts/search_papers.py \
  --snowball "<doi_or_openalex_id_or_arxiv_id>" \
  --limit 10 \
  --topic "<topic-slug>" \
  --fetch-fulltext \
  --append \
  --out-dir paper-research
```

Optional flags: `--source openreview`, `--source epmc` (or comma-separated with core sources), `--exclude-retracted`, `--fetch-pdf`, `--no-cache`, `--cache-ttl <days>`, `--clear-cache`, and `--doctor`.

### Phase 2 — Deduplication, Preprint Upgrade & Bibliography Build

Run `build_bib.py` to deduplicate by DOI/normalized title, automatically upgrade arXiv preprints to published versions when matched, attach real OpenAlex `2yr-IF / h-index` or CORE 2023 conference metrics, and generate `references.bib` plus the compact 8-column `literature_matrix.md`:

```bash
python3 scripts/build_bib.py \
  --out-dir paper-research \
  --topic "<topic-slug>" \
  --export-ris \
  --export-prisma \
  --lang auto
```

For deep surveys, inject structured analytical notes (`{cite_key: {method, limitations, relevance}}`) via `--notes-json`:

```bash
python3 scripts/build_bib.py \
  --out-dir paper-research \
  --topic "<topic-slug>" \
  --notes-json "paper-research/<topic-slug>/.cache/notes_batch.json" \
  --lang auto
```

Optional flags: `--style ieee|apa|acm`, `--check-links`, `--no-matrix`, `--export-matrix`, `--prune-bib <draft>`.

### Phase 3 — Quick Search vs. Novelty & Gap Report

- **Quick Search:** Stop after Phase 2 once `literature_matrix.md` and `references.bib` are updated. Reply cleanly with a 2–4 line summary, top 3–5 closest papers (each with 1 copy-ready IEEE citation built strictly from real metadata), and the saved folder path.
- **Novelty Check / Deep Survey:** Read [references/paper_outline.md](references/paper_outline.md), inspect extracted `fulltext/<cite_key>.md` for closest papers, and fill Sections 1–6 of `paper-research/<topic-slug>/novelty_report.md` in place using the 3-tier evidence rule (full-text metrics → explicit abstract testbeds/findings → `[NEEDS FULL-TEXT CHECK]` only when truly absent).

### Phase 4 — Evidence-Locked Drafting & Citation Verification

Only when explicitly requested to draft manuscript sections, write into `paper-research/<topic-slug>/drafts/<file>` and run the mechanical citation verifier until exit code `0` (blocks missing keys and `[RETRACTED]` papers with exit code `1`):

```bash
python3 scripts/build_bib.py \
  --out-dir paper-research \
  --topic "<topic-slug>" \
  --verify-draft "paper-research/<topic-slug>/drafts/<file>"
```

## Output Artifacts

All artifacts stay isolated inside `paper-research/<topic-slug>/`:
1. `literature_matrix.md` — Compact 8-column synthesis table with source scope (`full-text` / `pdf-ready` / `abstract-only`), real OpenAlex/CORE metrics, and synchronized reference lines.
2. `references.bib` — Deduplicated, idempotent, LaTeX-escaped BibTeX with `% [RETRACTED]` annotations persisted above retracted entries.
3. `novelty_report.md` — Single in-place novelty verdict, closest prior art table, landscape synthesis, and concrete research gaps.
4. `prisma_summary.md` — Optional PRISMA 2020 screening table and ASCII flow diagram generated from structured telemetry (`--export-prisma`).
5. `papers.ris` & `research_log.md` — Zotero/Mendeley RIS export (`--export-ris`) and reproducible timestamped query log.
6. `fulltext/`, `pdfs/`, `drafts/`, `.cache/` — Extracted arXiv HTML5 Markdown, downloaded Open Access PDFs, explicit manuscript drafts, and search/screening caches.

## Worked Example

**User request:** *"Check whether combining a lightweight citation graph with post-hoc RAG verification is novel; search papers since 2022 and provide IEEE citations."*

1. Run `search_papers.py --query "citation verification retrieval augmented generation" --source all --limit 10 --year-from 2022 --topic "rag-audit" --fetch-fulltext --out-dir paper-research`.
2. Run `build_bib.py --out-dir paper-research --topic "rag-audit" --style ieee --lang auto` to produce `paper-research/rag-audit/references.bib` and `paper-research/rag-audit/literature_matrix.md`.
3. Inspect `paper-research/rag-audit/fulltext/<cite_key>.md` for top closest matches, fill `paper-research/rag-audit/novelty_report.md`, and reply in chat with a 2–4 line summary, top 3–5 closest papers with copy-ready IEEE lines built strictly from real metadata, and the folder path.

## Diagnostics & Cache Controls

- Run `python3 scripts/search_papers.py --doctor` to check Python version, workspace write permissions, and live connectivity across all 5 free scholarly endpoints (arXiv, OpenAlex, Crossref, OpenReview, Europe PMC).
- Cached query results live under `paper-research/<topic-slug>/.cache/` (1-day default TTL via `--cache-ttl`); pass `--no-cache` to force fresh API calls or `--clear-cache` to clean known cache artifacts cleanly.
- Optional `PAPER_RESEARCH_EMAIL` environment variable adds a polite-pool `mailto:` contact header for Crossref and OpenAlex without requiring any paid API key.

## Anti-Patterns

- **Never fabricate bibliographic metadata:** Never invent titles, authors, venues, DOIs, volume/issue/page numbers, or journal quartiles. Omit missing fields in formatted references and output `None` for unverified rankings.
- **Never extrapolate numbers from `abstract-only` papers:** For paywalled/abstract-only entries, comment only on topic, scope, and high-level methodology — never invent benchmark metrics or ablation tables.
- **Never cite `[RETRACTED]` papers as supporting evidence:** Always check retraction warnings and run `--verify-draft` before finalizing any draft.
- **Never dump raw JSON or 50-row matrices into chat:** Keep chat responses concise and copy-ready while saving full structured outputs to `paper-research/<topic-slug>/`.
- **Never create stray files in the workspace root or mix unrelated topics:** Always pass `--topic <topic-slug>` so separate research threads stay isolated.

## Related Skills / Cross-References

- **`research/litreview`:** Use `research/litreview` when you need a `.docx` field-orientation guide with PICO/SPIDER planning and optional Consensus MCP. Use `paper-research` instead when you need a zero-dependency Python stdlib pipeline covering OpenReview/Crossref/Europe PMC, arXiv HTML5 full-text extraction, retraction detection, BibTeX/RIS/PRISMA 2020 exports, and mechanical `--verify-draft` auditing.
- **`research/deepread`:** Use `research/deepread` for intensive line-by-line reading of a single uploaded paper. Use `paper-research` when discovering, deduplicating, snowballing, and comparing a whole corpus of prior art.
- **`research/meta-research`:** Use `research/meta-research` for study-design and statistical meta-analysis planning. Use `paper-research` to perform the upstream multi-database search, PRISMA screening log, and verified reference management.
