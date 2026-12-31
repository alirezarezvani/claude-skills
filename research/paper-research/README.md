# Paper Research (`research/paper-research`)

End-to-end, **zero-dependency Python 3.10+ standard-library** academic research skill for novelty checking, multi-source literature discovery, citation snowballing, retracted-paper detection, PRISMA 2020 screening export, deduplicated BibTeX/RIS bibliography management, and mechanical draft citation auditing.

- **Upstream repository (MIT License):** https://github.com/justluan1/paper-research
- **Dependencies:** None (Python 3.10+ standard library only; zero paid API keys required).
- **Databases:** arXiv, OpenAlex, Crossref, plus optional OpenReview API v2 and Europe PMC.

## Quick Start

```bash
# 1. Search real papers and extract arXiv HTML5 full-text Markdown
python3 scripts/search_papers.py \
  --query "citation verification retrieval augmented generation" \
  --source all --limit 10 --year-from 2022 --topic "rag-audit" --fetch-fulltext

# 2. Deduplicate, upgrade preprints -> published, and build references.bib + literature_matrix.md
python3 scripts/build_bib.py --topic "rag-audit" --export-ris --export-prisma --style ieee

# 3. Mechanically verify every citation in a manuscript draft (blocks missing & [RETRACTED] keys)
python3 scripts/build_bib.py --topic "rag-audit" --verify-draft "paper-research/rag-audit/drafts/related_work.md"
```

## Directory Layout

- `SKILL.md` — Agent instructions, guardrails, and 4-phase workflow
- `scripts/search_papers.py` — Multi-source keyless search CLI, OpenAlex snowballing, arXiv HTML5 full-text extractor, caching, and `--doctor`
- `scripts/build_bib.py` — Deduplication, preprint→published upgrade, BibTeX/RIS/PRISMA 2020/matrix builder, `--check-links`, `--verify-draft`, and `--prune-bib`
- `scripts/_common.py`, `scripts/_venue_rank.py` — Shared stdlib utilities and verified OpenAlex/CORE venue metrics
- `references/` — On-demand `paper_outline.md`, `reviewer_rubric.md`, and `benchmark_insights.md`
- `evals/evals.json` — Verification scenarios
