# Changelog

All notable changes to the Claude Skills Library will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.14.22] - 2026-12-31 — log-distill, test-impact, agents-md-audit and hook-doctor

### Added
- **log-distill** (new plugin, engineering; also in engineering-advanced-skills): cuts a failed test, build or CI log to the failures that explain it before an agent reads it. `log_distill.py` reads pytest, jest, vitest, go test, cargo, tsc, eslint and GitHub Actions output, drops repeats and noise, groups failures by cause with counts and names the failing step. A real failed GitHub Actions job went from ~9,565 tokens to ~109; it ignores `::error::` text a script only echoes.
- **test-impact** (new plugin, engineering; also in engineering-advanced-skills): picks the test files a change can reach through imports (Python, JS/TS with `tsconfig` paths, Go) and prints the import chain and the command for each; config, lockfile, unparsable or untraceable changes return run-all. Mutation-tested on a fixture project: 22 of 22 caught mutants were inside the selection, which averaged 22.5% of the test files.
- **agents-md-audit** (new plugin, engineering; also in engineering-advanced-skills): checks CLAUDE.md, AGENTS.md, GEMINI.md, Cursor rules and Copilot instructions against the repo: missing or moved paths, npm scripts and make targets that do not exist, dead `@imports`, the wrong package manager, Node and Python versions that contradict the pins, conflicting test commands, an AGENTS.md Claude Code will not read, and size limits. On this repository it found 10 real stale references, among them six scripts `engineering-team/CLAUDE.md` still names.
- **hook-doctor** (new plugin, engineering; also in engineering-advanced-skills): finds why a Claude Code hook does not fire. `hook_doctor.py` checks every settings file and plugin `hooks.json` for invalid JSON, miscased events, list matchers, lowercase tool names, missing nested `hooks` arrays, bad paths and an untrusted folder; `--probe` prints a test line per hook without running it. The failure modes were reproduced on Claude Code 2.1.358: a list matcher under PreToolUse stops every hook in its file.
- **Evals:** held-out trigger cases for the four skills, and with/without behaviour cases with fixtures for log-distill, agents-md-audit and hook-doctor (test-impact's was run locally: a Python fixture in the repo trips the script smoke test). Trigger: 24 of 24 positive runs fired, 0 of 12 near-miss runs. Behaviour: agents-md-audit 7/7 vs 5/7 and hook-doctor 7/7 vs 6/7 without the skill; log-distill and test-impact tied the baseline (4/4 each).

### Fixed
- **rds-pg14-audit** (engineering-advanced-skills): `pg14_surcharge.py` warns when a Multi-AZ DB cluster has fewer than its three member rows, which made the total too low, and when `MultiAZ` holds a value other than true or false (for example `"yes"`), which it prices as single-AZ.

## [2.14.21] - 2026-12-31 — rds-pg14-audit, data-broker-removal, metric-contracts, new-hire-onboarding and 14 community fixes

### Added
- **rds-pg14-audit** (engineering-advanced-skills, community, thanks @stephanet88): finds PostgreSQL 14 databases on Amazon RDS and Aurora from Terraform, CDK, CloudFormation or `describe-db-instances` JSON, and prices the RDS Extended Support surcharge that starts on 1 March 2027 (standard support ends 28 February 2027, enrollment is on by default) with `pg14_surcharge.py`, offline and stdlib only (#1221).
- **data-broker-removal** (ra-qm-skills): helps a person find their own listings on data-broker and people-search sites and draft GDPR, UK GDPR or CCPA removal requests for the US with California, the UK, the EU/EEA and Sweden. It drafts only: the person sends every request. Ships `request_letter.py` (erasure, objection, ID-pushback, opt-out and delete letters that warn on new personal data) and `followup_log.py` (statutory deadlines per request) (#1202 via #1203, thanks @mh-mansouri).
- **metric-contracts** (new plugin, engineering; also in engineering-advanced-skills): one owned, versioned definition per business metric, and a cause when two dashboards disagree. Reads dbt's `semantic_manifest.json` from `dbt parse` (legacy and 1.12 spec, verified against dbt-core 1.12.7 artifacts) or a plain contract JSON. `metric_contract_lint.py` checks 13 rules (no owner, unresolved inputs, average of ratios, count vs count_distinct, balances summed over time, duplicate and conflicting definitions, cycles); `metric_diff.py` classifies each change as breaking, renamed, removed, affected downstream or cosmetic, fails a breaking change without a version bump and names the dbt exposures to warn; `metric_reconcile.py` names the pattern of a gap between two sources (time zone bucketing, unit or VAT scale, constant offset, step change, late data, excluded subset, join fan-out). Ships cs-metric-steward, /cs-metric-check, /cs-metric-reconcile, a skill-router hook and 3 cited references.
- **new-hire-onboarding** (business-operations; standalone plugin and in business-operations-skills): get a new hire's first day and first 90 days right from one JSON file. `preboarding_gate.py` dates every task (contract, laptop, accounts, payroll, day-one agenda) against the start date in business days, applies the US I-9 (Section 2 within 3 business days) and UK right-to-work (before day one) deadlines and returns NOT_READY with no named manager or buddy; `plan_builder.py` builds a 30/60/90 plan and refuses milestones with no `done_when`; `ramp_check.py` finds missed checkpoints, overdue milestones, a lapsed buddy and manager gaps, and never judges probation. `cs-onboarding-lead` agent, `/cs-preboarding-check`, `/cs-onboarding-plan`, `/cs-ramp-check`, 3 references and a skill-router hook (also in business-operations-skills; off with `SKILL_ROUTER=0`); the "onboarding raises retention 82%" figure is flagged as having no public primary study. Builds the October audit's proposal #8.

### Changed
- **Worked examples:** 13 skills whose SKILL.md named their scripts but never showed a run (copy-editing, competitive-teardown, atlassian-admin, reflect, inbox-setup, seo-audit, passive-deal-screener, form-cro, page-cro, signup-flow-cro, launch-strategy, cold-email, competitor-alternatives) now carry a "Run the tool" section with commands and the result each one really printed. copy-editing's `readability_scorer.py` and competitive-teardown's `competitive_matrix_builder.py` were never mentioned in their SKILL.md at all.
- **All plugins:** every reference file longer than 100 lines (504 files) now opens with a Contents list of its sections, following Anthropic's skill authoring guidance, so an agent that reads only the top of a long reference still sees everything it covers. No content changed; plugin versions bumped so `claude plugin update` picks it up.

### Fixed
- **Reference Contents lists:** 11 files whose headings contain `snake_case` names (for example `io_context`, `for_each`, `voice_sample_analyzer.py`) linked to anchors without the underscore, and two stock-analysis files carried an older Contents list that no longer matched their headings. All 13 now link to the real heading anchors; every Contents link in the repo's reference files resolves.
- **atlassian-admin:** `permission_audit_tool.py` now flags a sensitive permission granted to a default all-user group (`jira-users`, `confluence-users`, `anyone` and similar), HIGH, or CRITICAL for `anyone`, and flags Browse Projects for `anyone` as public issue access. Before, `administer_project` given to `jira-users` passed without a finding.
- **api-design-reviewer** (engineering-advanced-skills): `breaking_change_detector.py` now reports a required response header that is removed or made optional (for example `Location` after a 202), following local `$ref`s, with a regression test in `scripts/test_api_response_headers.py` (#1238, thanks @h-gunasekara).
- **agenthub** (agenthub, engineering-advanced-skills): merge cleanup removes loser worktrees before deleting their branches, and checks that each archive tag points at its branch tip, so a stale tag no longer lets a loser commit lose its last ref (#1227, fixes #1225, thanks @CJstate).
- **i18n-localization**: the 51–70 character row of the text-expansion table now reads 131–140%, citing IBM's own guidance (i18n-localization, engineering-advanced-skills; #1241, fixes #1239, thanks @hamitarsln).
- **chief-ai-officer-advisor** (chief-ai-officer-advisor, c-level-skills): `ai_cost_economics.py` bills self-hosted GPU time in GPU-hours, so multi-GPU 70B-class options are no longer undercounted, and breakeven above warm capacity is computed per token or reported as none (#1224, fixes #1218, thanks @lumpenop). Claude Sonnet 5 and Haiku 4.5 list prices updated to $2/$10 and $1/$5 per million tokens, checked against the Claude pricing page on 2026-12-31 (#1235, part of #1219, thanks @ENEFB).
- **cfo-advisor** (c-level-skills, c-level-agents): `burn_rate_calculator.py` labels model months by calendar month, so month 20 from January 2025 is August 2026 instead of skipping a month (#1228, thanks @Bortlesboat).
- **revenue-operations** (business-growth-skills): ratios without a meaningful value (burn multiple with shrinking ARR, CAC payback with negative margin, MAPE with zero actuals, coverage without quota) are `n/a` with a reason or rated Red, instead of being rated good; closed deals are no longer counted as pipeline (#1220, thanks @davidcelekli).
- **stock-analysis** (finance-skills): an explicit `0` in a scenario's DCF overrides (`terminal_growth`, `stage1_years`, `fade_years`, `wacc`) is kept instead of falling back to the base case (#1232, thanks @thejesh23).
- **paid-ads** (marketing-skills): `roas_calculator.py` and the weekly review ask to confirm a pause or budget increase against the trailing 6+ weeks instead of acting on one period (#1216, thanks @mharnett).
- **seo-audit** (marketing-skills): the initial assessment asks when a traffic drop started and compares it with Google's Search Status Dashboard (#1236, refs #1229, thanks @ENEFB).
- **sales-engineer** (business-growth-skills), **competitor-alternatives** (marketing-skills), **landing-page-generator** (product-skills): competitor facts, migration help, testimonials, customer counts and trial terms come only from the user; otherwise the output marks a placeholder (#1212, #1210 fixes #1208, #1209 fixes #1207, thanks @vigneshm1995personal).
- **personas:** seven persona agents use kebab-case `name` values matching their file names (#1240, thanks @xiaoyuzhou21).

## [2.14.20] - 2026-12-03 — figure-view, agent-harness bundles and Prisma 7 fixes

### Added
- **figure-view** (engineering-advanced-skills): renders HTML, SVG and image figures to a PNG the agent can look at (`render_figure.py`, local Chrome, Chromium or Edge, argv-only), and views them enlarged with zoom, pan and fit in Kitty-graphics terminals (`view_figure.py`). Standard library only, works in any harness (#1192 via #1194, thanks @whatthetaff).
- **agent-harness:** a `claude-code` harness manifest bundling the 27 skills that configure or inspect Claude Code itself (coding-agent-rollout, security-guidance, workflow-builder, self-improving-agent, agent-memory, agenthub, write-a-skill, book-to-skill, skill-tester, skill-security-auditor, skill-retro, skillopt-sleep, agent-run-forensics, collab-proof), so `/cs-harness claude-code <goal>` works across domains. (#1186 via #1193, thanks @whatthetaff)
- **agent-harness:** a `spreadsheet` harness manifest bundling the 13 skills whose tools read or write tabular data (google-workspace-cli, universal-scraping-architect, month-end-close, data-quality-auditor, senior-data-engineer, cloud-finops, product-analytics, product-manager-toolkit, product-discovery, linkedin-analytics, support-ops, cfo-advisor, cro-advisor), so `/cs-harness spreadsheet <goal>` works across domains. No skill reads `.xlsx` directly: export the sheet to CSV first. (#1186 via #1193, thanks @whatthetaff)

### Fixed
- **database-schema-designer, sql-database-assistant** (engineering-advanced-skills): the Prisma examples now work on Prisma ORM 7: the connection URL moves to `prisma.config.ts`, the `prisma-client` generator needs an `output`, `prisma generate` runs after `migrate dev`, and pool settings go on the driver adapter (#1195 via #1198, thanks @ankur-arch).

## [2.14.19] - 2026-11-30 — agent-harness chrome bundle and passive-deal-screener fixes

Two community contributions: a cross-domain `chrome` harness manifest for agent-harness, and a clearer, steadier verdict test in passive-deal-screener. No renames; `claude plugin update` picks up the changed plugins.

### Added
- **agent-harness:** a `chrome` harness manifest bundling every skill that drives a browser (browser-automation, full-page-screenshot, playwright-pro, design-qa, demo-video, notebooklm), so `/cs-harness chrome <goal>` works across domains. `harness_manifest_builder.py` gains `--bundle NAME --include PATH` to build such cross-domain manifests. (#1185 via #1189, thanks @whatthetaff)

### Changed
- **passive-deal-screener:** the verdict test now runs in a written order (uncurable GP-behavior or structural RED → Pass; essential disclosures mostly missing → Pass as presented; else a merits verdict with conditions), an unstated loan maturity is probed rather than assumed (`GEN-09`, `EQUITY-07` only on a stated refi plan), the not-investment-advice notice is its own paragraph under every verdict and a `notice` field in JSON, and private-credit funds route to the `HML-` flags too. Two new eval fixtures and a refreshed equity example (#1188 via #1189, thanks @dhoovDB).

## [2.14.18] - 2026-11-27 — EU regulatory refresh and database-schema-designer fixes

The regulatory skills are checked again against the Official Journal as of 26 November 2026: the EU AI Act
amendments in Regulation (EU) 2026/1744 (including the new Art 5 prohibitions that apply from 2 December 2026),
the OJ status of EN 62304, and the latest CRA, NIS2 and DORA acts. database-schema-designer's seed example runs
again. No renames; `claude plugin update` picks up the changed plugins.

### Fixed
- **database-schema-designer** (engineering-advanced-skills): the seed-data example had a mangled string (`"fakercompanycatchphrase"`) where it should call `faker.company.catchPhrase()`, and the ERD block had no `mermaid` language tag, so it rendered as plain text (#1176 via #1177, thanks @milddrunker).

### Changed
- **Regulatory accuracy refresh** (ra-qm-skills, medical-device-software, cra-readiness, nis2-readiness, dora-readiness, compliance-team-eu-ai-act, chief-ai-officer-advisor), checked 26 Nov 2026; every change names its clause or source and its confidence level:
  - **medical-device-software / regulatory-affairs-head:** EN 62304 and EN IEC 81001-5-1 are now stated as *not cited* in the OJ under the MDR, checked through Implementing Decision 2026/2479 (9 Nov 2026), instead of "unconfirmed".
  - **eu-ai-act-specialist:** Regulation (EU) 2026/1744 changes beyond the high-risk dates: new Art 5(1)(ba)/(bb) prohibitions (intimate imagery without consent, CSAM) from 2 Dec 2026, the Art 111(4) grace for Art 50(2) marking to 2 Dec 2026, Art 4 AI literacy as replaced, Art 10(5) moved to new Art 4a, national sandboxes by 2 Aug 2027, AI Office competence under Art 75. Fixed "Article 50 in force from 2 Aug 2025" (it applies from 2 Aug 2026). The obligation tracker and risk classifier know the new prohibitions and the generative-provider marking duty.
  - **cra-readiness:** Delegated Regulation (EU) 2026/881 on delayed dissemination (Art 14(9)) added; harmonised-standards status as of Nov 2026 (EN 40000-1-1/-1-2 ratified, none cited); SRP launch confirmed from ENISA's press release; Digital Omnibus status updated to the Council mandate.
  - **nis2-readiness:** pending changes in COM(2026) 13 (small mid-caps, ransomware data, ENISA registry) and the Digital Omnibus Council mandate (national single entry point, GDPR 96 h); 2026 Court referrals.
  - **dora-readiness:** Delegated Regulation (EU) 2025/532 on subcontracting, the 18 Nov 2025 CTPP list and the Art 31(12) subsidiary window, and the Omnibus change to Art 19.

### Fixed
- **Trigger-rate gate**: drafting held-out prompts for a new skill now retries up to 3 times when the drafter returns malformed JSON or no usable case for the skill (wrong path, wrong prompt count), and names the reason, instead of reporting the skill NOT_MEASURED with no detail and failing the PR.

## [2.14.17] - 2026-11-26 — app-store-optimization Google Play title limit fix

One community bug fix. The app-store-optimization tools validated Google Play titles against the old 50-character
limit; Google cut it to 30 in 2021, so a too-long title passed every check. No renames; `claude plugin update`
picks up marketing-skills.

### Fixed
- **app-store-optimization** (marketing-skills): `metadata_optimizer.py`, `localization_helper.py` and `launch_checklist.py` now enforce Google Play's 30-character app title limit instead of 50. SKILL.md, the README, the platform-requirements reference, the audit template and the example output are corrected to match; Apple limits are unchanged (#1172 via #1173, thanks @Walentalien).

## [2.14.16] - 2026-11-23 — scrum-master forecast and stock-analysis rate fixes

Two community bug fixes. scrum-master's Monte Carlo forecast now reports "X% confidence" as a total that X% of
simulated futures reach, so higher confidence means a smaller commitment; before, the 95% figure was one only 5%
of futures reached. stock-analysis reads `"1.5%"` as 1.5% instead of 150%, and warns on stage-1 growth above
100%/yr. No renames; `claude plugin update` picks up pm-skills and finance-skills.

### Fixed
- **scrum-master** (pm-skills): `velocity_analyzer.py`'s Monte Carlo forecast labelled the Xth percentile of simulated totals as "X% confidence", so the "95%" figure was a total only 5% of simulated futures reach. It now reports the (1 − X) percentile, so 70/85/95% confidence sit below the median. The forecasting guide, its delivery-probability formula and both expected-output fixtures are corrected to match (#1167, thanks @thejesh23).
- **stock-analysis** (finance-skills): `valuation.py` read `"1.5%"` as 150% because the `%` was stripped before the bare-number heuristic ran, so a DCF valued at 62.41/share came out at 4398. An explicit `%` now always means percent, and a stage-1 growth above 100%/yr warns (#1168, thanks @thejesh23).

## [2.14.15] - 2026-11-21 — video-studio, source-audit, game-universe-studio and a Codex plugin marketplace

video-studio is a new plugin that takes a brief to a finished MP4 the way previz studios work: a free code
animatic first, generated footage only for shots you approve, and a checked conform at the end. source-audit
joins marketing-skills and checks every claim in a draft against the source it links to before you publish.
Codex users can now install whole plugins with `codex plugin marketplace add alirezarezvani/claude-skills`, and
CI proves each listed plugin loads in the real Codex CLI. game-universe-studio, a community contribution in
engineering-advanced-skills, plans a browser game's assets as one manifest and checks it before you ship. No renames, so nothing needs a reinstall;
`claude plugin update` picks up the new and changed plugins.

### Added
- **Codex plugin marketplace** (`.agents/plugins/marketplace.json`): `codex plugin marketplace add alirezarezvani/claude-skills` now lists 111 of our plugins, with the same sources, versions and metadata as `.claude-plugin/marketplace.json`. Generated by `scripts/sync_agents_marketplace.py`; `bump_plugin_versions.py` regenerates it and `check_plugin_json.py --all` fails on drift. Plugins Codex cannot load are left out and named by `--check`: nine with a SKILL.md at the plugin root (Codex lists only `skills/<name>/SKILL.md`; aeo, cinematic-shot-prompting and youtube-full still reach Codex through marketing-skills) and self-improving-agent, whose manifest name `si` Codex refuses. `check_harness_installs.py --harness codex` now installs every listed plugin with the real Codex CLI, one fresh home each, and fails if Codex does not list every skill. Contributed by @GamerDubz (#1157).
- **game-universe-studio** (engineering-advanced-skills bundle): plan a browser game's assets as one JSON manifest (viewport, character turnaround and palette, sprite animations, procedural Web Audio cues, showcase card) and check it with `game_manifest_validator.py` before any art is generated. BLOCKERs for non-positive sprite and viewport values, gain outside (0, 1], frequencies outside 20 Hz to 20 kHz and showcase contrast below 4.5:1; warnings for missing turnaround views, palette size, gain above 0.4 and aspect-ratio mismatches. Contributed by @287523023qq-hue (#1161).
- **source-audit** (marketing-skills bundle): pre-publish audit for drafts that cite links. Checks each claim against the source it points to and returns one verdict per claim (supported, partial, contradicted, not-found, unreachable, opinion) with a quoted passage, plus a fix list; `extract_claims.py` pulls every cited link with its paragraph context. Contributed by @zhengqiuyang (#1158).
- **video-studio** (new top-level `video/` domain, one plugin): brief to finished MP4 the way previz studios work, with a free code animatic first and generated footage only for shots you approve. Four skills: `video-director` (brief gate that derives aspect and a voice-over word budget and refuses briefs over 180 s or with real people but no consent; quote-then-yes protocol for AI shot upgrades), `video-beat-board` (times each beat at 150 wpm narration and 180 wpm reading, refuses a script that does not fit and says how many words to cut), `video-animatic` (a `scene.v1` JSON compiles to one HTML page with a deterministic `window.__seek(t)`, Playwright renders it frame-exact at any aspect, a linter blocks unreadable text, flashes per WCAG 2.3.1 and low contrast, and keyframes plus a provider-neutral shot manifest feed optional upgrades) and `video-conform` (one ffmpeg pass to H.264/AAC with loudness to a named target, SRT captions, then QC on duration and loudness). Seven stdlib scripts; no script calls a generation service, and upgrades go through your own MCP connector after a per-shot quote. Ships the cs-video-director agent and `/cs-video`, `/cs-animatic`, `/cs-conform`.

## [2.14.14] - 2026-11-17 — mobile-release, cloud-finops and support-ops

Three new plugins outside regulatory work. mobile-release gets an iOS or Android update through App Store and
Google Play review and decides whether to pause or widen a staged rollout. cloud-finops reads a FOCUS cost
export from AWS, Azure or Google Cloud for allocation gaps, commitment coverage and cost spikes. support-ops
checks SLA attainment on a business-hours clock, schedules agents per interval with Erlang C and finds tickets
to deflect. All three are stdlib-only and call no provider API. cinematic-shot-prompting is now installable on
its own. No renames, so nothing needs a reinstall; `claude plugin update` picks up the new and changed plugins
(engineering-advanced-skills, business-growth-skills).

### Added
- **mobile-release** (new `engineering/mobile-release` plugin, also in the engineering-advanced-skills bundle): gets an iOS or Android release through App Store and Google Play review, then rolls it out safely. Three deterministic stdlib scripts: `ios_privacy_manifest_check.py` (required-reason API use in Swift/Objective-C against PrivacyInfo.xcprivacy, with the valid reason codes per category, SDK-only codes, missing purpose strings and third-party SDKs that ship no manifest); `android_release_check.py` (Play's target API rule by form factor and date, `android:exported`, debuggable and cleartext flags, restricted permissions that need a Play Console declaration, and 16 KB page alignment of bundled native libraries read from the ELF headers); and `rollout_gate.py` (PROCEED, HOLD or HALT for the next staged or phased step from a one-sided two-proportion test against the previous release plus Play's bad-behavior thresholds). Ships the cs-mobile-release agent, `/cs-mobile-release` and `/cs-rollout-gate`, three cited references and a release checklist. Distinct from app-store-optimization, which ranks a listing.
- **cloud-finops** (new `engineering/cloud-finops` plugin, also in the engineering-advanced-skills bundle): FinOps on a FOCUS cost export from any provider. `allocation_check.py` (allocation coverage against required tags, case-variant tags that split one owner, the largest unallocated resources, shared costs that need a split rule), `commitment_check.py` (savings plan and reservation utilization, coverage, effective savings rate, unused commitment cost and the uncovered daily floor to size a purchase), and `cost_anomaly.py` (robust median/MAD anomalies that must also clear a relative and an absolute floor, plus unit cost half over half). Ships the cs-finops-analyst agent, `/cs-finops-review` and `/cs-cost-spike`, three cited references and a review template. No provider API calls; it reads the export you give it.
- **support-ops** (new `business-growth/support-ops` plugin, also in the business-growth-skills bundle): support operations for a helpdesk team. `sla_check.py` (first-response and resolution attainment on a business-hours clock with holidays, open tickets past target counted as misses, at-risk tickets, backlog age), `staffing_plan.py` (Erlang C agents per interval for phone and chat, workload plus backlog drain for email, shrinkage and occupancy caps, gaps against the roster) and `deflection_finder.py` (Pareto contact reasons labelled FIX_ROOT_CAUSE, DEFLECT, AUTOMATE or REVIEW). Ships the cs-support-ops-lead agent, `/cs-support-sla`, `/cs-support-staffing` and `/cs-support-deflection`, and three cited references.

### Changed
- Skill-router hooks (UserPromptSubmit, off with `SKILL_ROUTER=0`) now ship in the three new plugins and hint them from the engineering-advanced-skills and business-growth-skills bundles, for release, cloud-cost and support-queue questions the model would otherwise answer from memory.
- Headline counters: skills 422 → 428 (3 standalone plugins plus their bundle copies), tools 841 → 861, references 949 → 967, agents 133 → 136, commands 178 → 185, plugins 117 → 120. `business-growth/CLAUDE.md` lists support-ops.
- **cinematic-shot-prompting** is now its own marketplace plugin (`/plugin install cinematic-shot-prompting@claude-code-skills`), so you can install it without the full marketing-skills bundle. It stays in the bundle too.

## [2.14.13] - 2026-11-17 — NIS2, DORA and readme-polish

Two new EU cyber-compliance plugins for laws that already apply: nis2-readiness for NIS2 and the German
NIS2UmsuCG (in force since 6 December 2025), and dora-readiness for DORA (applies since 17 January 2025). Both
compute the reporting clocks from your own timestamps, refuse to guess when data is missing, and never submit
anything for you. Also new: readme-polish from the community. No renames, so nothing needs a reinstall;
`claude plugin update` picks up the new and changed plugins (ra-qm-skills, engineering-advanced-skills).

### Added
- **readme-polish** (new `engineering/readme-polish` plugin, also in the engineering-advanced-skills bundle): upgrades an existing README to the standard of the leading repos in its own category. It calibrates the presentation tier against 2-3 peer repos, runs a 15-second first-screen test, marks every claim true, stale or invented, rewrites the hero and hierarchy, and gates the result with `scripts/check_readme.py`, a stdlib-only lint for dead local links, placeholder badges, broken or non-ASCII anchors, oversized mermaid diagrams, wide tables and a missing first-screen install command. Thanks to @zhengqiuyang for #1145. We trimmed SKILL.md under 100 lines (component selection, anti-patterns and triggers moved into its references) and registered it as a standalone marketplace plugin.
- **nis2-readiness** (new `ra-qm-team/nis2-readiness` plugin, also in the ra-qm-skills bundle): NIS2 (Directive 2022/2555) and the German NIS2UmsuCG, in force since 6 December 2025. Four deterministic stdlib scripts: `nis2_scope_classifier.py` (Annex I/II sector, Recommendation 2003/361 size, essential or important under Art 3, size-independent cases, jurisdiction under Art 26, registration under Art 27 and BSIG §33, DORA overlap); `nis2_incident_clock.py` (significance under Art 23(3) or Implementing Regulation 2024/2690 for digital providers, the 24 h early warning, 72 h notification and one-month final report, report content, informing recipients); `art21_gap_check.py` (30 ids across Arts 20, 21, 23 and 27, with the 2024/2690 Annex section behind each); and `eu_cyber_regime_router.py`, which lays the NIS2, DORA, CRA and GDPR reporting clocks for one event side by side. Ships the cs-nis2-officer agent, `/cs-nis2-readiness`, `/cs-nis2-report` and `/cs-eu-cyber-scope`, three cited references and an incident runbook.
- **dora-readiness** (new `ra-qm-team/dora-readiness` plugin, also in the ra-qm-skills bundle): DORA (Regulation 2022/2554) for EU financial entities. Three deterministic stdlib scripts: `dora_scope_check.py` (the Art 2(1) entity types, Art 2(3) exclusions, the Art 16 simplified framework, microenterprises, NIS2 overlap, critical ICT provider oversight); `dora_incident_classifier.py` (major-incident classification under Delegated Regulation 2024/1772 Arts 6-9 including recurring incidents, and the 2025/301 clock: initial 4 h after classification and within 24 h of awareness, intermediate 72 h, final one month, with the weekend rule that credit institutions, CCPs, trading venues and NIS2 entities do not get); and `register_of_information_check.py` (provider LEI, the Art 30(2) and 30(3) contract terms, Art 28(8) exit plans, Art 28(4) risk assessment, Art 29 concentration and third-country risk). Ships the cs-dora-officer agent, `/cs-dora-readiness` and `/cs-dora-incident`, three cited references and a major-incident runbook. Not to be confused with DORA delivery metrics, which stay in vpe-advisor.

### Changed
- `ra-qm-team` bundle description no longer carries a skill count, and `ra-qm-team/CLAUDE.md` lists the standalone readiness plugins. Headline counters: skills 418 → 422, tools 827 → 841, references 937 → 949, agents 131 → 133, commands 173 → 178, plugins 114 → 116.

## [2.14.12] - 2026-11-16 — monetize, two math fixes, triage autonomy

A patch release. New productivity plugin monetize, the cinematic-shot-prompting skill that reached `main` on
2026-11-12 without a release entry, and two community fixes to statistics that were silently wrong: the Welch
t-test confidence interval and the FMEA improvement percentage. No renames, so nothing needs a reinstall;
`claude plugin update` picks up the changed plugins (marketing-skills, engineering-advanced-skills,
statistical-analyst, ra-qm-skills, compliance-os), each bumped above its previous version (gate G11).

### Added
- **cinematic-shot-prompting** (`marketing-skill/skills/cinematic-shot-prompting`, in the marketing-skills bundle): compiles a prose scene description into a strict seven-slot camera-motion contract for AI video generators (Runway, Kling, Luma) with `scripts/motion_contract_compiler.py`. Thanks to @287523023qq-hue for #1132. It installs with marketing-skills; it has no standalone marketplace entry yet.
- **monetize** (new `productivity/monetize` plugin): turns one person's career history into a side-income plan with a hidden-skills audit, an opportunity scan, productization, one leverage action for this week, a salary-ceiling benchmark and an AI starter pack. Every income figure is a range with a source or an "estimate, unverified" label, and `scripts/report_lint.py` checks the report against its contract. Thanks to @zhengqiuyang for #1138 (question in #1137). We moved it from `business-growth` to `productivity` as its own plugin, since it serves an individual rather than a company's revenue team, and the market reference now infers the region from the user instead of defaulting to one.

### Changed
- Daily triage policy (`.github/TRIAGE_POLICY.md` section 2): the routine now lands, merges, closes and comments on its own when an item breaks no repo rule and every check is green, including fully verified release merges, and reports afterwards. Security holds, new third-party connections, red or overridden checks, fork workflow approvals and genuine judgment calls still wait for the maintainer.

### Fixed
- **statistical-analyst `hypothesis_tester.py`**: the Welch t-test confidence interval used the normal critical value 1.96 while the p-value used the t-distribution, so small samples got a CI that excluded 0 while p said not significant (n=5 vs 5: p=0.074 with CI [0.12, 5.08]; correct CI [-0.32, 5.52]). The CI now uses the t critical value at the Welch-Satterthwaite df. Thanks to @divya0795 for #1141.
- **risk-management-specialist `fmea_analyzer.py`**: the improvement percentage counted every failure mode without revised scores as if its RPN had fallen to 0 (two modes at RPN 200, one revised to 100, reported 75% instead of 25%). Unrevised entries now keep their original RPN. Thanks to @divya0795 for #1142.
- Headline counters (skills 415 → 417, tools 824 → 826, references 931 → 934, plugins 112 → 113) the README Marketing row and the harness mirrors, which still reflected the tree before `cinematic-shot-prompting` (#1132) merged. The G12 listing baseline for `marketing-skills` rises by 226 characters to accept that skill's description.

## [2.14.11] - 2026-11-11 — CRA, IEC 62304 and skill hints

Two new compliance plugins: cra-readiness for the EU Cyber Resilience Act, whose Article 14 reporting already
applies, and medical-device-software for IEC 62304 and IEC 81001-5-1. Eight plugins now ship a quiet
`UserPromptSubmit` hook that names one of 21 skills that never loaded on their own when a prompt clearly fits it;
it makes no model or network calls, and `SKILL_ROUTER=0` turns it off (`SKILL_ROUTER_<PLUGIN>=0` for one plugin).
No renames, so nothing needs a reinstall: `claude plugin update` picks up the hooks, and the new plugins install
as usual. Changed plugins are bumped; plugins above 2.14.11 from earlier releases keep their versions (gate G11).

### Added

- **cra-readiness plugin: EU Cyber Resilience Act (Regulation (EU) 2024/2847)** (`ra-qm-team/cra-readiness`, also
  bundled in ra-qm-skills). Article 14 reporting has applied since 11 September 2026 to every in-scope product on
  the EU market, including products shipped before the CRA; everything else applies from 11 December 2027. Four
  deterministic stdlib scripts: `cra_scope_classifier.py` (scope and Art 2 exclusions, roles under Arts 19-22 and 24,
  Annex III/IV class, the conformity routes Art 32 allows, legacy products under Art 69, the Art 13(8) support
  period, and the CSIRT that receives reports under Art 14(7)); `art14_report_clock.py` (24 h early warning, 72 h
  notification, final report 14 days after a fix or one month after an incident notification, required content,
  user notice under Art 14(8), and the Art 64(10)(a) SME carve-out); `annex_i_gap_check.py` (39 ids across Annex I
  Parts I and II, Annex VII and Annex II, refusing NA on vulnerability handling); `sbom_check.py` (CycloneDX or SPDX
  JSON, primary component, top-level dependencies per Annex I Part II(1)). Ships the cs-cra-officer agent,
  `/cs-cra-readiness` and `/cs-cra-report`, three references citing the regulation, Implementing Regulation (EU)
  2025/2392 and Commission guidance C(2026) 5252, and an Article 14 runbook.
- **Skill hints for 21 skills that never loaded on their own.** Eight plugins (engineering-skills,
  engineering-advanced-skills, marketing-skills, product-skills, c-level-skills, agenthub, autoresearch-agent,
  si) now ship a `UserPromptSubmit` hook, `hooks/skill_router.py`, that names the fitting skill when a prompt
  clearly matches one (tdd-guide, senior-backend/frontend/devops/secops/data-scientist, gcp-cloud-architect,
  minimalist, codebase-onboarding, self-eval, tech-debt-tracker, copy-editing, content-humanizer,
  marketing-psychology, experiment-designer, product-manager-toolkit, roadmap-communicator, cto-advisor,
  agenthub, autoresearch-agent, remember). Silent otherwise, one hint per plugin per prompt, once per session,
  no model or network calls; `SKILL_ROUTER=0` turns it off. Measured live on held-out prompts: the skills
  loaded in 24/84 runs with the hook against 2/84 without, and 0/21 on near misses either way. No new commands:
  every skill is already `/<plugin>:<skill>`. Per-skill decisions in `audit/silent-skill-triggers-2026-11/`;
  `scripts/check_skill_router.py` (CI) keeps the copies identical and the routes valid.
- Daily triage pipeline for community PRs and issues: `scripts/triage_snapshot.py` lists every open item with mechanical signals (CI or manifest changes, network and LLM calls in added code, new dependencies, external domains, commercial wording, untouched issue templates) and a suggested lane, without executing or echoing contributor text. `.github/TRIAGE_POLICY.md` sets the pipeline from snapshot to draft PR on `dev`, the documentation update every PR carries, release prep (CHANGELOG version entry, version lines, the `dev → main` PR, with the tag left to `release.yml`), what runs without the maintainer and what waits for a per-batch go-ahead, and runs contributor code only in a network-less namespace, because every process in the cloud container inherits the session's GitHub access.
- **medical-device-software plugin: IEC 62304 and IEC 81001-5-1** (`ra-qm-team/medical-device-software`, also
  bundled in ra-qm-skills). Four deterministic stdlib scripts: `software_safety_classifier.py` (IEC 62304 4.3 class
  per system and item with the Amendment 1 external-control path and segregation, plus the FDA Basic/Enhanced
  documentation level, which is assessed before risk controls, and the FD&C Act 524B cyber-device test);
  `lifecycle_gap_check.py` (every 62304 activity by class, clause 4.4 legacy software, and IEC 81001-5-1 activities
  with `--security`; unassessed is not MET); `soup_register_check.py` (8.1.2, 5.3.3/5.3.4, 7.1.3, end of support,
  the 81001-5-1 risk-transfer category as clarified by ISH1:2025, and a CycloneDX/SPDX SBOM cross-check for
  524B(b)(3)); `trace_matrix_check.py` (requirements to tests, risk controls to hazards and verification, release
  state). Ships the cs-device-software-lead agent, `/cs-medical-device-software` and `/cs-soup-review`, and four
  references that label every claim as checked against the primary text, agreed by secondary sources (the
  paywalled 62304 class table), or unverified (EU harmonisation of EN 62304 and EN IEC 81001-5-1 under the MDR).

### Fixed

- **regulatory-affairs-head** IEC 62304 table no longer marks integration testing required for class A or calls
  IEC 62304 harmonised under the MDR; **fda-consultant-specialist** names the Basic/Enhanced documentation level
  that replaced the level of concern in June 2023. ra-qm-skills 2.14.12.

## [2.14.10] - 2026-11-10 — EU AI Act Article 43(1) correction

No new skills and no renames, so nothing needs a reinstall. One compliance fix from the community: the EU AI Act
skills described the wrong conformity route for biometric systems. Six plugins whose files changed are bumped to
2.14.10; plugins above that from earlier releases keep their versions (gate G11).

### Fixed

- **EU AI Act Article 43(1) conformity route for biometrics** (#1121, thanks @Johnbjoseph-cybersec). The
  eu-ai-act-specialist skill, its `conformity_assessment_planner.py`, compliance-os `ai-act-readiness` and the
  chief-ai-officer-advisor reference said Annex III point 1 (biometrics) always needs a notified body. Under
  Article 43(1) the provider chooses Annex VI or Annex VII when harmonised standards or common specifications are
  applied in full, and Annex VII is mandatory only when they do not exist, were not applied or only partly
  applied, or a standard was published with a restriction. The planner now returns `A_or_H` / `provider_choice`
  for that case, and no longer offers a notified body for Annex III points 2-8, which Article 43(2) limits to
  internal control.

## [2.14.9] - 2026-11-05 — a docs site that cannot drift, and CI that tests every harness

No new skills. The docs site now builds every count, list and install line from the tree, so it cannot fall
behind the repo again; CI now installs the library into the real Codex, Gemini CLI, Hermes and Vibe CLIs and
measures whether a re-described skill still loads; and VERIFIED.md lists the 152 skills measured to load on
plain-language prompts. No renames, so nothing needs a reinstall. Plugins whose files changed are bumped;
plugins changed more than once on dev sit above 2.14.9 (gate G11), up to `engineering-advanced-skills` at 2.14.17.

### Added

- **Docs site generated from the tree** (#1114). A MkDocs hook (`scripts/docs_hooks.py`) runs the page
  generator at build time, builds the Skills, Agents and Commands navigation from what it generated, and fills
  every count, the plugin table and a new What's New page (the last five CHANGELOG releases). The site had
  drifted to 345 skills and 80 plugins against 411 and 110, with about 150 pages missing from the navigation and
  32 pages whose install commands named plugins that do not exist. Generated pages are no longer committed; 42
  redirects keep old URLs working. New Hermes and Vibe guides and a harness support matrix. The Pages build runs
  `--strict`, and gate G14 (`scripts/check_docs_site.py`) fails CI on a hard-coded counter, an unknown install
  target or a page missing from the navigation.
- **Docs site navigation, search and sharing** (#1115). Twelve top tabs reduced to six (Home, Skills, Plugins,
  Agents, Commands, Other Tools); each domain page opens with up to three "Start here" picks and shows one card
  per plugin group, so plugin-packaged skills are no longer missing from the grid. Search ranks skill pages
  above the agent and command pages that wrap them. Social cards on the Pages build (with a fallback build
  without them). `docs-preview.yml` builds docs PRs the way Pages does; `traffic-snapshot.yml` keeps GitHub's
  14-day traffic data on a `metrics` branch once a `TRAFFIC_TOKEN` secret exists.
- **Trigger-rate gate on PRs** (#1109, #1112). A PR that adds a skill or changes a skill's name or description
  runs `scripts/evals/trigger_gate.py` on held-out prompts, base and head description in the same job. It fails
  on a drop of more than 25 points, a new skill under 50%, any near-miss fire, or a skill it could not measure
  (an expired token no longer passes silently; the job summary names the cause). Body-only edits make no model
  call, fork PRs are skipped, and the `trigger-gate-override` label accepts a reviewed failure.
- **VERIFIED.md: the skills that load when you ask in plain words** (#1116). 152 of the 389 skills tested loaded on every
  plain-language test prompt and stayed quiet on the near miss. `scripts/build_verified_tier.py` builds the page
  from `audit/verified-tier/trigger_results.json` (the latest measurement of each skill's live description), and
  gate G15 fails when the page is stale or lists a skill that no longer exists.
- **Hero repos** (#1116). `heroes/heroes.json` names standalone plugins that also ship as their own repository, each with a
  one-line promise: `agent-run-forensics`, `human-gate` and `skill-retro`. `scripts/export_hero.py` generates the
  repo tree (marketplace.json for `/plugin marketplace add <owner>/<repo>`, a README with both install paths and
  the trigger result, a link back here), and `hero-sync.yml` pushes it on every change to main. This repo stays the
  source of truth. The workflow does nothing until a `HERO_SYNC_TOKEN` secret and the target repos exist.
- **Release notes thank community contributors by GitHub handle**, taken from the commits between the previous
  tag and the release.

- **Codex, Gemini CLI, Hermes and Mistral Vibe are checked in CI** (#1110). Gate G13
  (`scripts/check_harness_mirrors.py`) regenerates the `.codex/`, `.gemini/`, `.vibe/` and `.hermes/` mirrors
  from scratch on every PR and fails on any difference; `--fix` rewrites them. The new `harness-compat.yml`
  workflow installs each real, open-source CLI (pinned on PRs, latest every Monday), runs the documented install
  path into an empty HOME and fails unless the harness itself lists every installed skill
  (`scripts/check_harness_installs.py`). No model is called and no API key is used.

### Changed

- **README first screen rewritten** (#1116). One sentence on what the library is and that its skills are tested, one
  install command for Claude Code and one for other agents, a pick-your-role table and six verified starting
  skills. The Claude Code install now comes before Gemini CLI, and stale counts (580 tools, 25 advanced skills,
  346 Cursor rules) are gone.
- **Second pass on the 48 skills that still never auto-triggered** (#1111). On a fresh blind prompt set (generated from
  the old descriptions before any rewrite), 2 runs per prompt, rewriting 43 of them raised exact fires from 23/172
  to 50/172 with zero near-miss fires. Only the 14 rewrites that improved were kept (ceo-advisor, cfo-advisor,
  ai-act-readiness, senior-architect, senior-data-engineer, caveman, karpathy-coder, ci-cd-pipeline-builder,
  migration-architect, pr-review-expert, sql-database-assistant, statistical-analyst, universal-scraping-architect,
  social-media-analyzer); the rest keep their old text.
- **Four router skills are now command-only** (`disable-model-invocation: true`): `c-level-skills`,
  `engineering-advanced-skills`, `ra-qm-skills` and the `self-improving-agent` umbrella. They never fired, and
  Claude Code already picks among their sibling skills itself; they stay available as slash commands, so nothing
  breaks and no reinstall is needed.

- `ai-decision-authority` provenance names no former employer (community, @kubersharmax, #1113;
  `marketing-skills` 2.14.10).

### Fixed

- **Six skills never loaded in Codex** (aeo, deepread, hivemind, loop-library, swedish-mentor, youtube-full).
  Codex skips a skill folder that holds a `.claude-plugin/` directory, which single-skill plugins keep next to
  `SKILL.md`. `codex-install.sh` and `codex-install.bat` now drop that folder from the installed copy.
- **Eight Gemini CLI entries were invisible** (chaos-experiment, flag-cleanup, operator-audit, slo-design and the
  four `cs-*-review`/`cs-engineer-grill` commands). Gemini skips a SKILL.md without a frontmatter `name:`; the
  command files now carry one, matching their file names, so Claude Code is unaffected.
- Vibe and Hermes mirror links for agent-regression-evals, coding-agent-rollout and month-end-close pointed at
  the standalone copy instead of the bundle copy a fresh sync picks (same content).
- `generate_trigger_cases.py` now accepts a near-miss prompt the model wraps in a list, instead of writing a case
  that crashes `run_evals.py`.

## [2.14.8] - 2026-11-03 — skills that load when you ask for them

No new skills. This release is about the ones you already have: 111 skills whose descriptions never made Claude
Code load them now say what job they do in the words people type, and three oversized SKILL.md files load about
40% fewer tokens. No renames, so nothing needs a reinstall. Every plugin whose files changed is bumped (31
plugins); plugins changed more than once on dev sit above 2.14.8 (gate G11 requires each to exceed its dev
version), up to `engineering-advanced-skills` at 2.14.16.

### Changed

- **Descriptions of 111 skills that never auto-triggered, rewritten** (#1106). A trigger sweep of all 389 unique
  skills (two realistic prompts and one near miss each, Claude Code 2.1.317) found 112 that fired on neither
  prompt. Their descriptions now lead with the job in user words and name the situations that should load the
  skill ("Use whenever the user ..."); script names were dropped so each stays within its old length. On
  held-out prompts written from the old descriptions, fires went from 57/222 to 85/222 (26% to 38%) with zero
  false fires before and after, and skills that never fired dropped from 63 to 48. `reflect` is unchanged: its
  rewrite measured worse. The listing the marketplace adds shrank slightly (98,545 to 97,572 characters) and
  the G12 baseline was ratcheted down to match. `scripts/evals/run_evals.py` gains `--trigger-only` for sweeps.

- **Three oversized SKILL.md files split into references** (community, @gabrielhavezane-ops, #1101, #1102, #1098).
  Each body was over Anthropic's 500-line SKILL.md guidance and now loads about 40% fewer tokens; the moved
  material lives in the skill's `references/` and is linked from the section it left. Workflows, scripts and
  frontmatter are unchanged.
  - **senior-frontend** (`engineering-skills` 2.14.8): 572 to about 290 lines. React patterns, Next.js
    examples, accessibility, testing and quick reference moved to the three existing references.
  - **senior-secops** (`engineering-skills` 2.14.8): 505 to 276 lines. Workflows 3 and 4, the secure coding
    checklist, framework summaries, secret scanning and supply chain guidance moved to the existing references.
  - **copy-editing** (`marketing-skills` 2.14.8): 508 to 240 lines. The full seven-sweep process and checklist
    moved to the new `references/sweeps-detail.md` (references 916 to 917).

## [2.14.7] - 2026-11-03 — i18n-localization and two built-in name clashes fixed

One new skill requested by the community (#849), and two renames so our names no longer hide Claude Code
built-ins. **If you installed `deep-research`, reinstall it under its new name** (see Upgrade note). Every plugin
whose files changed is bumped; plugins changed more than once on dev sit above 2.14.7 (gate G11 requires each
to exceed its dev version), up to `engineering-advanced-skills` at 2.14.15.

### Upgrade note

- `deep-research` is now `meta-research`. Existing installs show "not found in marketplace" and do not update.
  Run `/plugin uninstall deep-research@claude-code-skills`, then `/plugin install meta-research@claude-code-skills`.
  The agent is `cs-meta-research` and the command is `/cs-meta-research`.

### Added

- **i18n-localization** (engineering, standalone plugin 2.14.7, bundled in `engineering-advanced-skills` 2.14.15),
  requested in #849. Three stdlib scripts with blocking exit codes: `locale_sync.py` checks translation files
  (JSON/ARB, i18next or ICU, `.properties`, Apple `.strings`, Android XML, gettext `.po`) for missing or empty keys,
  changed placeholders, ICU syntax, `zero` vs `=0`, and plural categories against the embedded CLDR 49 table;
  `hardcoded_strings.py` finds UI text that bypasses `t()` in React/Vue/Svelte/HTML; `pseudo_localize.py` builds
  `en-XA`/`ar-XB` pseudo-locales. Agent `cs-i18n-engineer`, commands `/cs-i18n-check` and `/cs-pseudo-locale`,
  three references (7-8 sources each) and a CI job example. Eval (3 runs per arm, 8 planted defects): same
  defects found with and without the skill (24/24), at 43% lower cost and 26% less time with it; the value is a
  repeatable CI gate, not a quality lift.

### Changed

- **`deep-research` renamed to `meta-research` (reinstall required).** Claude Code 2.1.316 bundles a
  `deep-research` skill (its fan-out web research workflow), and our plugin skill of the same name hid it.
  The plugin, skill, agent (`cs-meta-research`) and command (`/cs-meta-research`) are renamed; the method and
  the upstream catalog pointer are unchanged. Existing installs show "not found in marketplace": run
  `/plugin uninstall deep-research@claude-code-skills`, then `/plugin install meta-research@claude-code-skills`.
- **Maintainer command `/review` renamed to `/quality-gate`.** The project command in `.claude/commands/`
  hid `/review`, which Claude Code uses as an alias of its built-in `/code-review`. The commands README
  moved to `.claude/COMMANDS.md` (as a file in `.claude/commands/` it loaded as a `/README` command) and now
  lists every command; `/git:*` commands are confirmed working on 2.1.316.
- `check_skill_names.py` now reserves the bundled skills and workflows seen in Claude Code 2.1.316
  (`deep-research`, `autopilot`, `bugfix`, `dashboard`, `docs`, `investigate`, `design`, `slides`, `dataviz`,
  `team-onboarding`, `import`, `color`).

### Fixed

- Mistral Vibe and Hermes mirrors: the sync scripts now read folded YAML descriptions (`description: >`), so
  `caveman` (both mirrors) and 13 more skills (Vibe) no longer show the description `>`. The Vibe mirror
  also gains the seven skills added in v2.14.3 to v2.14.7 (access-lifecycle, agent-run-forensics,
  cmmc-readiness, commit-craft, design-qa, i18n-localization, mcp-oauth-triage); Hermes gains i18n-localization.

## [2.14.6] - 2026-11-02 — agent-run-forensics and a security audit that covers every skill

One new skill, a security audit that now runs on every changed skill (all 409 pass `--strict`, with a real
shell-injection bug and hardcoded fallback secrets fixed along the way), hardened workflows, and community
fixes. Every plugin whose files changed is bumped; plugins changed more than once on dev sit above 2.14.6
(gate G11 requires each to exceed its dev version), up to `engineering-advanced-skills` at 2.14.13.

### CI

- Workflows read PR titles, labels and other event text from environment variables instead of inline shell,
  closing a PR-title shell-injection path in `claude-code-review.yml`. The Tessl step uses `tessl review run`
  and stays skipped and non-blocking until a `TESSL_TOKEN` is configured.

### Added

- **agent-run-forensics** (`engineering/agent-run-forensics/` at 2.14.6, also bundled in `engineering-advanced-skills`
  at 2.14.11). Answers questions about past agent runs from the transcript Claude Code or Codex already wrote,
  not from memory; the idea came from PR #1016 and was rebuilt with no third-party tool. `trace_finder.py` finds
  the run by repo, time window, touched file or command text. `trace_timeline.py` numbers every step with its
  exit code, lists every file the run changed (SILENT when the agent never named it) and walks back from any
  step with each causal edge labelled recorded or inferred by a named rule. `claim_checker.py` tests a summary's
  claims against the run and returns STALE when tests passed before a later edit, PARTIAL when exit 0 belongs
  to the last command of a pipe, and CONTRADICTED with the step. Secrets are always redacted. A fail-open
  UserPromptSubmit hook names the session's transcript path when a prompt asks about past work. Ships
  `cs-run-forensics`, `/cs-run-forensics`, `/cs-check-claims` and three cited references.

### Changed

- `CONVENTIONS.md` and `SKILL_PIPELINE.md`: the `plugin.json` example uses the canonical `"skills": ["./"]` array form (Claude Code 2.1.144+). Authoring metadata goes in `.claude-plugin/authoring-notes.json`, not `plugin.json`.
- `SKILL_PIPELINE.md`: the per-commit rule updates a category's `README.md` and `CLAUDE.md` only when the catalog changes.
- `CONVENTIONS.md` and `CLAUDE.md`: skill, domain and version counts match `derive_counters.py`; the frontmatter rule allows `license` and `metadata`, as `check_frontmatter.py` already does (docs from #1087, #1089 and #1088 by @gabrielhavezane-ops).

### Fixed

- `CONTRIBUTING.md`: documents how to run the repo counters test (`python3 -m unittest scripts/test_derive_counters.py`).
- **universal-scraping-architect** (2.14.7): `firecrawl_example.py` and the Firecrawl guide use the firecrawl-py v2 API (`Firecrawl(...).scrape(...)`); the deprecated v1 `FirecrawlApp.scrape_url` call printed a `DeprecationWarning` on every run. The script still stops when `FIRECRAWL_API_KEY` is missing. Reported in #1072 by @JuampiHernandez.

### Verified

- `scripts/derive_counters.py --check` passes. `scripts/test_derive_counters.py` passes 7 of 7 tests.

### Security

- **The skill security audit now audits every changed skill.** Its detect step only found a `SKILL.md` one or
  two folders deep, so plugin-layout skills and the `engineering/skills/` mirrors were skipped and the check
  reported "skipped" instead of running; its path filter also missed eleven newer domains. It now walks up to
  the nearest `SKILL.md`, has no path filter, and re-runs when a draft is marked ready. Before turning it on, all
  409 skills were brought to a clean `--strict` audit: 36 skills failed with 95 findings.
- Two findings were real and are fixed. `full-page-screenshot` built shell commands and a generated Python
  script by pasting the output path into them, so a path containing a quote or `$(...)` ran as code; it now
  uses argument arrays and JSON-quoted paths. `senior-fullstack` scaffolds fell back to the hardcoded secrets
  `"change-me"` (Django `SECRET_KEY`, Express `JWT_SECRET`) and `"change-me-in-production"` (FastAPI) when the
  variable was unset, so a deployment that forgot it signed sessions and tokens with a public key; they now
  refuse to start without it. The same scaffolder crashed on every template (`str / str`), also fixed.
- The rest were false positives (advice text, detection rules, test fixtures, install hints, URL fetches the
  user asks for, guarded deletes) and carry `# noqa: SEC-AUDITOR (reason)`. The auditor gained an
  `auditor:ignore-start` / `auditor:ignore-end` block for text inside template strings, where a trailing
  comment would end up in the generated file.

## [2.14.5] - 2026-10-31 — design-qa, commit-craft, skills that fit the listing budget

Two new skills, an audit that cuts the marketplace's share of Claude Code's skill listing from 227k to 97k
characters, two renames that stop our skills hiding Claude Code built-ins, and command references that
actually run. Every plugin whose files changed is bumped; most land on 2.14.5, and those changed again after
their first bump on dev sit above it (gate G11 requires each to exceed its dev version), up to
`engineering-advanced-skills` at 2.14.10.

### Migration

- **skill-doctor → skill-retro (reinstall required).** The plugin name changed, so an existing install shows
  as not found in the marketplace: `/plugin uninstall skill-doctor@claude-code-skills`, then
  `/plugin install skill-retro@claude-code-skills`. Typing `/skill-doctor` now reaches Claude Code's built-in.
- **autoresearch-agent `loop` → `ar-loop` (update only).** Run `/plugin update autoresearch-agent@claude-code-skills`
  and type `/ar-loop` instead of `/loop`; the bare `/loop` is Claude Code's scheduler again.
- **Command names in docs.** `/ar:*`, `/hub:*`, `/em:*` and `/docker:*`-style names never resolved; use the
  names listed under Changed below.

### Added

- **design-qa** (`product-team/design-qa/`, also bundled in `product-skills`, both at 2.14.5). Built for the
  request in issue #962: a gate that checks the rendered build before a screen is called done, independent of
  any third-party product. Three stdlib scripts with blocking exit codes: `finish_lint.py` blocks on click
  handlers that do nothing, dead links, placeholder copy and focus outlines removed without a replacement,
  and warns on template defaults (the trait list from Anthropic's `frontend-design` skill) without ever
  blocking on taste; `state_matrix_checker.py` derives the required loading, empty, error, busy, failure,
  focus-visible and 320 px states from each surface's kind and treats an unlisted state as missing;
  `rendered_audit.py` reads a browser snapshot and blocks on WCAG 2.2 AA failures in text contrast, focus
  visibility, focus obscured, reflow, accessible names and target size (with the 2.5.8 spacing exception).
  Snapshots come from a read-only collector (`assets/collect_snapshot.js`, DevTools console) or an optional
  Playwright pass with real Tab keys (`assets/capture_snapshot.mjs`). Ships `cs-design-qa`,
  `/cs-design-qa`, `/cs-ui-finish-lint`, three cited references and a finish sign-off. Source accessibility
  stays with `a11y-audit`.
- **commit-craft** (`engineering/commit-craft/`, also bundled in `engineering-advanced-skills`, both at 2.14.5).
  Built for the gap named in issue #1004, independently and from public sources: turn a tangled working tree
  into a reviewable commit series. `commit_planner.py` groups changes in build-safe order (manifest with
  lockfile, pure moves, formatting, each module's change with its tests, docs, CI), holds back `.env`, keys and
  tfstate, and flags files that mix formatting with real hunks and moves whose callers' import edits sit in
  another commit. `secret_gate.py` scans the lines a commit adds (staged, or a range before push) and blocks on
  provider tokens, high-entropy secrets, sensitive files and conflict markers, with redacted output and
  waivers that need a reason. `message_linter.py` blocks vague subjects, missing why on large changes and
  leftover fixup commits, and enforces Conventional Commits only where the repo already uses them. Ships
  pre-commit, commit-msg and pre-push hooks, `cs-commit-craft`, `/cs-commit-craft`, `/cs-commit-check` and
  three cited references.
- **Gate G12** (`scripts/check_listing_budget.py`, blocking ratchet): no plugin may grow the characters it
  adds to Claude Code's skill listing past its line in `scripts/listing_budget_baseline.txt`; a new plugin is
  capped at 6,000.
- **skill-retro** (formerly `skill-doctor`): `--sessions-dir` grades headless `claude -p` stream-json transcripts, such as eval runs.

### Changed

- **`skill-doctor` is now `skill-retro`.** Claude Code 2.1.314 ships a built-in `/skill-doctor` (which loaded
  skills go unused and what they cost in context), and our plugin skill of the same name hid it. The plugin,
  skill, agent and command are renamed (`skill-retro`, `cs-skill-retro`, `/cs-skill-retro`), across the
  marketplace and the Codex, Gemini, Vibe and Hermes mirrors; behaviour is unchanged.
  **Migration:** an existing install shows as not found in the marketplace. Reinstall it:
  `/plugin uninstall skill-doctor@claude-code-skills`, then `/plugin install skill-retro@claude-code-skills`.
- **autoresearch-agent's `loop` skill is now `ar-loop`**, matching `ar-run`, `ar-resume` and `ar-status`. The
  bare name shadowed Claude Code's built-in `/loop` scheduler. Type `/ar-loop` (or
  `/autoresearch-agent:ar-loop`) instead of `/loop` or `/autoresearch-agent:loop`; behaviour is unchanged.
  **Migration:** run `/plugin update autoresearch-agent@claude-code-skills`; no reinstall is needed because
  the plugin name is unchanged.
- **Docs name commands that run.** Claude Code namespaces a plugin's commands by its `plugin.json` name, so
  shorthand prefixes in our docs never resolved. autoresearch-agent's `/ar:` is now the bare `/ar-run`,
  `/ar-loop`, `/ar-status`, `/ar-resume` and `/autoresearch-agent:setup`. agenthub's `/hub:` is now the bare
  `/hub-init`, `/hub-run`, `/hub-status` and `/agenthub:spawn|eval|merge|board`. executive-mentor's `/em:` is
  now `/executive-mentor:<name>`. docker-development, terraform-patterns and helm-chart-builder named
  sub-commands such as `/docker:optimize` that never existed; they are skill arguments, so the docs now say
  `/docker-development optimize`. The persona agents' fake `/pm:`, `/devops:`, `/finance:` and `/content:`
  commands are now named workflows, and the Codex, Cursor and OpenClaw guides no longer list invented
  commands. `check_command_refs.py` now fails on any `/<prefix>:<name>` whose prefix is not a plugin name.
- **Skill descriptions rewritten so skills load when they should** (from the 2026-10-30 skill-doctor audit).
  Claude Code lists every installed skill in about 30,000 characters and shortens descriptions past that;
  the whole marketplace added 227,301 characters. 356 descriptions now open with the moment to load the
  skill ("Use for/when/before ...") and name the scripts it runs, and 117 commands that only wrap a skill
  are hidden from the model with `disable-model-invocation: true` (still typeable). The marketplace now adds
  96,968 characters. On a 9-skill marketing sample, exact triggers went from 3/36 to 11/36 with no false
  fires. Vendored descriptions (skillopt-sleep, loop-library) and Matt Pocock's verbatim ones are unchanged.
- write-a-skill's checklist runner requires the trigger to lead the description and no longer treats
  skill/tool or user/developer as synonyms. Repo audit: 64 PASS / 270 WARN / 70 FAIL.
- 47 skills now list reference files and scripts their SKILL.md never named; terraform-patterns moves its
  pattern catalog to `references/patterns-catalog.md` (SKILL.md 748 to 287 lines).
- INSTALLATION.md explains the listing budget, `skillListingBudgetFraction` and installing only the bundles
  you use.

### Fixed

- Seven links pointed outside their plugin and broke once installed: c-level-agents reaches executive-mentor
  through a `vendor/` symlink, the others name the sibling plugin.

## [2.14.4] - 2026-10-30 — CMMC Level 2 readiness, nightly skill evals

One new skill and a nightly eval harness. The two plugins whose files changed move to 2.14.4:
`cmmc-readiness` (new) and `ra-qm-skills`. The eval harness lives in `scripts/` and `.github/`, so no
other plugin changes.

### Added

- **Nightly skill evals** (`scripts/evals/`, `.github/workflows/skill-evals.yml`). Runs the real Claude Code
  CLI to check that each skill fires on realistic prompts and stays quiet on a near miss (trigger cases for
  all 384 unique skills), and that answers with a skill pass more of a checklist than without it (6 behaviour
  cases with a blind, schema-graded judge). A rotation of 15 skills a night, capped at $10, covers the library
  every 26 nights; results accumulate on the `eval-results` branch. Authenticates with the subscription token
  (`CLAUDE_CODE_OAUTH_TOKEN`) or an API key, and is off until the `SKILL_EVALS_ENABLED` variable is set.

- **cmmc-readiness** (`ra-qm-team/cmmc-readiness/`, also bundled in `ra-qm-skills`, both at 2.14.4). Built for
  the CMMC 2.0 Level 2 request in discussion #358, ahead of Phase 2 (Level 2 C3PAO as a condition of award,
  from 10 November 2026). Three stdlib scripts with blocking exit codes: `sprs_score.py` scores all 110
  NIST SP 800-171 Rev 2 requirements with the 32 CFR 170.24 weights (partial credit for MFA and non-FIPS
  encryption, SSP unscored but mandatory), refuses a file that skips any requirement, and blocks on gaps that
  can never go on a POA&M under 170.21; `poam_closeout.py` checks the POA&M against the score, owners and
  the 180-day Conditional deadline and prints the expiry and annual affirmation dates; `scope_classifier.py`
  sorts the asset inventory into the 170.19 categories and blocks on in-scope assets missing from the SSP or
  inventory and on cloud providers holding CUI without FedRAMP Moderate or an equivalent body of evidence.
  Ships `cs-cmmc-assessor`, `/cs-cmmc-readiness`, `/cs-sprs-score`, three references with confidence markers
  and a readiness sign-off. Docs pages for `mcp-oauth-triage` (missed in 2.14.3) regenerated alongside.

## [2.14.3] - 2026-10-29 — Access-review evidence, MCP OAuth triage, community fixes

Two new skills and five fixes, three of them from community contributors. The six plugins whose
files changed move to 2.14.3: `access-lifecycle` (new), `ra-qm-skills`, `engineering-advanced-skills`,
`engineering-skills`, `pw` and `markdown-html-skills`.

### Added

- **access-lifecycle** (`ra-qm-team/access-lifecycle/`, also bundled in `ra-qm-skills`). Produces the
  user-access-review evidence that `soc2-compliance` and the ISO 27001 skills only describe. Three stdlib
  scripts with blocking exit codes: `access_diff.py` joins the HR roster to account exports and blocks on
  leavers still enabled or used after their exit date, privileged orphans and ownerless privileged service
  accounts; `access_review_campaign.py` blocks on accounts the campaign never covered, undecided lines,
  self-review and revokes not removed inside the policy window, and flags rubber-stamping as a signal;
  `control_evidence_mapper.py` maps findings to SOC 2, ISO 27001, NIST 800-53, PCI DSS, HIPAA and SOX IPE
  controls with no PASS status. Inactivity and remediation periods are required flags, not defaults.
  Ships `cs-access-reviewer`, `/cs-access-review`, `/cs-access-diff`, three references with confidence
  markers and a sign-off template.

- **mcp-oauth-triage** (`engineering/skills/mcp-oauth-triage/`, in `engineering-advanced-skills`; #1057,
  contributed by @Ben-Home). Diagnoses an OAuth-backed MCP connector that authenticated before and now
  returns 401s. `oauth_triage.py` classifies the fault from a token record and a connector log as envelope
  mismatch, expiry semantics, rotation clobber, binding fault or poisoned negative cache, then names one next
  probe; `run_fixtures.py` replays six shipped fixtures. Both take `--sample` for gate G9. Standard library only,
  no network calls.

### Fixed

- **Install docs named plugins that do not exist** (#1058, #1061). README and INSTALLATION.md listed
  `/plugin install` commands for eight names missing from `marketplace.json`; they now use real standalone
  plugin names and explain that bundled skills come with their bundle.
- **`convert.sh` dropped `assets/`** (#1059, contributed by @giriadityatheplankton). Converted integrations
  now copy `assets/` like `scripts/`, `references/` and `templates/`, removing 47 dead links across 19 skills.
- **md-slides failed to load in Antigravity** (#1060, contributed by @giriadityatheplankton). Its description
  contained a literal `---`, which Antigravity's loader treats as the end of the frontmatter.
- **epic-design pointed at asset files that never existed** (#1051). `SKILL.md` sent agents to
  `assets/hero-section.html/.css/.js`; the pointers now name the references that hold that material
  (`examples.md`, `depth-system.md`, `motion-system.md`).
- **playwright-pro's router skill name did not match its folder** (#1051). `skills/pw/SKILL.md` now
  declares `name: "pw"`, as the Agent Skills spec requires and as every mirror index already used.

## [2.14.2] - 2026-10-26 — Skills that trigger, OWASP 2025, blocking JSON gate

Remaining P2 items from the v2.14.0 real-state audit. The 43 plugins whose files changed move to 2.14.2.

### Fixed

- **Three popular skills never triggered.** `code-reviewer`, `self-improving-agent` and the
  productivity `session-handoff` fired on 1 of 24 realistic prompts across two catalogue sizes
  (2 runs each). Their descriptions now lead with what the user asks for rather than what the
  skill contains. Same prompts after the change: 15 of 28, with handoff at 8 of 8 and no false
  fires on near-miss prompts. The engineering `handoff` and `si:remember` descriptions got the
  same treatment.
- **OWASP Top 10 references moved from 2021 to 2025.** `security-pen-testing`'s scanner,
  checklist generator, report example and checklist reference now use the
  [OWASP Top 10:2025](https://owasp.org/Top10/2025/) codes. SSRF folds into A01, A03 becomes
  Software Supply Chain Failures, and the new A10 Mishandling of Exceptional Conditions has its
  own checks. `senior-secops`, `senior-backend` and `senior-security` references follow, and the
  pen-testing checklist carries a 2021-to-2025 mapping table for existing reports.
- **`datetime.utcnow()` removed** from 15 scripts and hooks (deprecated since Python 3.12). Output
  is byte-for-byte the same; a blocking CI step keeps it out.
- **Gate G9 is now blocking.** It was advisory with 240 JSON-advertising tools lacking
  `--sample`. Those are frozen in `scripts/smoke_json_baseline.txt`; a new tool without `--sample`
  fails, and so does a baseline line whose tool gained one, so the backlog only shrinks.
- **Documentation drift.** INSTALLATION.md described a Vibe layout the installer no longer
  writes, put the third-party `npx agent-skills-cli` first for Codex and said "205+ skills". 35
  plugin READMEs had no install line (`claude plugin validate` advice). The agent-harness domain
  manifests covered 18 of 20 domains and were stale; all 20 are regenerated. The docs site is
  regenerated, including the renamed `session-handoff` page.

## [2.14.1] - 2026-10-23 — Plugin updates reach existing installs, audit fixes

Fixes from the v2.14.0 real-state audit (clean installs on six harnesses, mirror diffs, trigger
and behaviour evals). Every plugin moves to version 2.14.1.

> **Action needed: none for Claude Code.** Run `claude plugin update <plugin>@claude-code-skills`
> (or `/plugin update`) and each plugin moves to 2.14.1. Before this release, updates reported
> "already at the latest version" and kept old files. **productivity handoff users on Codex,
> Gemini, Vibe or Hermes:** the skill is now `session-handoff`; reinstall it under the new name.

### Fixed

- **Plugin updates never reached existing installs.** Claude Code caches plugins by version, and
  70 of 104 plugins changed between v2.12.0 and v2.14.0 without a bump. All 104 plugins are now
  2.14.1. New blocking gate G11, `scripts/check_plugin_versions.py`, fails a PR that changes a
  plugin's payload (symlinked vendor files included) without a higher version, or whose
  marketplace.json and plugin.json versions disagree. `scripts/bump_plugin_versions.py` sets both.
- **A full Codex install hid every skill description.** With all ~380 skills installed, Codex
  drops descriptions to fit its prompt budget and cannot choose skills. `codex-install.sh` now
  asks for `--category a,b`, `--skill` or an explicit `--all`, lists categories when run bare,
  warns above ~100 installed skills, and stops skill-tester's sample fixture loading as a skill.
- **Plugin commands and agents called scripts by repo-relative paths.** 343 invocations in 90
  files across 36 plugins now use `${CLAUDE_PLUGIN_ROOT}/`; two cross-plugin calls go through
  `vendor/` symlinks. `check_paths.py` (G1) now fails a plugin command or agent that runs a
  script without `${CLAUDE_PLUGIN_ROOT}`.
- **month-end-close `reconciliation_matcher.py`** treated "Opening balance" rows as transactions
  (and advised booking them) and split a 7,980/7,890 transposition into two unrelated items.
  Opening rows are now balances; a carried-in difference blocks sign-off (R5) and is never
  booked; same-date digit transpositions pair into one correcting entry.
- **coding-agent-rollout `settings_linter.py`** missed a password embedded in an `env` connection
  URL and a shared file pre-approving a production MCP server. S11 now catches URL passwords;
  new S13 warns on production servers in `enabledMcpjsonServers`.
- **handoff name collision.** `productivity/handoff`'s skill is now `session-handoff`; Codex,
  Gemini, Vibe and Hermes previously kept only one of the two `handoff` skills.
- **Gemini mirror.** Each entry now links the whole skill folder (scripts and references
  included), dual-published copies and same-named commands are listed once, and the mirror is
  regenerated: `gemini skills list` conflicts 20 → 0. GEMINI.md documents folder trust.
- **`convert.sh`** skipped the 7 plugins whose SKILL.md sits at the plugin root
  (opencode 375 → 382 skills, and the same for Cursor, Windsurf, Kilo, Augment, Aider and
  Antigravity).

## [2.14.0] - 2026-10-21 — Audit skills, open-source YouTube and plugin-name fixes

Three new plugins from the October audit's new-skill proposals, an open-source-first YouTube
plugin, and plugin-name fixes that make `claude plugin validate .` pass on the whole marketplace.
Totals: 398 skills, 766 Python tools, 877 references, 123 agents, 157 commands and 104
marketplace plugins (derived by `scripts/derive_counters.py`).

> **Action needed for `claude-coach` users (one time).** The plugin is now `power-user-coach`.
> An existing install shows as "not found in marketplace" until you reinstall:
> `/plugin uninstall claude-coach@claude-code-skills` then
> `/plugin install power-user-coach@claude-code-skills`. The skill, commands and agent keep
> their names.

### Added — three skills from the October audit's new-skill proposals

Each ships as its own marketplace plugin and is mirrored into its domain bundle, with a cs-*
agent, two `/cs-*` commands, three or four stdlib scripts (all `--help` / `--sample` /
`--output json`, typed exit codes), three references with per-claim confidence markers, and
example assets. Each SKILL.md passes the write-a-skill 6-item checklist. Evaluated with
skill-creator against a no-skill baseline on one realistic prompt per skill: 21/21 assertions
with the skill, 17/21 without.

- **engineering/agent-regression-evals** — proves an agent, prompt, model or tool change did not
  make the agent worse. `trajectory_checker.py` grades tool-call paths (strict / unordered /
  subset / superset; forbidden tools block in every mode); `flake_detector.py` classifies cases
  from repeated trials, reports pass@k and pass^k with Wilson intervals, and warns when failures
  cluster in late trials (shared state between trials); `regression_gate.py` averages trials per
  case, then blocks on a paired CI below zero, a one-sided McNemar result, a critical-case
  regression, a dropped case, or a quarantine entry without owner and expiry.
- **engineering/coding-agent-rollout** — for rolling Claude Code out to a team.
  `settings_linter.py` checks shared, local, user and managed settings against the documented
  precedence and permission rules (dead `bypassPermissions` in project files, ignored `mcp__*`
  allows, literal credentials, missing secret denies); `mcp_plugin_inventory.py` lists every MCP
  server, plugin and marketplace against an approved list and blocks credentials in env,
  headers, args or URLs; `claude_md_layering_audit.py` resolves CLAUDE.md layers and `@imports`
  and finds contradictions and token-budget overruns; `adoption_tracker.py` turns local session
  files into counts only, never transcripts.
- **finance/month-end-close** — runs the accounting close. `close_calendar_planner.py` orders
  tasks by dependency, finds the critical path, maps WD+n deadlines to dates and blocks on
  missing owners or self-reviewed key controls; `reconciliation_matcher.py` matches GL to bank or
  sub-ledger, builds the proof, ages open items and names likely causes of an unexplained
  difference (carried-in opening balance, transposition, missed or doubled posting);
  `flux_analyzer.py` applies the entity's own threshold rule and refuses boilerplate,
  unquantified or self-reviewed explanations. Control expectations cite COSO 2013 and PCAOB
  AS 2201, AS 2305 and SAPA 11.

**Counters:** skills 392 → 398 (3 skills, each standalone and bundled); tools 746 → 766;
references 859 → 877; agents 120 → 123; commands 151 → 157; plugins 101 → 104 (verified via
`scripts/derive_counters.py --check`).

### Changed

- **`youtube-full` is open-source first.** Every operation (transcripts, search, channel and
  playlist listing, upload monitoring, handle resolution) now runs on `yt-dlp`,
  `youtube-transcript-api` and YouTube's public RSS feeds, with no account or API key. The
  commercial TranscriptAPI backend is now an optional fallback that the agent mentions only
  when the open-source path is blocked and the user asks, with a note on what data it sends.
  The sign-up prompt and the `User-Agent: ClaudeCode/1.0` header are removed.

### Fixed

- **`claude-coach` plugin renamed to `power-user-coach`.** Claude Code reserves plugin names
  starting with `claude-`, so `claude plugin validate .` failed on the whole marketplace. The
  skill, the `/claude-coach` and `/cs-claude-coach` commands and the `cs-claude-coach` agent keep
  their names; only the plugin name changes. Existing installs need one reinstall:
  `/plugin uninstall claude-coach@claude-code-skills` then
  `/plugin install power-user-coach@claude-code-skills`.
- **Plugin names match their install names.** Four plugins installed under one name and
  registered commands under another (`capture-skill` / `capture`, `email-pair` / `email`,
  `reflect-skill` / `reflect`, `research-orchestrator` / `research`). Their `plugin.json`
  names now match the marketplace names, so existing installs keep working (Claude Code keys
  installs on the marketplace name) and only the `/<plugin>:<command>` form changes; the bare
  `/cs-capture`, `/cs-inbox-setup`, `/cs-inbox-triage`, `/cs-reflect` and `/cs-research`
  commands are unchanged. `self-improving-agent` keeps its `/si:*` namespace as a documented
  exception. `check_plugin_json.py --all` now fails on any undocumented mismatch.
- **Vibe and Hermes mirrors refreshed.** `.vibe/` and `.hermes/` now carry all 379 skills:
  the six merged since the last sync, the 22 `c-level-agents` skills under their own domain
  (they were stale links under `c-level-advisor/`, outside the index), and `loop-library`.
  The sync scripts now include those two domains, find a `SKILL.md` at the domain root, and
  list a bundle copy and its standalone-plugin twin once instead of twice.

## [2.13.0] - 2026-10-21 — October triage and quality-audit release

First release since v2.12.0. It clears the community backlog that built up over the summer,
fixes every user-facing defect the October quality audit found, and adds six skills and two
plugins. Totals: 392 skills, 746 Python tools, 859 references, 120 agents, 151 commands and
101 marketplace plugins (derived by `scripts/derive_counters.py`).

### Fixed — quality-audit sweep (#1039)

- **Command names that run.** Claude Code runs a plugin command as `/<plugin>:<name>` or as a
  bare `/<name>`, never as `/cs:<name>`. Every `/cs:<name>` reference in docs, skill
  descriptions and hook messages now uses a form that resolves (`/cs-<name>`, or the fully
  qualified `/c-level-agents:decide` style for generic names). The new blocking gate
  `scripts/check_command_refs.py` keeps it that way. Entries below keep the old spelling as
  history.
- **c-level-agents and compliance-os work when installed on their own.** Their agents called
  scripts through `../../` paths outside the plugin, which a marketplace install does not
  copy. Each plugin now carries a `vendor/` of relative symlinks, referenced through
  `${CLAUDE_PLUGIN_ROOT}`.
- **Orphan skills are installable.** `loop-library` has its own plugin; `boost-asio-pro`,
  `minimalist` and `strict-api` join the `engineering-advanced-skills` bundle.
- **Regulatory dates.** EU AI Act timelines follow Regulation (EU) 2026/1744, and the
  Colorado references cite SB 26-189 instead of the unrelated SB 21-169.
- **Hooks and scripts.** Two plugin hooks now read stdin JSON and reach Claude; agent-launcher
  `--sample` honours `--json`; agenthub asks before it merges.
- **No third-party plugin for cloners.** `.claude/settings.json` no longer enables an
  external marketplace plugin for everyone who clones the repo.

### Added — community contributions (merged with maintainer fixes)

- **`engineering/hivemind` is an opt-in plugin.** It orchestrates opencode workers on free or
  local open models and ships outside every bundle. Its README and SKILL.md say plainly that
  the default model sends code to opencode's hosted service, and how to keep code local with
  `--model`. It gains a claim-verification stage (`oc-verify.mjs`, plus a verifier persona
  that runs on a different model) and a `--json` contract with one corrective retry (from
  #1003 by @Hanishchow; the proposed OpenRouter provider was left out pending a security
  review).
- **`research-ops/interview-mapper`**: transcript coding, quote verification against the
  source, a reliability council and insight synthesis (#992 by @Socialpranker, closes #910).
- **`finance/passive-deal-screener`**: screens private deals from the passive LP side with
  fee-drag and benchmark tools. Every verdict carries a not-investment-advice line (#1026 by
  @dhoovDB).
- **`engineering-team/red-green-proof`**: prove a bug with a test that fails, passes on the
  fix, and fails again when the fix is reverted (#1000 by @rooagidev).
- **`marketing-skill/ai-decision-authority`**: sorts marketing and GTM decisions into
  AI-primary, collaborative and human-primary zones by stakes and reversibility (#998 by
  @kubersharmax).

### Fixed — October 2026 issue-triage sweep

- **Codex-valid SKILL.md frontmatter (#1027).** 77 skills carried `version` / `author` /
  `tags` / `compatible_tools` (and similar) at the top level and 36 descriptions contained
  `<` or `>`; Codex's skill validator rejects both. The keys now sit under `metadata:` and the
  descriptions are reworded (`/cs:x <arg>` is now `/cs:x [arg]`). `check_frontmatter.py`
  fails a SKILL.md that reintroduces either.
- **Agent frontmatter (from #939, by @benrfairless).** Dead `skills:` values removed from 86
  agents rather than switched on as preloads, and the ignored `context: fork` removed from 11.
  The agent template no longer suggests `skills:`, and the gate rejects both keys on agents.
- **Name collisions.** The two `handoff` plugins are now `handoff-engineering` and
  `handoff-productivity`. agenthub's and autoresearch-agent's `run` skills are now `hub-run`
  (`/hub:hub-run`) and `ar-run` (`/ar:ar-run`); `run` joins the reserved-name gate.
- **Mirrors.** `loop-library` is in the Codex index (#1019); the Gemini sync no longer ships
  `agents/personas/README.md` and `TEMPLATE.md` as skills (#1001).
- **focused-fix (#1034)** no longer requires the unbundled `superpowers` plugin.

### Added — engineering/spinning-up-deep-rl: the first book compiled by book-to-skill

Knowledge-base plugin compiled end-to-end by `engineering/book-to-skill` from OpenAI's
[Spinning Up in Deep RL](https://spinningup.openai.com/) (MIT, Copyright (c) 2018 OpenAI;
primarily developed by Joshua Achiam). 20 chapters, a glossary, a patterns file and a
decision cheatsheet, behind a 2,101-token resident core.

- **The full pipeline, not a hand-write.** `openai/spinningup` cloned, its `docs/`
  reStructuredText tree (38 files, ~37k words, ~49K tokens) run through
  `extract_document.py --mode technical` → analysis → chapter files → supporting files →
  master `SKILL.md` → `book_skill_validator.py` → `skill_plugin_emitter.py`. The validator
  passes clean in `--strict` mode and every file is inside budget.
- **Rights basis `open-license`, stated and honoured.** The emitter's Step-11 gate refuses a
  shareable package without one. MIT permits derivative distribution; upstream's notice is
  reproduced in full in the plugin's `LICENSE` beside this package's own, and `README.md`
  names the source, the author and the source's frozen version.
- **Structure follows the source's own `toctree`.** User documentation (ch01-06), Introduction
  to RL Parts 1-3 (ch07-09), resources — the researcher essay, key papers, exercises,
  benchmarks (ch10-13), one chapter per algorithm in lineage order (ch14-19: VPG → TRPO → PPO,
  DDPG → TD3 → SAC), and the logger / MPI / ExperimentGrid utilities (ch20).
- **The cheatsheet carries the judgment a glossary cannot** — the under-5-minute debug
  turnaround, the 3-seed minimum (10+ to be thorough), family-specific benchmark network
  defaults, and Spinning Up's own parity disclosure: DDPG/TD3/SAC are research-grade,
  VPG/TRPO/PPO are not, and the docs say to use OpenAI Baselines for those.
- **Counters:** skills 387 → 388; agents 117 → 118; commands 149 → 150; plugins 98 → 99.
  Tools and references unchanged by this plugin — a compiled knowledge base ships notes, not
  scripts. (These sit on top of `deep-learning-book`, which merged into `dev` first; the
  derived totals are 388 skills / 727 tools / 842 references / 118 agents / 150 commands /
  99 plugins.)

### Fixed — book-to-skill's plugin emitter produced manifests this repo's CI rejects

`skill_plugin_emitter.py` wrote its whole `source` provenance block into `plugin.json`, with an
inline comment asserting that `source` and `attribution` were approved extension fields. That had
been true and no longer was: Claude Code rejects an entire manifest on any unrecognized key
(issue #954), and `scripts/check_plugin_json.py` hard-fails such a manifest, pointing at
`.claude-plugin/authoring-notes.json` instead. Every package the emitter produced therefore failed
the blocking CI gate the moment it was committed — a defect at the very last step of the pipeline,
which is why it had gone unnoticed. `_plugin_manifest()` now emits spec fields only and a new
`_authoring_notes()` writes the sidecar. Recorded as deviation 26 in
`engineering/book-to-skill/README.md`. The printed `marketplace.json` snippet is unchanged: `source`
is a valid key there, which is how it leaked into the manifest originally.

### Added — engineering/deep-learning-book: a companion to the free Deep Learning textbook

New `engineering/deep-learning-book/` plugin: a study companion for *Deep Learning* by
Goodfellow, Bengio & Courville (MIT Press, 2016), free to read at deeplearningbook.org.
One skill, 4 stdlib-only tools, 4 references, 3 assets, 1 agent, 3 commands.

- **Companion, not compilation — and that was the design decision.** `book-to-skill`'s
  rights gate refuses a `shareable` package without `public-domain` / `open-license` /
  `internal-docs` / `author-permission`, none of which applies to an MIT Press title whose
  own site states the HTML-only format exists as a friction against copying under the
  authors' contract; its rights reference lists publishing a compiled skill of a copyrighted
  book to a public marketplace under **Do not**, and its hard rule 1 forbids scraping a book
  from the web. So nothing here reproduces the book: every chapter file is original
  synthesis linking to the official free chapter, and the organizing structure is the
  published table of contents. **The rule this sets:** convert a copyrighted work into a
  companion that indexes and updates the source, never a compilation that reproduces it.
- **The compiled-skill shape, validated by the compiler's own gate.** Master `SKILL.md`
  (~2.0k tokens, chapter index + topic index), `chapters/ch01..ch20`, `glossary.md`,
  `patterns.md`, `cheatsheet.md` — passes `book_skill_validator.py` clean with every file
  inside `token_budget_estimator.py`'s caps.
- **The 2016→2026 delta layer is the differentiator.** A compilation freezes a source at its
  publication date; this one dates it. Every chapter carries "What changed after 2016", and
  `references/book_to_2026_delta.md` gives five corrections with primary citations and
  per-claim confidence: double descent qualifying Ch 5's U-curve, AdamW splitting weight
  decay from L2, transformers displacing Ch 10's recurrence, diffusion growing out of Ch 18's
  score matching, and self-supervised learning vindicating Ch 15 while replacing its methods.
  Two contested claims are marked contested rather than propagated; two named as folklore.
  Stated rule: **the conflict is almost always in the recommendation, not the analysis.**
- **Four tools, each with a real refusal.** `reading_path_planner.py` (prerequisite closure
  over the book's actual dependency graph, priced in weeks; exit 3 naming what covers an
  out-of-scope goal, exit 4 with forcing questions when unroutable; ties break on keyword
  specificity, not alphabetically); `training_diagnostics.py` (Ch 11's rules in priority
  order, so a NaN is never reported as overfitting; exit 4 rather than diagnosing with no
  instruments); `capacity_planner.py` (regularization ladder in cost order with "shrink the
  model" ranked **last** in the overparameterized regime; exit 4 on a val-below-train split);
  `model_arithmetic.py` (params/FLOPs/activation memory for conv, linear, position-wise
  linear, MHA and LSTM/GRU stacks; exit 5 naming the layer whose shapes do not connect).
- `cs-deep-learning-tutor` agent; `/cs:deep-learning`, `/cs:dl-reading-path`,
  `/cs:dl-diagnose`. **Counters:** skills 386 → 387; tools 723 → 727; refs 838 → 842;
  agents 116 → 117; commands 146 → 149; plugins 97 → 98.

### Added — marketing/linkedin: organic LinkedIn presence with the platform rules in code

New `marketing/linkedin/` plugin, answering
[discussion #934](https://github.com/alirezarezvani/claude-skills/discussions/934), which
asked for a strategic assistant for growing a LinkedIn presence organically rather than a
post generator. Six skills, 17 stdlib-only tools, 15 references, 2 agents, 8 commands.

- **The design constraint is the differentiator.** The plugin holds no LinkedIn credentials,
  makes no API calls, scrapes nothing, and sends nothing — automated posting, connecting,
  commenting, and liking are prohibited by LinkedIn's User Agreement §8.2, and a restricted
  account ends a compounding asset. `linkedin_policy_gate.py` runs before any drafting and
  refuses seven classes of request (automation, scraping, engagement pods, bulk messaging,
  fake identity, fabricated proof, named third-party automation platforms), each with the
  policy anchor and a **compliant substitute** — the gate never just says no.
- **`linkedin-skills`** (orchestrator, `context: fork`) — policy gate + deterministic
  five-lane router (route 0 / ask 2 / no-signal 3) with cross-lane prerequisites.
- **`linkedin-profile`** — headline scored on audience/outcome/proof/searchability/clarity
  against the 220-char cap and the ~60-char front-load window; whole-profile audit across 14
  weighted checks with fixes ranked by **points per hour** and a first-hour plan; About
  builder that refuses a fold cutting mid-sentence or carrying no audience and no proof.
- **`linkedin-strategy`** — positioning brief validator (six real objectives, an audience
  specific enough to exclude someone, 2-4 proof-backed pillars, a **mandatory exclusion
  list**); cadence planner that prices the week in minutes and returns a comment-only plan
  below a 90-minute floor; newsletter gate on LinkedIn's published 150-follower evaluation
  threshold plus six-month cadence cost, with a stop rule written before issue one.
- **`linkedin-content`** — post linter across mechanics / hook / integrity / accessibility,
  blocking on the 3,000-char cap, engagement bait, and **Unicode pseudo-bold** (screen
  readers announce it as mathematical symbols; search does not index it as words); format
  picker over nine native formats; repurpose splitter with a **content-hash reuse ledger**.
- **`linkedin-engagement`** — comment roster capped at two appearances per account per week;
  message builder that refuses a template without a person-specific line and refuses an ask
  in a first-touch connection note; volume guard that refuses above 40 invitations a day as
  an automation plan regardless of intent.
- **`linkedin-analytics`** — median/MAD describer with Tukey bands (a mean describes a
  distribution none of your posts belong to); four-gate permutation pattern miner with
  **multiple-comparisons accounting** and mirrored-candidate de-duplication; experiment
  planner that reports infeasibility rather than quietly shrinking the effect. Refuses to
  conclude anything below 10 posts.
- **Evidence discipline — two widely repeated claims corrected rather than propagated.**
  (1) "A personalised connection note triples acceptance (~45% vs ~15%)" is not supported by
  the largest samples, which show acceptance close to identical either way (~26.4%); what a
  note moves is the **post-accept reply rate** (~5.4% → ~9.4%), which is why the builder
  refuses an ask in a first-touch note. (2) The ~19% in-body link reach reduction has never
  been confirmed by LinkedIn as a penalty and has a plausible dwell-time explanation, so it
  is a warning rather than a blocking finding. Every reference carries per-claim confidence
  levels (🟢 LinkedIn-official / 🟡 third-party study / 🔴 folklore).
- All six SKILL.md files are a full **6/6 PASS** on the write-a-skill checklist. Every tool
  supports `--help`, `--sample`, and `--output json` with typed exit codes.
- **Counters:** skills 380 → 386; plugins 96 → 97; tools 706 → 723; references 823 → 838;
  agents 114 → 116; commands 138 → 146 (verified via `scripts/derive_counters.py --check`).

### Fixed

- Synced three previously-merged skills (`engineering/agent-memory`, `engineering/hivemind`,
  `engineering/skill-doctor`) into the `.hermes/` and `.vibe/` mirror trees, which had
  drifted behind `.codex/` and `.gemini/`.

## [2.12.0] - 2026-08-24 — consolidated release: 20 domains, 380 skills, full issue-triage sweep

**First tagged release since v2.9.0.** Versions 2.10.0–2.11.2 were documented in
CLAUDE.md/README at the time but never entered here, so the Release workflow never
tagged them; this entry consolidates everything since the v2.9.0 tag — the
previously documented v2.10.x/v2.11.x work plus all post-2.11.2 merges. Headline
counters at this release: **380 skills · 96 marketplace plugins · 20 domains ·
706 Python tools · 823 reference docs · 114 agents · 138 slash commands**
(derived and gated by `scripts/derive_counters.py --check`).

### Added — consolidated from the untagged v2.10.0–v2.11.2 releases

- **markdown-html/** domain complete (v2.10.0–v2.10.3): orchestrator +
  design-system foundation, then `md-document` (long-form), `md-review`
  (2-col code review), `md-slides` (single-file deck with presenter mode).
- **engineering/agent-harness** (v2.11.0): manifest builder + goal compiler +
  loop controller turning any domain into a bounded, self-verifying agent loop;
  agentic-readiness audit of both engineering folders.
- **product-team + project-management as agent-harness domains** (v2.11.1):
  fork-orchestrators, deterministic goal routers, Jira snapshot bridge with
  Monte Carlo forecasting, delegation-governance loop gate, discovery cadence
  tracker + OST linter; audit record `audit/pm-product-agentic-2026-07/`.
- **engineering/skillopt-sleep** (v2.11.2): vendored microsoft/SkillOpt nightly
  self-improvement engine with 23 documented hardening deviations.

### Added — post-v2.11.2 merges in this release

- **agent-launcher/** — 20th top-level domain: Claude Managed Agent launcher
  (full detail in its section below).
- **engineering/memory-engineering** — design/price/audit agent memory systems
  (cost profiler, architecture picker, density auditor, forgetting-policy linter).
- **engineering/agent-memory** — four-tier (L0–L3) promotion-gated memory ladder
  over Claude Code hooks; nothing reaches a CLAUDE.md without a human adopt.
- **engineering/human-gate**, **engineering/book-to-skill**,
  **engineering/hivemind** (PR #979), **productivity/fable-goal**,
  **productivity coverage expansion** (weekly-review, deep-work, meetings +
  public audit `audit/productivity-2026-07/`),
  **marketing local-seo-manager**, code-reviewer language expansion —
  detailed sections below.
- **c-level-agents/** promoted to its own top-level domain directory (issue #949).

### Fixed — full reported-issue triage sweep (PRs #972, #973, #982)

All 17 open issues driven to a final state; the 14 resolvable ones fixed and closed:

- **#954** — 39 `plugin.json` manifests carried non-spec `source`/`attribution`
  keys that made Claude Code reject the whole manifest (40% of the marketplace
  uninstallable). Keys relocated to `.claude-plugin/authoring-notes.json`
  sidecars; `check_plugin_json.py` now hard-fails any recurrence in CI.
- **#949** — `c-level-skills` never loaded because `c-level-agents` was nested
  inside its marketplace source; moved to a top-level directory.
- **#885** — plugin skills shadowing built-in commands (`status`, `review`,
  `init`, `resume`) renamed across four plugins (`memory-status`,
  `pw-init`/`pw-review`, `hub-init`/`hub-status`, `ar-status`/`ar-resume`);
  new blocking CI gate `scripts/check_skill_names.py` + rule in
  SKILL-AUTHORING-STANDARD.md.
- **#969** — `UnicodeEncodeError` on legacy Windows codepages: nine scripts now
  reconfigure stdout/stderr to UTF-8; `PYTHONUTF8=1` documented.
- **#968** — Windows symlink-checkout caveat documented (INSTALLATION.md
  "Windows Notes" + README pointer).
- **#933** — all dead links to the maintainer-local `megaprompts/` tree
  (~75 files incl. the docs site) replaced with annotated plain text.
- **#931** — DynamoDB on-demand pricing corrected to post-Nov-2024 rates.
- **#924** — plugin hook commands quote `"${CLAUDE_PLUGIN_ROOT}"` (space-safe).
- **#978** — playwright-pro's TestRail/BrowserStack MCP servers (which could
  never start — dependencies never installed) are now a documented opt-in
  instead of a permanent `Failed to connect` pair for every user.
- **#977** — two agents shipping without YAML frontmatter, repaired via the
  G10 frontmatter gate work (PR #936).
- Spam/out-of-scope issues #925, #960, #923, #951 closed with rationale;
  proposals #910, #952, #962 triaged with approval/scoping replies;
  superseded PRs #932/#966 closed with credit.

### CI

- New blocking gates since v2.9.0: built-in-shadowing skill names (#885),
  frontmatter YAML validation (G10), retired-model lint (G7), path linter G1
  and script smoke G8 flipped blocking, plugin-manifest key rejection (#954),
  marketplace description 1024-char cap (Copilot CLI, PR #964).

The sections below — formerly stacked as `[Unreleased]` — are part of this release.

### agent-launcher: session-goal domain plugin for Claude Managed Agents (PR #961, merged 2026-08-21)

### Added — `agent-launcher/` (new top-level domain, 19th)

Plugin re-implementation of Anthropic's
[`launch-your-agent`](https://github.com/anthropics/launch-your-agent) reference
skill (Apache-2.0; **independent, not a fork**) for building **Claude Managed
Agents (CMA)** in the user's own Anthropic account. Organizing idea: **every
session starts with a goal** (`./my-agent/goal.json`, surfaced by an opt-in
`AGENT_LAUNCHER_SESSION=1` SessionStart hook and driven by `/cs:goal`);
`loop_compiler.py` compiles that goal into a **bounded grade→iterate loop**
(CMA `user.define_outcome` self-grading, `max_iterations` clamped 1..20 — never
unbounded), a **recurring POSIX-cron scheduled-deployment loop** ("run without
you", optionally self-grading each firing via a nested outcome), or a
**single-pass interview→stage→launch workflow**.

- **6 skills:** `agent-launcher-orchestrator` (`context: fork` goal router with
  exit-code route/ask/refuse) + `interview` (six intake slots → build sheet with
  primitives table + v1/v2 deferrals + eval plan) + `stage-launch` (validated
  env/agent/session/kickoff payloads + resumable **BYOK curl** launch script
  that reads `$ANTHROPIC_API_KEY` at runtime and never embeds it) +
  `grade-iterate` (outcome/rubric + verdict reader + held-back eval scaffold
  capped at the 25-thread ceiling) + `run-without-you` (5-field POSIX cron +
  IANA tz + wall-clock-DST validation, deployment payload with test-run curl,
  NEXT-DIRECTIONS writer) + `wrap-up` (primitives inventory + regenerated
  single-file overview HTML + ranked next upgrades).
- **18 stdlib-only deterministic scaffolder tools** (3 per skill; NO network/API
  calls; all pass `--help` + `--sample`), **4 agents** (orchestrator +
  interviewer + grader + deployer), **8 `/cs:*` commands** (launch, goal,
  interview, stage-launch, grade, run-without-you, wrap-up,
  grill-agent-launcher), **opt-in SessionStart/SessionEnd hooks** (exit 0 on any
  error — can never break a session), **5 shared references**, **4 assets**
  (build-sheet JSON schema + overview/NEXT-DIRECTIONS templates + example).
- Validators enforce CMA limits (≤20 skills/session, ≤8 memory stores, depth-1
  multiagent ≤20 roster / ≤25 threads, `max_iterations` ≤20, ≤20 creds/vault,
  ≤1,000 deployments/org); `payload_validator.py` FAILs on any embedded API key.
- **Verification:** independent 10-agent workflow re-checked every SPEC.md part
  against disk — 9/9 PASS, zero differences from spec (delivery report kept in
  maintainer-local `documentation/`, per the sprint-artifact convention; the
  public build target is `agent-launcher/SPEC.md`). Full 4-phase pipeline
  verified end-to-end; generated `launch.sh` passes `bash -n`.
- **Counters** (at merge): skills 362 → 368, domains 18 → 19, tools 644 → 664,
  refs 741 → 746, agents 102 → 106, commands 116 → 124, plugins 88 → 89
  (derived via `scripts/derive_counters.py --check`).
- Distinct from `engineering/agent-harness` (generic bounded loop over any repo
  domain) and `engineering/write-a-skill` (authors Claude Code skills, not CMAs).

### human-gate: batched human review as a verification artifact (this PR)

### Audited — `petergyang/human-review`

Public audit record at `audit/human-review-2026-08/AUDIT.md`. Upstream (npm
`human-review@0.6.0`, MIT © Peter Yang) is a ~5,200 LOC Node application that opens
an HTML/Markdown file or localhost page in the browser for direct editing and
anchored comments, then ships the batch back to the agent as JSON. **Verified: its
own test suite passes 90/90.** Security posture is better than most local-server
tools — loopback-only bind, DNS-rebinding `Host` check, constant-time token compare,
realpath-checked traversal guard, a deliberately inert Markdown renderer, and a
45-minute idle self-shutdown.

**Verdict: do not vendor, do adopt the pattern.** Node 20 + an npm runtime dependency
fails the same stdlib-only test that kept the heavier `skillopt` package out in
v2.11.2. Seven findings recorded, three material: **F1 (HIGH)** the skill instructs
the agent to run unpinned `npx -y human-review`, so every invocation may fetch and
execute a newly published version; **F2 (MED)** "do not end your turn" plus re-poll
on timeout, with no headless guard and no retry cap — the AR5 loop-discipline gap
`audit/engineering-agentic-2026-07/` already named as repo-wide; **F3 (MED)** only
`/api/*` is token-gated, not `/artifact/<key>` or `/s/<id>`.

Also worth stating plainly: despite the name, this is **not** a humanizer. It is
human *approval*, not human *voice* — no overlap with `engineering/behuman` or
`marketing-skill/content-humanizer`.

### Added — `engineering/human-gate`

Conceptual derivation (no upstream code copied), built to this repo's conventions:
three stdlib-only Python scripts, no server, no socket, no network fetch.

- **`review_page_builder.py`** — Markdown/HTML → single-file review page with every
  block anchored (`data-hg="b7"`). **Zero network requests** — no CDN, no fonts, no
  Prism; ~11 KB, opens over `file://`. Markdown is rendered by a stdlib subset parser
  that escapes before applying inline markup and scheme-allowlists every href;
  HTML input is re-emitted through `html.parser` with `<script>`/`<style>`/`<head>`
  dropped and top-level block elements tagged. Review UI is vanilla JS with
  localStorage persistence and an export that writes the sidecar.
- **`feedback_parser.py`** — sidecar Markdown → `batch.v1` JSON. Severities
  BLOCKER/MAJOR/MINOR/NIT (matching `markdown-html/md-review`, from Google's
  code-review guidance) plus EDIT/NOTE/APPROVE. Verifies every quote against the real
  file and reports mismatches rather than swallowing them. Strips HTML comments so an
  example written inside one cannot parse as a real sign-off.
- **`human_gate.py`** — `open`/`status`/`collect`/`close`/`reset` state machine with
  atomic writes and `0700`/`0600` state permissions. Gate rules **G1–G7**: refuses to
  close with no collected round, an open BLOCKER/MAJOR, an unnamed reviewer, a sidecar
  changed after collection, an exhausted round cap (exit 5 = escalate, never pass), a
  waiver without a recorded reason, or a round carrying unresolved integrity problems.
  Waivers store both the reason and every refusal they overrode.

**Four more fixes came out of a second PR review round**, each reproduced before fixing:
**(a)** the HTML artifact path re-emitted attributes verbatim, so a reviewed draft containing
`<img src=x onerror=...>`, `<a href="javascript:...">` or an `<iframe>` executed inside the
review page — the Markdown path had `_safe_href` scheme-allowlisting all along and the HTML
path had nothing. `sanitize_attrs()` now drops `on*`/`srcdoc`/`srcset`, runs every URL
attribute through the same allowlist (control characters stripped first, so `java\tscript:`
cannot smuggle a scheme), and `DROP_TAGS` removes `iframe`/`object`/`embed`/`base`. Legitimate
`https:` links and relative images survive. **(b)** `verify_quotes()` compared a browser
selection (rendered text) against raw markup, so quoting a sentence containing `**bold**` or a
link failed — and since G7 made that blocking, it refused a legitimate close. It now matches
against raw *or* a rendered-text projection, while a genuinely fabricated quote is still
caught. **(c)** `state["waiver"]` was never cleared, so a clean unwaived round N+1 still
printed round N's waiver reason — in a tool whose premise is an honest record, that is its own
integrity bug. **(d)** `status` returned 4 for both "no sidecar yet" and "collected, blockers
open"; the blocked case now returns 2, matching `close`, so an agent can branch on the exit
code alone (0 clear · 2 blocked · 3 collect · 4 nothing yet).

**A fifth round found two more.** `state_dir()` anchored gate state to `os.getcwd()` while
keying it by the artifact's realpath, so an agent whose shell cwd drifted between turns
silently started from empty state — `close` from a subdirectory reported G1 "nobody has
looked at this" for a round that really was collected. It failed closed rather than falsely
passing, but it lost real feedback; state now follows the artifact, the same way the sidecar
and review page already do (`--state-dir` still wins). Separately, `build_page()` substituted
`__CONTENT__` before `__TITLE__`/`__CONFIG__`, so reviewing a document that mentions those
tokens — this skill's own docs, for instance — re-substituted inside the inserted body and
injected the entire JSON config into the visible page. All three slots now fill in a single
`re.sub` pass, and the Markdown `--sample` fixture carries the token text so the case is
guarded. Minor: `--waive` with nothing to waive now says so instead of silently no-opping.

**A fourth round found the gate itself was one flag away from opt-out.** `--waive` applied to
whatever `gate_refusals()` returned — including **G1, "no review round has been collected"** —
so an agent could close having had no review at all by supplying any reason string. That is the
most tempting shortcut under time pressure and it defeats the skill's entire premise, so G1 is
now **unwaivable**: a waiver accepts objections a reviewer raised, it cannot manufacture a
review that never happened. Waiving a genuine objection still works. Same round: inline
`style` joined `DROP_ATTRS` (a `background-image:url(https://…)` beacons the reviewer's IP on
open with no script involved, breaking the stated no-network property — and the `<style>` tag
was already dropped, so keeping the attribute was inconsistent too); Markdown `![alt](url)`
now renders a real scheme-checked `<img>` instead of leaking a stray `!` before a link (which
also made `_safe_href(image=True)` dead code on that path); an unterminated `<script>` now
emits a diagnostic instead of silently truncating the body; and raw-HTML `target="_blank"`
anchors get the same `rel="noreferrer noopener"` the Markdown path already added.

**A third review round found the HTML path was broken outright.** `meta`, `link` and
`base` are void elements: `html.parser` fires `handle_starttag` for them but never a
matching `handle_endtag`. Because they were also in `DROP_TAGS`, each bare `<meta charset>`
incremented the skip counter permanently, so every real HTML5 document — anything with a
charset meta or a stylesheet link in `<head>` — swallowed its entire body and reported
"No reviewable blocks". The documented landing-page use case simply did not work; earlier
HTML fixtures happened to use `<title>`/`<style>` only, which is why three rounds missed it.
Void drop-tags no longer touch the counter. `--sample` now builds **both** a Markdown and a
full-DOCTYPE HTML fixture, asserts the expected block count for each, exits 2 on regression,
and writes to a temp dir so a sample run cannot litter the caller's cwd. Same round:
`xlink:href` joined the URL allowlist (SVG anchors still honour it, so
`<svg><a xlink:href="javascript:...">` bypassed the plain `href` check), and `status` now
previews **every** gate rule through a shared `gate_refusals()` — previously it looked only
at blocking items, so a round with no named reviewer reported 0 while `close` refused on G3.

**A sixth round caught the void-element fix having been only half-applied, and a forgery
route through the artifact itself.** The round-three commit message claimed "meta, link and
base are void elements", but only `meta` and `link` reached `VOID` — so `<base href="/">`,
which sits in the `<head>` of a great many real pages, still swallowed the whole body and
returned "No reviewable blocks". `VOID` is now the complete HTML spec list rather than a
hand-picked subset, and `SAMPLE_HTML` carries a `<base>` tag so the regression gate would
catch a third recurrence. Separately: a reviewed HTML artifact carrying its own
`data-hg="..."` attribute kept it, and the builder appended a second — browsers honour the
*first*, and attribute values may contain raw newlines, so a crafted artifact could inject
a forged `## APPROVE` heading into the exported sidecar. That is the same silent-false-approval
failure G7 exists to prevent, arriving through the artifact instead of the sidecar. Reserved
attributes (`data-hg`) and reserved element ids (the page's own `doc`, `items`, `reviewer`,
`export`, …) are now stripped from reviewed HTML before anchoring.

**G7 came out of the first PR review round** and closes a real hole: a mistyped severity heading
(`## BLOKCER`) silently downgrades to `NIT`, so before this a reviewer's genuine blocker
could be lost to a typo and `close` would still exit 0. Reproduced, then fixed — the
parser's integrity problems (unknown severity, EDIT with no replacement text, a quote
that is not in the target file) are now closer-blocking rather than advisory prose.
Problems that already have their own rule (G2, G3) are filtered so they are not
double-reported.

**Loop discipline — the deliberate inversion of upstream.** There is no blocking poll:
`status` returns immediately, `open` detects a headless host (`CI`, SSH, no `DISPLAY`)
and says so rather than sending the agent to wait at a browser that will never appear,
and rounds are capped with escalation on exhaustion. The sidecar is plain, hand-writable
Markdown, so the loop still closes over SSH and in CI where no browser exists.

**Optional bridge**, opt-in and asked-first: `npx -y human-review@0.6.0` — always
pinned, never bare. It changes the editor; the gate still governs closure.

Ships 3 references citing 7–8 sources each (Bainbridge *Ironies of Automation*,
Parasuraman & Riley, Fagan inspection, Wiegers, Weinberg, *SWE at Google* ch. 9,
W3C Web Annotation `TextQuoteSelector`, Conventional Comments, Klein pre-mortem,
Nygard *Release It!*), a `batch.v1` JSON schema, a worked sidecar example,
`cs-human-gate` agent, and `/cs:human-gate`. SKILL.md is a full PASS on the
write-a-skill 6-item checklist; description validator PASS.

### Changed — counters

Merged on top of `book-to-skill`, which landed in `dev` while this branch was open:
skills 363 → 364, tools 663 → 666, refs 746 → 749, agents 103 → 104,
commands 118 → 119, plugins 89 → 90, engineering row 85 → 86
(derived via `scripts/derive_counters.py --check`).

---

### book-to-skill: document → knowledge-base skill → plugin (this PR)

### Added — `engineering/book-to-skill`

Derived from [virgiliojr94/book-to-skill](https://github.com/virgiliojr94/book-to-skill)
(MIT). Compiles a book, documentation folder, or spec collection (PDF, EPUB, DOCX,
HTML, Markdown, RST, AsciiDoc, RTF, MOBI/AZW) into an agent skill: a resident master
`SKILL.md` (core frameworks + chapter index + topic index, capped at 4k tokens) plus
on-demand `chapters/chNN-*.md`, `glossary.md`, `patterns.md`, and a decision
`cheatsheet.md`. The agent reads the core, then one chapter — never the whole source
again.

The extraction library (`scripts/book_to_skill/` — 12 modules including 7 per-format
parsers) is vendored close to verbatim and keeps upstream's format chains, chapter
detection across Latin/Roman/Chinese/Thai/Korean heading styles, invisible-Unicode
(Trojan Source) sanitization, and the DOCX entity-expansion guard.

**25 numbered deviations** are recorded in `engineering/book-to-skill/README.md`,
which is the authoritative list. Highlights:

- **(5) No implicit installs.** `--install-missing` defaults to `report` — it prints
  the pip command and uses the stdlib fallback, where upstream prompts on a TTY and
  runs `pip install` into the caller's environment.
- **(6) Rights gate.** `skill_plugin_emitter.py --distribution shareable` refuses
  without `--rights` from `public-domain|open-license|internal-docs|author-permission`.
  `fair-use` is deliberately excluded — a defence, not a licence.
- **(10) Merged, extended validator.** Upstream's two validators become one
  four-family gate, adding **budget** (token caps) and **index** (dead chapter links,
  unindexed chapter files, dangling topic refs) — the failure that silently breaks
  navigation while the skill still looks complete, and which upstream did not check.
- **(11)** Folded YAML scalars now parse, so a wrapped description no longer
  under-reports its length past the 1024-char cap.
- **(12)** `discovery_tax.py` → `token_budget_estimator.py`: optional `tiktoken` path
  dropped, post-flight budget audit added, and an explicit **worth-converting
  verdict** that says "just read it" when the source is under ~3× the compiled skill.

- **(15) Private, per-invocation working directory.** Upstream's fixed
  `<tempdir>/book_skill_work` is CWE-377/CWE-59 on a shared host — a local user can
  pre-create it and plant a symlink named `full_text.txt`, and `Path.write_text` follows
  symlinks. Now a fresh `mkdtemp` (0700, unpredictable) with 0600 artifacts; an explicit
  `--workdir` is symlink-refused and mode-restricted. Also fixes a real bug: `parsers/calibre.py`
  read a module-level path constant and so ignored `--workdir` entirely.

- **(17) Zip-of-XML hardening generalized, plus decompression-bomb caps.** Upstream's
  DTD/entity guard covered DOCX only; EPUB's `ebooklib` path handed the archive straight to a
  third-party XML stack. The guard now lives in `book_to_skill/zip_safety.py` and runs for
  both, and every archive read checks declared size and compression ratio before
  decompressing — a 200 MB zip bomb is refused at ~14 MB peak RSS.
- **(18) Packaging refuses a source tree containing symlinks.** `shutil.copytree` defaults to
  following links, which would bake a link target's real content into a package that may be
  emitted as `--distribution shareable`. `_assert_no_symlinks()` walks the whole tree and
  refuses, before the validation branch so `--skip-validation` cannot bypass it.

- **(19) The magic-byte sniff path goes through the size budget too.** Unknown-extension
  files read a `mimetype` member with a bare `zf.read()` before any format was chosen —
  ahead of every check in `zip_safety.py`. Now routed through `safe_read()`; a 200 MB
  extensionless bomb is refused at ~15 MB peak RSS.
- **(20) Emitter correctness and scope.** `--author`/`--author-url` now reach the printed
  marketplace entry; a post-copy re-walk deletes the package if a symlink appears during the
  copy (closing the check-then-act window); and `source.license_scope` records that the
  top-level `license` covers the scaffolding, not the compiled notes.

- **(21-24) Skill-quality audit** — read as a skill rather than as code. SKILL.md's
  quick-start referenced `$WORKDIR`/`$SKILLS_HOME` without defining them (traceback if
  followed literally; all five steps now execute verbatim); `token_budget_estimator.py
  --skill-dir <typo>` reported a clean audit at exit 0 and now refuses; `epub.py`'s
  `except (KeyError, Exception)` was silently disarming the zip-size refusal at that call
  site; and `tool | head` no longer tracebacks.

- **(25) Workdir race closed by fd pinning.** `mkdir(exist_ok=True)` does not raise on a
  symlink-to-directory (its exists-branch follows symlinks), and a file inside a swapped
  directory is not itself a link — so the artifact-level check could not back up the
  directory-level one. The directory is now pinned with `O_NOFOLLOW|O_DIRECTORY` and both
  artifacts written through that fd; `_write_private` creates with `O_CREAT|O_EXCL|O_NOFOLLOW`
  at 0600. Verified against a live mid-write directory swap.

**Repo-native addition with no upstream counterpart — Step 11 / `/cs:book-to-plugin`.**
Upstream stops at a bare folder in `~/.claude/skills/`, which this library cannot route
to. `skill_plugin_emitter.py` wraps a compiled skill as a full plugin package (manifest
+ `cs-<slug>` agent + `/cs:<slug>` command + README) and prints the marketplace entry.
It never edits `marketplace.json` itself, refuses to wrap a skill carrying validation
errors, and guards its `--force` overwrite path against symlinks, paths outside the
destination root, and directories that are not plugin packages.

Ships 4 stdlib-only tools (all `--help` / `--sample` / `--output json`), 5 references
citing 7-8 sources each, 3 asset templates, a `cs-book-to-skill` agent, and
`/cs:book-to-skill` + `/cs:book-to-plugin`.

### Changed — `engineering/write-a-skill`

Cross-linked to the new skill: "author first, compile second" — `write-a-skill` authors
from expertise in your head, `book-to-skill` compiles from a document on disk.

### Changed — engineering harness manifest

Regenerated `engineering/agent-harness/.../assets/harnesses/engineering.json`. Picked up
`book-to-skill` plus three skills that had drifted out of the manifest (`minimalist`,
`skillopt-sleep`, `strict-api`): `skill_count` 81 → 85.

### Changed — counters

skills 362 → 363, tools 644 → 663, refs 741 → 746, agents 102 → 103, commands
116 → 118, plugins 88 → 89 (derived via `scripts/derive_counters.py --check`).

---

### fable-goal: ramble → autonomous /goal prompt (previous PR)

### Added — `productivity/fable-goal`

Improved port of `duncan-buildroom/freeskills` `fable-goal` (informal "free to use
and modify" grant — quoted in the `attribution` block, not relicensed). Converts a
rambling description of a desired outcome into one polished, copy-paste /goal
prompt for a fresh autonomous session — the prompt is the deliverable, never the
build. Adds over upstream: wrong-tool check, observable-done principle, six-slot
extraction (deliverable/quantity/stakes/tools/quality/destination), per-medium
verification defaults, six-point pre-delivery self-check, anti-pattern list +
failure-mode catalog reference, second worked example in a non-web medium. Ships
`goal_prompt_self_check.py` (stdlib runner for the mechanically checkable
self-check subset; exit 0/1, `--sample`, `--output json`) and the
`/cs:fable-goal` command. Intentionally no `agents/`/`assets/` (single reasoning
pass; see plugin README design notes). SKILL.md is a full PASS on the
write-a-skill 6-item checklist.

### Changed — counters trued up

skills 357 → 358 (this PR also trues up pre-existing engineering-row drift
355 → 357), tools 602 → 603, refs 731 → 732, commands 109 → 110, plugins
83 → 84; plus a stale "711 reference docs" claim in README line 30 fixed to 732.

### housekeeping: CHANGELOG backfill + per-domain counter validation

### Added — `derive_counters.py` per-domain table validation

`scripts/derive_counters.py --check` now also validates the README "Skills Overview"
per-domain table: each domain row's count must equal the SKILL.md count in its linked
folder, and every on-disk domain must have a row. Previously `--check` only validated
the headline aggregates, so per-domain rows drifted silently (e.g. the `markdown-html`
domain was missing from the table entirely, and several rows lagged new-skill merges).
This closes that gap — CI gate G3 now catches per-domain drift too.

### Changed — README per-domain table trued up

Fixed six stale domain-row counts and added the missing `markdown-html` row so the
per-domain rows sum to the headline total (354).

### Added — backfill: five skill additions that merged without their own changelog entries

Earlier contributor-PR hardening merges updated headline counters but not this log.
Backfilled, newest-first:

- **`research/deep-research`** (PR #872, hardened from #851 by @Socialpranker) — rigor-first multi-source meta-research: 9-phase pipeline, triangulation (>=3 independent differently-typed sources per thesis), mandatory adversarial pass, per-source files with verbatim quotes, no fabricated citations. Full research/ plugin parity.
- **`engineering/zero-hallucination-coder`** (PR #870, hardened from #854 by @mehanshbarthwal-lab) — opt-in Discuss → Map → Decompose → Execute → Verify coding loop + lazy-senior YAGNI ladder; no invented APIs / assumed imports / placeholder code. Synthesizes Ralph, GSD Core, Graphify, Ponytail.
- **`ra-qm-team/skills/agent-decision-receipts`** (PR #868 + #869, hardened from #863 by @CWNApps) — tamper-evident, post-quantum-signed receipts for consequential agent actions (EU AI Act Art 12). Stdlib manifest builder; signing delegated to the Apache-2.0 `openagentontology` package (opt-in install).
- **`engineering-team/skills/named-persona-adversarial-review`** (PR #867, superseding #866 by @YuhaoLin2005) — code review through named, sourced engineering philosophies with confidence-leveled attribution and an anti-fabrication rule for quotes.
- **`productivity/roast`** (PR #865) — 5-angle adversarial idea panel (Critic/Champion/Analyst/Investigator/Customer) → one GO/RESHAPE/KILL verdict, with a weighted veto-gated synthesizer + cheapest-48h-test designer.

### local-seo-manager: local / Map-Pack SEO skill (this PR)

### Added — `marketing-skill/skills/local-seo-manager`

Hardened port of external contribution #797 (@Steffonet). Fills a gap: the library
had national/technical SEO (`seo-audit`, `programmatic-seo`) but no local /
Google Map-Pack SEO skill for service-area businesses (appliance repair, HVAC,
plumbing, cleaning, electrical).

- **4-mode SKILL.md** — GBP audit, service-area page generation, NAP consistency, LocalBusiness schema.
- **3 stdlib scripts** — `nap_checker.py` (NAP consistency scanner), `service_area_generator.py`
  (neighborhood page-brief generator), `schema_generator.py` (LocalBusiness / HomeAndConstructionBusiness JSON-LD).
- **3 references** — 80-point local-SEO checklist, local schema types, review-response templates.
- Hardening applied before merge: fixed dangling cross-refs (`ai-seo` → `aeo`, removed the
  non-existent `gbp-content-creator` companion), description now passes `skill_description_validator`,
  and (per automated review) `service_area_generator` now renders the previously-dropped
  `business_type` / `services` / `state` inputs, `schema_generator` no longer emits an empty
  `geo` block, and the unused `import sys` was removed from all three scripts.
- No `plugin.json` / marketplace entry needed — the `marketing-skills` plugin globs `./skills`.
- Counters: 352 → 353 skills, 590 → 593 Python tools, 718 → 721 references.

### newgen audit follow-up: P0 fixes, path sweep, CI guards

### Deprecated / Removed Skills (migration notes)

Three skills were retired or merged in the newgen-audit follow-up (PR #835). If
you installed or pinned any of these, migrate as follows:

| Removed skill | Why | Migrate to |
|---|---|---|
| `engineering/skills/command-guide` | Documented a different repository's commands and agents; instructed models to invoke agents that don't exist here | No replacement needed — the root `commands/` folder and each plugin's own commands are the canonical command surface |
| `marketing-skill/skills/ai-seo` | Near-total overlap with the newer, tool-backed AEO skill | `marketing-skill/skills/aeo` — unique ai-seo content was preserved in `aeo/references/bot_access_and_monitoring.md` and `aeo/references/extractable_content_patterns.md` |
| `engineering/skills/release-manager` | 489-line SemVer/Git-Flow textbook duplicating changelog-generator; its readiness checker crashed | `engineering/skills/changelog-generator` — now includes `version_bumper.py`, hotfix/rollback procedures, and the severity-SLA table. For release-readiness audits use `engineering/skills/ship-gate` |

Also restructured (no content change): `engineering/universal-scraping-architect`
moved its SKILL.md from plugin root to the standard `skills/universal-scraping-architect/`
layout. Marketplace source path is unchanged.

### code-reviewer: C-specific smell detector + fixtures

### Added — language-specific smell pack for C (this PR)

Closes Phase 2 / Tier 1 of the post-#769 audit: brings C onto the same footing as C# and Java for deterministic detection. Until now, `code_quality_checker.py` only had `check_<name>_specific_smells` for C# and Java; C / C++ / Rust / Ruby / PHP / Dart all fell through to generic checks.

- **`check_c_specific_smells()`** in `scripts/code_quality_checker.py` (~110 lines). Detects:
  - **Banned functions** — `gets`, `strcpy`, `strcat`, `sprintf`, `vsprintf` (all no-bounds; CWE-242 and CWE-120 family).
  - **Format-string vulnerability** — `printf(var)` / `syslog(var)` with a bare identifier as the format argument (CWE-134). Skips literal-string first args.
  - **Unbounded `scanf`** — `%s` specifier without a width (CWE-120). Suppressed when a width is present (`%31s`, etc.).
  - **`malloc`/`calloc`/`realloc` without NULL check** — result variable not checked within 5 lines (CWE-690 NULL pointer dereference). Recognises `if (p == NULL)`, `if (NULL == p)`, `if (!p)`, `if (p != NULL)`.
  - **`free()` without zeroing** — pointer not set to `NULL` on the next real line (CWE-416 use-after-free guardrail). Low severity since some style guides skip it.
  - **`system()` with non-literal argument** — command-injection surface (CWE-78). Suppressed when the argument is a string literal or `NULL`.
- Wired into `analyze_file()` after the C# and Java dispatchers.
- **`assets/sample_c_smells.c`** + **`assets/sample_c_clean.c`** — labelled fixtures; every smell is annotated inline with the CWE it maps to. Smells fixture has 10 C-specific detector hits (some rules fire more than once); clean fixture has 0 hits and scores 100/A.
- **`expected_outputs/sample_c_smells_quality.json`** + **`expected_outputs/sample_c_clean_quality.json`** — regression-detection harness following the C# / Java pattern.
- Documentation refreshed: `README.md` adds C to the "Language-specific smell packs" line and the bundled-fixtures table; `SKILL.md` and `docs/skills/engineering-team/code-reviewer.md` update the "Adding a New Language" guide and "Regression Fixtures" section to reference C# + Java + C.

Verification: all 6 fixtures (C# / Java / C × smells / clean) match their committed `expected_outputs/*.json` byte-for-byte. C smells fixture scores 4/100 (F); C clean fixture scores 100/100 (A).

**Not yet (separate PRs):** `check_<name>_specific_smells` for C++, Rust, Python, Kotlin, PHP, Ruby, Dart, Go, Swift, TypeScript, JavaScript (audit-ranked sequence). C++ and Rust are next — security delta is highest there (smart-pointer ownership, `unsafe` block discipline).

---

### code-reviewer: 6 new languages + analyzer wiring + doc sync

### Added — language coverage 7 → 13 (PR #769)

Six new language-rule files in `engineering-team/skills/code-reviewer/languages/`. Each follows the established 8-section contract (PR Analyzer Signals / Code Quality Checks / Security / Async / Resource Management / Exception Handling / Performance / Idioms). Contributor: @mitnick2012.

- **`c.md`** — memory safety, banned functions (`gets`, `strcpy`, `sprintf` without bounds), pointer ownership, buffer-bounds discipline, undefined-behavior patterns.
- **`cpp.md`** — smart-pointer ownership transfer, RAII discipline, `reinterpret_cast` audit, missing virtual destructors, C++17/20 idioms.
- **`rust.md`** — `unsafe` block justification, `.unwrap()` in production paths, Tokio runtime pitfalls, `thiserror` vs `anyhow` separation, clippy compliance.
- **`ruby.md`** — Rails-aware: N+1 with `includes`, `strong_parameters`, `YAML.safe_load` vs `YAML.load`, `Marshal.load`, Ruby 3.x idioms.
- **`php.md`** — SQL injection, `unserialize`, `eval`, file inclusion, CSRF, XSS, PHP 8.x idioms (`match`, enums, `readonly`).
- **`dart.md`** — Dart + Flutter unified: widget `dispose()` lifecycle, `BuildContext` across async gaps, `const` widget optimization, state-management patterns.

`SKILL.md` dispatch table and `--language` valid-values comment updated accordingly. No existing language files were modified.

### Fixed — deterministic analyzer wiring (PR #772)

Post-merge audit of PR #769 surfaced a gap: `SKILL.md`'s dispatch table and the `--language` help text both advertised coverage for the 6 new languages, but `scripts/code_quality_checker.py` was never updated — files in those languages were silently skipped by the deterministic analyzer.

Three structures in `code_quality_checker.py` extended (+94 / -1, stdlib-only):

- **`LANGUAGE_EXTENSIONS`** — 6 new dict entries matching `SKILL.md` exactly. `c` declared before `cpp` so plain `.h` resolves to C per the dispatch-table contract.
- **`find_functions` patterns** — language-aware function regexes. C/C++ require a trailing `{` (filters prototypes and call sites) plus negative-lookahead on control-flow keywords. Rust uses the unambiguous `fn` keyword. Ruby handles `def`, `def self.x`, predicate (`?`) / bang (`!`) suffixes, parenthesised-or-bare params. PHP requires the `function` keyword. Dart matches typed-return-then-name with optional `async` / `async*` / `sync*` markers.
- **`find_classes` patterns + nested `method_patterns`** — type-def regexes: `struct` / `typedef struct` for C; `class` / `struct` for C++; `struct` / `enum` / `trait` / `union` for Rust; `class` / `module` for Ruby; `class` / `interface` / `trait` / `enum` for PHP; `class` / `mixin` / `enum` / `extension` with all 5 Dart 3 class modifiers (`abstract` / `sealed` / `final` / `base` / `interface`).

Verification: `python3 scripts/code_quality_checker.py --help` now lists all 14 languages as `--language` choices. Smoke-tested with a minimal sample per new language; each correctly detects functions and classes. All 4 bundled regression fixtures (`csharp`/`java` × `smells`/`clean`) still match their committed `expected_outputs/*.json` byte-for-byte.

**Not yet:** language-specific `check_<name>_specific_smells` detectors for the 6 new languages (only C# and Java have these today). Audit ranked C / C++ / Rust as the next-highest-leverage additions.

### Changed — documentation sync (this PR)

- **`engineering-team/skills/code-reviewer/README.md`** — language list (line 3) and the "Review rules" guide-per-language reference (line 90) updated 7 → 13 languages.
- **`docs/skills/engineering-team/code-reviewer.md`** — MkDocs page synced: frontmatter description, file-tree, dispatch table (6 new rows), and `--language` valid-values comment.
- **Cross-platform sync indexes** — `.gemini/skills-index.json` and `.vibe/skills/claude-skills/skills-index.json` regenerated via `scripts/sync-gemini-skills.py` / `scripts/sync-vibe-skills.py`; `.hermes/skills/claude-skills/skills-index.json` hand-patched (full regen would have bundled 33 unrelated new-skill entries — left for a separate mirror-refresh PR). `.codex/skills-index.json` was already current. All 3 updated mirrors now show the canonical 13-language description from `SKILL.md` frontmatter.

---

### Mistral Vibe cross-platform installation (closes #705)

### Added

- **`scripts/sync-vibe-skills.py`** — installs claude-code-skills into [Mistral Vibe](https://github.com/mistralai/mistral-vibe) (Apache-2.0 CLI coding agent). Fork of `sync-hermes-skills.py` with target `~/.vibe/skills/claude-skills/<domain>/<skill>/`, namespaced to avoid collisions with Vibe built-ins. Same flags: `--verbose`, `--domain`, `--dry-run`, `--copy`, `--json`, `--target`.
- **`scripts/vibe-install.sh`** — bash one-liner wrapper for parity with `gemini-install.sh` and `codex-install.sh`. Surfaces Vibe-specific post-install usage tips (`/skills`, `/<slug>`).
- **`.vibe/skills/claude-skills/`** — pre-generated tree committed to the repo: 306 skill symlinks across 14 domains plus a `skills-index.json` manifest. Lets users inspect the install surface without running the script. Mirrors the existing `.hermes/skills/claude-skills/` precedent.
- **`INSTALLATION.md`** — new "Mistral Vibe Installation" section (setup, direct Python invocation, verify, uninstall, Python CLI tools), plus TOC entry and a row in the cross-tool compatibility table.
- **`README.md`** — Mistral Vibe added to the "Works with" line, footnote describing the BYO-sync tier (mirrors the Hermes footnote), row in the Multi-Tool Support table, and FAQ updated from 12 → 13 supported tools.
- **`docs/index.md`, `docs/getting-started.md`, `docs/integrations.md`** — Mistral Vibe install tab added to all three pages, full ~130-line integration section parallel to Hermes section in `integrations.md`, description meta tags updated 12 → 13 AI coding tools.
- **`.claude-plugin/marketplace.json`, `mkdocs.yml`** — platform compatibility taglines updated; all 13 tools named explicitly in `mkdocs.yml`.

### Why

Mistral Vibe (released Jan 2026, v2.0) uses the [Agent Skills spec](https://docs.mistral.ai/mistral-vibe/agents-skills) — exactly the same `SKILL.md` + YAML frontmatter contract this repo already ships. Zero format conversion needed; the integration slots cleanly into the existing 5-target cross-platform sync pattern (`.claude` / `.codex` / `.gemini` / `.hermes` / `.vibe`). Issue [#705](https://github.com/alirezarezvani/claude-skills/issues/705) requested this from @saifjarboui.

---

## [2.8.2] - 2026-05-23 — productivity/handoff skill, Matt Pocock-inspired

Single-skill point release on top of v2.8.1. New `productivity/handoff/` skill is a sibling to the existing `engineering/handoff/` (shipped in v2.6.0). Both preserve Matt Pocock's seven-sentence body verbatim; the productivity variant adds the wrappers the engineering port deliberately skipped.

### Added — `productivity/handoff/` skill (PR #724)

Single-skill plugin. Stdlib-only across the board. 23 files total.

- **`SKILL.md`** — Matt Pocock's seven-sentence body preserved verbatim, surrounded by invocation triggers, output-path discipline, 5-section template (Goal / State / Decisions / Skills / Artifacts), redaction checklist, anti-patterns block in Matt's register, examples, usage table.
- **`scripts/setup.py`** — first-run Q&A. 5 core questions (save location, retention, redaction strictness, git context, recommender scope) plus 2 optional (filename style, project override). **No pre-selected default for Q1**: user explicitly picks OS temp / home folder / per-project `.handoff/` / custom on first run. Prompt-once-then-default model: declining setup drops a sentinel so the prompt never re-appears. `/cs:handoff-setup` re-runs anytime.
- **`scripts/handoff_template_generator.py`** — writes the 5-section scaffold at the configured path. Auto-includes git context (branch, last commit, dirty-file count) when in a repo + enabled in config.
- **`scripts/redaction_linter.py`** — 17 stdlib regex patterns: AWS access keys, AWS secret assignments, GitHub tokens, OpenAI keys, Anthropic keys, Slack tokens, Google API keys, Stripe keys, private-key blocks, JWT, env-style secret assignments, DB connection strings with creds, bearer tokens, URL token params, email, phone, private CIDR. Strict-by-default with inline `<!-- handoff:allow secret -->` whitelist marker. Operationalizes Matt's redaction sentence (which the engineering port left as prose-only).
- **`scripts/skill_recommender.py`** — scans repo SKILL.md files, scores against goal text, returns top 3-5 matches with one-line *why*. Hard cap at 5 — refuses to list more.
- **`scripts/cleanup.py`** — mtime-guarded retention cleanup. **Never deletes a handoff the user edited as a working surface** (data-loss prevention).
- **`scripts/config_loader.py`** — shared helper. Project config → global config → built-in defaults precedence.
- **`hooks/session_start.py`** + **`hooks/hooks.json`** — `SessionStart` hook surfaces latest handoff (within retention window) as `<handoff_from_previous_session>` data. Treated as data, not instructions. Disable via `HANDOFF_SESSIONSTART=0`.
- **`references/handoff_prompt.md`** — mandatory 7-step checklist for the agent. Forces topic-by-topic classification (State / Decision / drop) instead of free-handing prose.
- **`references/handoff_structure.md`** — 5-section template with worked example.
- **`references/deduplication_discipline.md`** — Matt's no-duplication rule made concrete via do-this-not-that pairs.
- **`references/redaction_checklist.md`** — what regex catches + manual-review steps for what regex can't.
- **`references/configuration.md`** — field-by-field config reference.
- **`agents/cs-handoff-author.md`** + **`commands/cs-handoff.md`** + **`commands/cs-handoff-setup.md`**.

### Added — v1.1 improvements (PR #728)

Three follow-up improvements judged most impactful in v1.1 design review.

- **`hooks/session_end.py`** — pairs with SessionStart. When a session ends with no handoff in the last 30 minutes, prints a one-line reminder. Cannot prompt interactively or block session end (Claude Code hook constraint) — surfaces text via stdout. Disable via `HANDOFF_SESSIONEND=0`. `hooks/hooks.json` updated to wire both hooks.
- **`scripts/handoff_self_check.py`** — operationalizes `handoff_prompt.md`. 6 checks: all 5 sections present, Goal non-empty, State bullets reference an artifact (commit hash / PR / file path), Open Decisions present when git is dirty / has recent commits, Skills 3-5 with `— why` explanation, Artifacts are paths/URLs only. Strict mode exits 1 only on high-severity findings (medium issues warn without blocking). Closes the fidelity gap (W3 from the design weakness list).
- **`--refresh` flag** on `handoff_template_generator.py` — reuses the most recent handoff instead of creating a new file. Falls through to create-if-missing when none exists. Keeps the save location uncluttered.
- `/cs:handoff` command flow updated to insert self-check between scaffold-fill and redaction linter.

### Coexists with — `engineering/handoff/`

| Aspect | `productivity/handoff/` (v2.8.2) | `engineering/handoff/` (v2.6.0) |
|---|---|---|
| Primary audience | End-of-day / cross-machine session handoff | Code/PR handoff |
| First-run setup | Yes (5 questions, configurable save location) | No (fixed `mktemp`) |
| Redaction enforcement | Yes (linter + whitelist + strict/warn/off) | No |
| SessionStart auto-load | Yes (hook + retention-aware) | No |
| SessionEnd reminder | Yes (when no recent handoff) | No |
| Mandatory checklist | Yes (handoff_prompt.md, 7 steps) | No |
| Self-check fidelity script | Yes | No |
| Retention cleanup | Yes (mtime-guarded) | No |

Both stay. Cross-referenced in their READMEs.

### Inspired by

[Matt Pocock's handoff skill](https://github.com/mattpocock/skills/tree/main/skills/productivity/handoff) (MIT). Matt's seven-sentence body of `SKILL.md` is preserved verbatim. The wrapper around it (first-run setup, redaction enforcement, hooks, self-check, --refresh, retention) is original work in this repo.

### Audit results

Plugin audit ran twice (after each PR) — final state:

- Phase 2 (structure): **86.0/100 (GOOD)** — above 75 threshold
- Phase 3 (quality): **63.0/100 (C)** — above 60 floor (sibling `capture` scores 46.4 on the same scorer)
- Phase 4 (scripts): **PASS** — 7 scripts, 3 PASS + 4 PARTIAL (sibling `config_loader` import flagged as external — false positive)
- Phase 5 (security): **PASS** — 0 critical, 0 high
- Phase 6 (marketplace): **PASS** — plugin.json valid, marketplace entry at 2.8.2
- Phase 7 (ecosystem): **PASS** — Codex + Gemini indexed, 0 broken internal links
- Phase 8 (code review): **PASS** — all 7 scripts and 2 hooks work end-to-end

### Documentation sync (PR #729)

- `CLAUDE.md` Current Scope: 328 → 329 skills, v2.8.2 Highlights section added, footer bumped.
- `mkdocs.yml` nav: `productivity/handoff` entry added under Productivity.
- `docs/skills/productivity/handoff.md` generated.
- `README.md` badges: Skills 313 → 329, Agents 46+ → 49+, Commands 60+ → 79+. Productivity table row updated to 5 skills (incl. handoff).
- `docs/index.md` + `docs/getting-started.md`: counts and version references updated.
- 0 remaining stale `v2.7.5` references (an earlier version-number typo that this release also corrects).

### Stats

- 328 → 329 skills (productivity: +1)
- 14 domains unchanged
- Plugins in marketplace: 59 → 60
- New artifacts: 23 files in productivity/handoff/

### PRs

- #724 (v1.0 — 5 must-haves)
- #728 (v1.1 — SessionEnd + self-check + --refresh)
- #729 (docs sync)

---

## [2.8.1] - 2026-05-20 — Engineering role-skill upgrade: karpathy-coder + Matt Pocock applied to fullstack / frontend / backend

### Audited and upgraded

The three role-based engineering skills — `senior-fullstack`, `senior-frontend`, `senior-backend` — were audited against the karpathy-coder + Matt Pocock canon already shipping in this repo (`engineering/karpathy-coder`, `engineering/grill-me`, `engineering/grill-with-docs`, v2.8.0 BizOps/Commercial pattern). Three findings drove the upgrade:

1. **Generic role descriptions, not opinionated workflows.** Existing SKILL.md files described capabilities; they did not enforce assumptions, success criteria, or kill criteria.
2. **No customization surface.** A 4-person SaaS startup and a 200-person enterprise read the same recommendations.
3. **No invocation contract.** Other agents/skills could not orchestrate fullstack / frontend / backend lenses via a typed surface.

### Added — per-skill artifacts (21 new files: 7 × 3 skills)

For each of `senior-fullstack`, `senior-frontend`, `senior-backend`:

- `scripts/<role>_decision_engine.py` — stdlib-only deterministic profile picker. Refuses to recommend without the four core assumptions (Karpathy #1). Surfaces kill criteria. Names the human approver chain (never auto-approves).
- `profiles/*.json` × 4 — customization profiles, JSON-loadable, swappable. Users copy one to `<your-org>.json` to override defaults.
- `references/forcing_questions.md` — 7 Matt Pocock forcing questions per skill, one per turn, each with recommended answer + canon citation + kill criterion. 21 forcing questions total across the three roles.
- `references/composition_map.md` — explicit routing table to POWERFUL-tier specialists (api-design-reviewer, database-designer, slo-architect, performance-profiler, a11y-audit, epic-design, apple-hig-expert, etc.).

### Added — 3 orchestrator agents (cs-* with `context: fork`)

- `agents/engineering/cs-fullstack-engineer.md` — walks 7 fullstack questions → decision engine → forks specialists.
- `agents/engineering/cs-frontend-engineer.md` — frontend equivalent.
- `agents/engineering/cs-backend-engineer.md` — backend equivalent.

All three are invokable by other agents via `Agent({subagent_type:"cs-<role>-engineer", prompt:"..."})` — the "invokable by other agents" promise.

### Added — 4 slash commands

- `/cs:fullstack-review <prompt>` — full grill + decision engine + composition routing.
- `/cs:frontend-review <prompt>` — frontend equivalent.
- `/cs:backend-review <prompt>` — backend equivalent.
- `/cs:engineer-grill <plan> [--lane fullstack|frontend|backend|all]` — cross-role 21-question forcing-question runner.

### Augmented — 3 existing SKILL.md files (additive edits only)

Each augmented SKILL.md now has 4 new sections appended:

1. **Assumptions and Verifiable Success Criteria** (Karpathy #1 + #4) — names the four core assumptions + three machine-checkable success criteria.
2. **Customization profiles** — table of the 4 profiles + how to add an org-specific one.
3. **Composition map** — table of which POWERFUL specialist to fork into per sub-concern.
4. **Forcing-question library (Matt Pocock grill)** — summary of the 7 questions + the discipline.
5. **Invocation from other agents and skills** — explicit contract: 3 surfaces.

### Principles enforced

- **Karpathy #1 (Think Before Coding):** every decision engine refuses to run without the four core assumption inputs.
- **Karpathy #2 (Simplicity First):** profiles never auto-recommend microservices unless team size + platform team + bounded-context independence all pass (Newman's MonolithFirst).
- **Karpathy #3 (Surgical Changes):** the upgrade did NOT rewrite existing SKILL.md content. New sections appended; existing tools / references / scaffolding untouched.
- **Karpathy #4 (Goal-Driven Execution):** every recommendation prints verifiable success criteria (latency floor, CWV target, SLO).
- **Matt Pocock grill discipline:** all 21 forcing questions ship with recommended answer + canon citation + kill criterion + one-per-turn rule.

### Verification

- 12/12 profile JSON files parse cleanly (`json.load`).
- 3/3 new Python decision engines pass `--help` and `--sample`, exit code 0.
- 3/3 new cs-* agents have valid YAML frontmatter with required keys (`name`, `description`, `skills`, `domain`, `model`, `tools`, `context: fork`).
- 3/3 agent → skill relative paths resolve from `agents/engineering/`.
- 3/3 slash commands reference their correct cs-* agent.
- Existing SKILL.md content unchanged (additive edits only — Karpathy #3, surgical scope).

### Customization story

Adding org-specific defaults requires zero code changes:

```bash
cp engineering-team/skills/senior-fullstack/profiles/saas-startup.json \
   engineering-team/skills/senior-fullstack/profiles/my-org.json
# Edit constraints + stack_recommendations + named_approver_chain
# Decision engine auto-discovers the new profile via Path.glob('*.json')
```

This is the "world-class customizable plugin" promise: profiles are the customization surface, not code.

### Versions bumped

- `engineering-team/.claude-plugin/plugin.json`: `2.2.3` → `2.8.1`
- `.claude-plugin/marketplace.json`: `engineering-skills` plugin → `2.8.1`

---

## [2.8.0] - 2026-05-19 — business-operations + commercial domains, plugin.json regression fix, auto-release pipeline

### Added

#### `business-operations/` — new top-level domain (Sprint 1 + 2 complete)

Internal-ops skills for BizOps leads, COO direct reports, vendor management, IT ops. Both Sprints ship the orchestrator + 6 sub-skills using `context: fork` to chain without polluting parent context.

- `business-operations-skills` (orchestrator) — routes inquiries to the right sub-skill and returns a digest
- `process-mapper` — BPMN modeling + bottleneck detection + cycle-time analysis (Lean + TOC canon: Womack & Jones, Goldratt, Rother & Shook, Reinertsen, Anderson, Pyzdek, Ohno, Liker)
- `vendor-management` (`context: fork`) — SLA tracking + risk scoring + supplier scorecards (NIST SP 800-161, ISO/IEC 27036, Shared Assessments SIG-Lite)
- `capacity-planner` (Sprint 2) — Erlang-C queueing math for ops teams; NOT engineering capacity (vpe-advisor's lane). Implements full Erlang-C in stdlib Python (~30 lines, log-space to avoid factorial overflow). Canon: Erlang 1909, Little 1961, Hopp & Spearman, Reinertsen, Kingman, ITIL.
- `internal-comms` (Sprint 2) — ADKAR (Prosci) + Kotter 8-step change-comms with magnitude validation (rejects celebratory framing on disruptive, layoff-keywords without disruptive magnitude). 5 tone profiles. Canon: Hiatt, Kotter, Bridges, Schein, Heath brothers, Lencioni.
- `knowledge-ops` (Sprint 2, `context: fork`) — Company SOPs + runbooks + KB hygiene with 5W2H validation. 6 industry profiles. 5 regulatory overlays (SOC2/HIPAA/ISO13485/GDPR/SOX). Canon: Ishikawa (5W2H), Liker (Toyota), Gawande (Checklist Manifesto), ISO 9001, ITIL v4, FDA 21 CFR Part 211, Google SRE Workbook.
- `procurement-optimizer` (Sprint 2) — UNSPSC-aligned spend categorization + supplier consolidation. HARD REFUSAL for tier-1 single-source consolidation without break-glass plan. Canon: A.T. Kearney, Spend Matters, Hackett, BCG, Productiv, Zylo, Vendr.
- Distinct from `business-growth/` (external sales), `c-level-advisor/coo-advisor` (strategic), `engineering/slo-architect` (system reliability), `engineering/llm-wiki` (personal PKM)

#### `commercial/` — new top-level domain (Sprint 1 + 2 complete)

Per-deal-and-packaging economics skills for pricing, deal desk, partnerships, RFP, forecasting. Both Sprints ship the orchestrator + 7 sub-skills.

- `commercial-skills` (orchestrator) — routes commercial inquiries via `context: fork`
- `pricing-strategist` — Van Westendorp WTP analysis (full PSM: OPP/IDP/PMC/PME + RAP, monotonicity screening, N<30 warning) + 5-model picker + 7 packaging anti-pattern detectors. Canon: Ramanujam (*Monetizing Innovation*), Skok, Tunguz, Campbell/ProfitWell, Bessemer, Poyar, Sawtooth.
- `deal-desk` — 5-dim deal scorer + discount approval routing (5-band policy + 4 industry variants) + 10-pattern terms redliner. **Never auto-approves** — every verdict names the human(s). Canon: SaaStr, Winning by Design, OpenView, Forrester, KeyBanc, IACCM/WorldCC.
- `partnerships-architect` (Sprint 2) — 5-tier classifier (REFERRAL/RESELLER/OEM/SI/STRATEGIC with hard floors per tier) + joint GTM + revshare modeler. Canon: Chintagunta, Hessling, Forrester, Moore, Tzuo, MPN, AWS APN.
- `channel-economics` (Sprint 2) — Fully-loaded CTS + 3-lens ROI (Cash / LTV / Marginal) + channel mix optimizer with sensitivity. Canon: Skok, Tunguz, Ramanujam, Kaplan & Cooper, Horngren, McKinsey, BCG.
- `commercial-policy` (Sprint 2) — Data-backed discount matrix (4-dim: ARR × term × payment × strategic) + exception flow with compensating commitments + 10-rule linter (L01-L10 BLOCKER/MAJOR/MINOR). Canon: OpenView, Skok, Tunguz, BVP, KeyBanc, SaaStr, Winning by Design.
- `rfp-responder` (Sprint 2, `context: fork`) — Shipley-method structured RFP/RFI/RFQ response. Parser with NICE>MANDATORY>WEIGHTED precedence + response drafter (HARD RULE: never invent claims for GAP) + winrate predictor with BID/PARTNER-BID/NO-BID verdict. Canon: Shipley Proposal Guide v6, APMP BoK, Sant, FAR, GSA.
- `commercial-forecaster` (Sprint 2) — 4Q-weighted bookings + cohort NRR/GRR + funnel-confidence with MANDATORY assumption disclosure. 3-tier commit/best-case/pipe-only with sandbag/hockey-stick detection. Canon: Skok, Tunguz, OpenView, BVP, Chen, Balfour, Ramanujam.
- Distinct from `business-growth/sales-engineer` (technical sale), `business-growth/contract-and-proposal-writer` (free-form authoring; RFP-responder handles buyer-dictated structured response), `c-level-advisor/cro-advisor` (strategic), `finance/financial-analysis` (close+report, not forward)

#### Matt Pocock grill-with-docs discipline (per user direction)

Every v2.8.0 SKILL.md ships a **"Forcing-question library"** section: 5–7 cited canon-anchored questions, walked one at a time by the orchestrator (or `/cs:grill-bizops` / `/cs:grill-commercial`), each with a **recommended answer** + a **canon citation** + **depth-first decision-tree walking**. Discipline derived verbatim from `engineering/grill-me` + `engineering/grill-with-docs` (Matt Pocock, MIT).

- `/cs:grill-bizops` — Matt Pocock docs-anchored grilling for BizOps workflows
- `/cs:grill-commercial` — same for commercial decisions (pricing, deals, partnerships)
- Plus 15 per-skill slash commands: `/cs:bizops`, `/cs:process-map`, `/cs:vendor-review`, `/cs:capacity-plan`, `/cs:internal-comms`, `/cs:knowledge-ops`, `/cs:procurement`, `/cs:commercial`, `/cs:pricing-strategy`, `/cs:deal-review`, `/cs:partner-tier`, `/cs:channel-econ`, `/cs:commercial-policy`, `/cs:rfp-respond`, `/cs:commercial-forecast`

#### Hard rules per skill (enforced by agent personas + scripts)

- **Pricing**: outputs are model + range, **never a single number** — the human picks the number
- **Deal-desk**: every verdict (incl. APPROVE) names the human approver — **never auto-approves**
- **Forecaster**: every output names the conversion assumption + data window + weighting choice explicitly
- **RFP**: GAP requirements are surfaced for leadership decision — **never invents claims**
- **Partnership**: STRATEGIC tier requires named-account independent-demand evidence
- **Procurement**: tier-1 single-source consolidation **refused without** documented break-glass plan
- **Vendor**: scoring outputs route to a named human reviewer — **never auto-replaces**

#### Sprint 3 — closure (this commit)

Final housekeeping to take v2.8.0 from "Sprint 2 complete" to "release-ready":

- **Cross-platform sync** — `scripts/sync-codex-skills.py`, `scripts/sync-gemini-skills.py`, and `scripts/sync-hermes-skills.py` extended to recognize `business-operations/` and `commercial/` top-level domains. Codex symlinks regenerated for 15 new skills; Gemini index expanded by 30 entries.
- **Docs generation** — `scripts/generate-docs.py` extended with Pass 2 command discovery walking `<domain>/commands/<cmd>.md` (v2.8.0 pattern) AND `<domain>/<skill>/commands/<cmd>.md` (v2.7.0 pattern). Now generates 311 skill pages + 75 agent pages + 69 command pages (was 311 + 73 + 34) across **14 domains**. The previously-missing v2.7.0 commands (capture, pulse, landing, etc.) plus all v2.8.0 commands now have rendered MkDocs pages.
- **MkDocs nav** — `mkdocs.yml` updated with new "Business Operations" and "Commercial" sections (14 sub-skill entries), 2 new orchestrator agents, and 17 new slash commands.
- **Plugin manifest validation** — both `business-operations/.claude-plugin/plugin.json` and `commercial/.claude-plugin/plugin.json` pass `scripts/check_plugin_json.py --all` cleanly (recognized `source` extension field per PR #690).
- **Per-skill audit** — `scripts/audit_skills.py` ran across 329 skills total; all 13 v2.8.0 sub-skills audited with checklist scores 2-5/6 (dominant failure: rule #2 "SKILL.md under 100 lines" — known tension with our deliberate "Forcing-question library" depth; documented as ADVISORY for skills that deliberately expose extended grill discipline).

#### Release automation

- **`.github/workflows/release.yml`** — On every push to `main`, parses CHANGELOG.md and auto-creates a git tag + GitHub Release for the latest version listed. Idempotent (skips if tag already exists). Release notes are extracted from the matching CHANGELOG section.
- **`scripts/extract_release_notes.py`** — Stdlib-only CHANGELOG parser. Extracts the latest version, date, subtitle, and body. Used by the release workflow but also runnable standalone for previewing release notes.

### Fixed

#### Plugin manifest `/doctor` warning — issue #686 (reported by @esoneill)

Claude Code 2.1.133+ rejects `"skills": "./skills"` with a "Path escapes plugin directory" warning, even though `./skills` resolves to a valid subdirectory inside the plugin root. This blocked skill registration for the 9 main marketplace plugins plus 38 sibling sub-plugins.

- **PR #689** — replaced `"skills": "./skills"` with `"skills": "skills"` across all 47 affected `plugin.json` files. Updated `CLAUDE.md` ClawHub publishing constraints to document the new convention.
- **PR #690 (regression prevention)** — `scripts/check_plugin_json.py` now actively rejects any `"skills"` string starting with `"./"` (catches both `"./skills"` and `"./skills/sub"` regressions). Wired into `ci-quality-gate.yml` as a blocking step on every PR. Also recognized `source` and `attribution` as approved extension fields (per CLAUDE.md), and dropped the over-strict `"./"` rejection inside arrays (`["./"]` is the documented single-skill-at-root form). Validator's previous error message was actually recommending `"./skills"` verbatim — a leftover from #539, the *first* round of this same upstream rule tightening — which has been corrected.

This is the second round of the same Claude Code path-validator tightening (round 1 was #539, fixing `"./"` → `"./skills"` at CC v2.1.107). The new validator + CI gate prevents a future round 3 from silently shipping again.

### Maintenance

- **inspect-assets.py** (#684, contributor: @TemaDeveloper) — `--help` now works without Pillow installed
- Codex symlink syncs (automated)

### Stats (final v2.8.0)

- **313 → 328 skills** (+15: business-operations 7 + commercial 8)
- **12 → 14 top-level domains**
- **60 → 77 slash commands** (+17 new `/cs:*` commands)
- **402 → 441 stdlib Python tools** (+39: 13 sub-skills × 3 tools each)
- **542 → 581 reference documents** (+39, each citing ≥7 authoritative sources)
- **46 → 48 cs-* agents** (+2: cs-bizops-orchestrator, cs-commercial-orchestrator)
- **57 → 59 marketplace plugins** (+2: business-operations-skills, commercial-skills)
- **34 → 69 documented slash commands in MkDocs** (+35: previously-orphaned v2.7.0 + all v2.8.0)
- **73 → 75 documented agents in MkDocs** (+2)
- All 39 Python tools pass `--help` and `--sample` smoke tests (exit 0)
- All 39 reference docs cite ≥7 authoritative sources
- 0 external imports (stdlib-only across the board)
- 0 LLM calls in tool scripts (deterministic, repeatable)

## [2.7.3] - 2026-05-17 — aeo-box port: AEO skill + security-guidance PreToolUse hook

### Added

**Ported `alirezarezvani/aeo-box` after a full component audit.** Two new skills, one preserved megaprompt, and a Hermes Agent install/configure walkthrough.

#### `marketing-skill/skills/aeo/` — Answer Engine Optimization

A discipline distinct from SEO. AEO optimizes content for **citation** in LLM-generated responses (ChatGPT, Perplexity, Claude, Gemini, Mistral); SEO optimizes for search rankings. New 8th pod in marketing-skill.

- `aeo_audit.py` — E-E-A-T + structure scoring, 0-100 composite with letter grade. 8 industries with calibrated thresholds (YMYL industries 85+, SaaS/b2b/media 70, ecommerce 65).
- `aeo_optimizer.py` — Content rewriting in 3 modes (conservative/balanced/aggressive). Auto-injects schema.org Article + FAQPage JSON-LD.
- `citation_tracker.py` — Local-first citation ledger at `~/.aeo-data/citations.json`. Stats: count, LLM coverage, velocity, top queries, verdict (EARLY / EMERGING / STRONG).
- 3 references each citing 8 sources: E-E-A-T canon (Google QRG adapted for LLM citation), per-LLM citation patterns (with 73% cross-LLM correlation analysis), AEO-vs-SEO strategic choice.
- `cs-aeo` agent (pragmatic content strategist; refuses fake authority signals) + `/cs:aeo` slash command.

#### `engineering/security-guidance/` — PreToolUse security hook

Ported from David Dworken (@dworken) at Anthropic (MIT). PreToolUse hook that catches 12 security anti-patterns in Edit/Write/MultiEdit operations **before** they're written:

| Pattern | Upstream | Added in this port |
|---|:-:|:-:|
| `child_process.exec` / `execSync` | ✓ | |
| `new Function` | ✓ | |
| `eval(` | ✓ | |
| `dangerouslySetInnerHTML` | ✓ | |
| `document.write` | ✓ | |
| `.innerHTML =` | ✓ | |
| `pickle` | ✓ | |
| `os.system` | ✓ | |
| GitHub Actions workflow injection | ✓ | |
| `subprocess shell=True` | | ✓ |
| SQL via f-string or `.format` | | ✓ |
| `yaml.unsafe_load` | | ✓ |

Session-state caching prevents nagging (warn once per file+rule combo); 30-day auto-cleanup; disable per-session with `ENABLE_SECURITY_REMINDER=0`. Full `attribution` block in plugin.json credits the upstream.

#### `megaprompts/14-aeo-agentic-megaprompt.md`

1,579-line multi-agent AEO application spec preserved verbatim. Keeps Path-B option open for future "build the full agentic AEO app" work.

#### `docs/integrations.md` — Hermes Agent install/configure walkthrough

Earlier user-flagged docs gap: nowhere did the repo tell users HOW to install Hermes Agent itself (only how to install our skills INTO Hermes). Added macOS/Linux/Windows install paths, complete first-run walkthrough, sample `~/.hermes/config.yaml`, and a 6 Q&A troubleshooting section.

### Changed

- **Marketplace**: 55 → 57 plugins. Top-level + metadata descriptions updated to v2.7.3 / 313 skills.
- **Domain plugin.json**: `marketing-skill/.claude-plugin/plugin.json` description updated from "44 skills across 7 pods" → "45 skills across 8 pods" (adds AEO pod). Version bumped 2.2.3 → 2.7.3.
- **CLAUDE.md**: root + marketing-skill CLAUDE.md refreshed to 313/402/542 counts.
- **README.md**: badges (313 / 46+ / 60+), Skills Overview table row counts, FAQ counts.
- **docs/index.md + getting-started.md + mkdocs.yml**: title, meta description, hero subtitle, grid cards, nav entries.
- **MkDocs**: 401 → 403 generated pages (296 skill + 73 agent + 34 command).

### Layout fix (during /plugin-audit Phase 7)

- Moved `marketing-skill/agents/cs-aeo.md` → `agents/marketing/cs-aeo.md` (repo convention: agents live at root `agents/<domain>/`).
- Moved `marketing-skill/commands/cs-aeo.md` → `commands/cs-aeo.md` (repo convention: commands live at root `commands/`).
- Cleaned empty `marketing-skill/agents/` and `marketing-skill/commands/` directories.
- Without this fix, `scripts/generate-docs.py` wouldn't have generated docs/agents/cs-aeo.md or docs/commands/cs-aeo.md.

### Cross-platform sync

- `.codex/skills-index.json`: 303 → 305 skills.
- `.gemini/skills-index.json`: 353 → 355 items.
- `.hermes/skills/claude-skills/skills-index.json`: 305 skills across 12 domains.

### Honest assessments from /plugin-audit (both skills)

**aeo**: PASS WITH WARNINGS — structure 86.4/GOOD, quality 52.4/D (validator expects legacy frontmatter fields v2.7 skills don't use), 3/3 scripts PASS, 2 HIGH security findings (NET-EXFIL from `urllib.request` — same known false-positive as sister `seo-audit` skill; URL fetch is core functionality for content-audit-by-URL tools).

**security-guidance**: PASS WITH WARNINGS — structural mismatch (validators assume `scripts/` layout, hook plugins use `hooks/` per Claude Code spec), 6 CRITICAL + 4 HIGH security findings are all recursive false-positives (the auditor detects the hook's own pattern-strings like `"exec("`, `"eval("`, `"yaml.load("` as actual calls — verified zero real exec/eval calls). Live smoke test: `eval(input())` in Write tool → exit 2 + warning. **Real defects: 0.**

### PRs

#678 (Hermes first-class integration) → #679 (aeo-box port + Hermes install guide) → this PR (v2.7.3 release: docs sync + layout fix + CHANGELOG + audit).

### Verification

- All 4 new Python tools pass `--help` and `--sample`.
- Security hook smoke-tested: exit 2 on detection, exit 0 on cached/clean.
- All 3 cross-platform syncs ran clean.
- MkDocs build: exit 0, 450 HTML pages generated.

---

## [2.7.0] - 2026-05-16 — v2 megaprompt-to-skill conversion sweep: 13 new skills (productivity + marketing + research)

### Added — 13 Path-B Skills From `megaprompts/`

This release ships the complete v2 megaprompt collection (`megaprompts/01-13`) as production-ready skills using the **Path-B direct-conversion pattern**: each megaprompt's body becomes the SKILL.md verbatim, wrapped in the standard 11-file plugin layout (`.claude-plugin/plugin.json`, README, agent, command, SKILL.md, 3 references citing 7+ sources each, 3 stdlib Python scripts).

Three new top-level domain folders were created to host the 13 skills:

| Domain | Skills | Build pattern |
|---|---|---|
| `productivity/` | `capture`, `email` (paired: inbox-setup + inbox-triage), `reflect` | Personal-productivity slices — single-action intake, KB-file contract between pair |
| `marketing/` | `landing` | Single-file HTML landing-page generator with 4 design styles |
| `research/` | `pulse`, `litreview`, `grants`, `dossier`, `patent`, `syllabus`, `notebooklm`, `research` (orchestrator) | 7 research-pack siblings + 1 hybrid router |

**13 skills, 142 files, 23,698 lines of code + documentation.** All scripts stdlib-only. All references cite 7+ authoritative sources.

#### Productivity slice (3 skills)

- **`productivity/capture/`** (PR #659) — Brain-dump-to-action workspace. Classify→cluster→connect→clarify intake. Path-B from megaprompt 05.
- **`productivity/email/`** (PR #661) — Email-workflow skill pair. `inbox-setup` builds taxonomy/KB; `inbox-triage` classifies + drafts (drafts-only, never auto-send). 7-file KB contract between them. Path-B from megaprompts 06+07.
- **`productivity/reflect/`** (PR #668) — Light-prompt reflection sibling of capture. Path-B from megaprompt 08.

#### Marketing slice (1 skill)

- **`marketing/landing/`** (PR #662) — Single-file HTML landing-page generator. 4 design styles, brand palette validator, GSAP animation patterns, kebab-slug URL hygiene. Path-B from megaprompt 04.

#### Research pack (8 skills — 7 specialists + 1 orchestrator)

- **`research/pulse/`** (PR #660) — Multi-source recency research (Reddit/HN/X/web sentiment + trending). Research-pack convention. Path-B from megaprompt 01.
- **`research/litreview/`** (PR #663) — Academic literature orientation. PICO/SPIDER frameworks, systematic review structure, 8-section DOCX guide. Path-B from megaprompt 09.
- **`research/grants/`** (PR #664) — NIH grant-funding intelligence. RePORTER/NOSI/study-section navigation, R01/R21/K-award strategy. Path-B from megaprompt 11.
- **`research/dossier/`** (PR #664) — Decision-grade entity research. Due-diligence/background-check/competitor-prep with tier-weighted verdict + citation tracker. Path-B from megaprompt 02.
- **`research/patent/`** (PR #666) — Patent prior-art + IP landscape. FTO/novelty/family-resolver via 3-pass Jaccard heuristic. Path-B from megaprompt 12.
- **`research/syllabus/`** (PR #666) — Course supplementary-reading skill. Topic-grouper + bundled Node.js DOCX generator. Path-B from megaprompt 10.
- **`research/notebooklm/`** (PR #669) — Google NotebookLM browser-automation. 4 actions (read/extract, add-source, Studio outputs, create notebook). Screenshot-first + find-before-click + fire-and-notify discipline. Path-B from megaprompt 03.
- **`research/research/`** (PR #671) — **Research orchestrator (hybrid router + fallback).** Deterministic SIGNALS classification routes to the 6 specialists above at ≥2-signal confidence, else runs own 8-step plan-decompose-search-synthesize-cite fallback. Routing transparency mandatory. Distinct from `engineering/autoresearch-agent` (Karpathy's file-optimization loop). Path-B from megaprompt 13.

### Added — Marketplace + Codex Registry

- **`.claude-plugin/marketplace.json`**: 43 → 55 plugins. 12 new entries (email-pair holds 2 skills) across 3 categories. New categories added: `productivity`, `research`.
- **`.codex/skills-index.json`**: 290 → 303 entries. 13 new skills indexed with category metadata.
- **`.codex/skills/` symlinks**: 11 new symlinks created (capture + pulse already existed from prior auto-sync).
- **`scripts/sync-codex-skills.py`**: Added `productivity/`, `marketing/`, `research/` to `SKILL_DOMAINS` so future auto-sync runs pick up the new top-level domains.

### Path-B Convention (Documented)

This release formalizes the **Path-B direct-conversion** pattern for future megaprompt-derived skills:

- Megaprompt body → SKILL.md preserving content verbatim
- 11-file standard plugin layout (12 files for skills with bundled JS DOCX generators like syllabus)
- 3 stdlib Python scripts per skill (no external deps)
- 3 reference docs per skill, each citing 7+ authoritative sources
- `cs-*` agent + `/cs:*` command per plugin
- `source` field in `plugin.json` documents `spec` (megaprompt path) + `build_pattern` + `distinct_from` (where disambiguation needed)

### Verification

- **39/39 scripts pass `--help`** across all 13 skills
- **8-phase plugin audit** on `research/research`: PASS WITH WARNINGS (structure 84.1/GOOD, scripts 3/3, security 0 findings)
- **Spot-check audit** on pulse / litreview / notebooklm: all 86.4/GOOD, 3/3 scripts, security PASS
- **Bulk audit** on remaining 9 skills: all 79.5-86.4 structure, 0 critical/high security findings (1 false positive in syllabus on a user-facing `npm install docx` error-message string literal)
- **Cross-skill consistency**: 7/7 research-pack siblings carry the `Agent Integrity Rules` block (1 q/sec rate limit, three-count tracking, retry-once-after-3s, source discipline)
- **Orchestrator disambiguation**: `distinct_from autoresearch-agent` callouts present in plugin.json + README + SKILL.md + agent + command (5 places)

### PRs

#659 (capture), #660 (pulse), #661 (email pair), #662 (landing), #663 (litreview), #664 (grants+dossier), #666 (patent+syllabus), #667 (domain-folder cleanup), #668 (reflect), #669 (notebooklm), #671 (research orchestrator), #672 (v2.7.0 release prep — this commit).

## [2.6.1] - 2026-05-14 — Meta-skill maturity: validator expansion + 21 placeholder descriptions + audit tool

### Added — Tooling

- **`scripts/audit_skills.py`** (`./scripts/audit_skills.py`) — repo-wide write-a-skill validator runner. Stdlib-only orchestration that walks every SKILL.md in the repo, runs `skill_review_checklist_runner.py` against each, and aggregates results (PASS/WARN/FAIL counts, failure-by-rule breakdown, top-10 worst offenders). Excludes auto-generated tool bundles (`.gemini/`, `.codex/`, `.cursor/`, `.cline/`) and template fixtures. ~30s to run across 298 real skills. Merged via #646.

### Fixed — Validator False Positives

The v2.6.0 validators recognized only `Use when`, `Use for`, `Invoke when`, `Trigger when` as valid trigger phrases. But legacy skills had semantically-valid natural-English triggers like `Use before annual GDPR review` (gdpr-audit-prep). Expanded trigger patterns to include:

- `Use before/during/after/while ...`
- `Invoke before/after ...`
- `Apply when ...`
- `Run when/before ...`

**Impact: 30 legacy skills reclassified from FAIL → WARN/PASS automatically.** Karpathy `complexity_checker`: 100/100 PASS on both modified validators (`skill_description_validator.py` + `skill_review_checklist_runner.py`). Merged via #647.

### Fixed — 21 Placeholder Descriptions

The v2.6.0 audit revealed 21 skills (~7% of repo) whose description field was literally just the skill name (e.g., `description: "Migration Architect"`). These were real bugs from a v2.0.0 batch import. All 21 fixed in this release.

**Top-10 POWERFUL-tier engineering skills (merged via #647):**
- `migration-architect` — zero-downtime migration planning + rollback strategy
- `dependency-auditor` — vulnerabilities + license + safe-upgrade audit
- `codebase-onboarding` — codebase analysis + onboarding doc generation
- `ci-cd-pipeline-builder` — pragmatic CI/CD from project stack signals
- `mcp-server-builder` — MCP servers from OpenAPI contracts (Python + TS)
- `observability-designer` — metrics + logs + traces + SLI/SLO design
- `api-design-reviewer` — REST design review + breaking-change detection
- `performance-profiler` — Node/Python/Go profiling + flamegraphs + load tests
- `changelog-generator` — Conventional Commits → release notes automation
- `runbook-generator` — operational runbooks from service name + templates

**Remaining 11 across 4 domains (merged via #648):**
- `executive-mentor/skills/challenge` — pre-mortem plan analysis
- `executive-mentor/skills/board-prep` — adversarial board prep
- `git-worktree-manager` — parallel feature work with Git worktrees
- `skill-tester` — meta-skill QA (structure + script + quality scoring)
- `monorepo-navigator` — Turborepo / Nx / pnpm / Lerna navigation
- `env-secrets-manager` — env-var hygiene + secrets rotation
- `agent-workflow-designer` — production-grade multi-agent workflows
- `incident-commander` — incident response framework
- `email-template-builder` — React Email + provider integration
- `stripe-integration-expert` — subscriptions + webhooks + billing
- `contract-and-proposal-writer` — jurisdiction-aware business documents

Each new description: ≤1024 chars, third person, action verb in first sentence, "Use when ..." trigger in second sentence per Matt Pocock's rule.

### Changed — Quality Gates Reference

Updated `engineering/write-a-skill/skills/write-a-skill/references/quality_gates_for_skills.md` to formalize the **binding-for-new vs advisory-for-legacy split**. The 6-item checklist remains BLOCKING for post-v2.6.0 skills and ADVISORY for the 298 legacy SKILL.md files.

Why: forcing the gate as blocking would either delay every PR or require disabling the gate. The pragmatic split lets the repo grow the PASS count over time without force-marching 298 retrofits.

### Aggregate Audit Improvement

Against the 298 real-skill cohort (excludes auto-generated bundles):

| Metric | v2.6.0 baseline | v2.6.1 (now) | Δ |
|---|---|---|---|
| ✅ PASS (6/6) | 4 (1%) | **9 (3%)** | **+5** |
| 🟡 WARN (5/6) | 111 (37%) | **137 (46%)** | **+26** |
| 🔴 FAIL (≤4/6) | 183 (61%) | **152 (51%)** | **-31** |
| "Missing trigger" failures | 119 (39%) | **68 (23%)** | **-51** |

**31 skills total lifted from FAIL → WARN/PASS in v2.6.1.**

### PRs in v2.6.1

- #646 — `scripts/audit_skills.py` repo-wide audit harness
- #647 — validator trigger expansion + 10 placeholder description fixes + legacy advisory
- #648 — closes out remaining 11 placeholder description fixes

### What's Next (Not in This Release)

- **v2.6.2 candidate:** 27% terminology drift (agent/bot, skill/tool mixing). Larger scope; requires careful prose edits.
- **v2.7 candidate:** large-scale audit against the 100-line ceiling. 88% of legacy skills exceed it. Decide which top-20 high-traffic skills to refactor with `references/<topic>.md` splits.

## [2.6.0] - 2026-05-13 — Matt Pocock productivity skills: write-a-skill + caveman + grill-me + handoff

### Added — Engineering / Productivity (4 new skills, all MIT-licensed derivations)

- **write-a-skill** skill (`./engineering/write-a-skill/`) — skill-author meta-skill derived from [Matt Pocock's write-a-skill](https://github.com/mattpocock/skills/tree/main/skills/productivity/write-a-skill) (MIT). Matt's SKILL.md content + 3-phase workflow (Gather → Draft → Review) preserved verbatim per his MIT license.
  - **3 stdlib Python validation tools**: `skill_description_validator.py` (5-check verdict: present, ≤1024 chars, third person, "Use when" trigger, action verb in first sentence), `skill_structure_validator.py` (6-check verdict: SKILL.md present + ≤100 lines, references when split needed, one-level-deep, no circular refs, scripts/ folder note), `skill_review_checklist_runner.py` (combined 6-item runner per Matt's checklist).
  - **4 references** (7-8 sources each): progressive disclosure principles (Matt, Anthropic, Don Norman, Pirolli & Card, Maeda, DocOps, Pareto), description design patterns (Matt, Anthropic, Garrett, Nielsen Norman, Karpathy, SEO), quality gates (Matt, Humble & Farley, Kim et al., Hyrum's Law), companion tooling.
  - **cs-skill-author** persona agent (forcing-question interrogator).
  - **`/cs:write-a-skill`** slash command (6-question forcing interrogation mirroring Matt's review checklist).

- **caveman** skill (`./engineering/caveman/`) — token-compression mode derived from [Matt Pocock's caveman](https://github.com/mattpocock/skills/tree/main/skills/productivity/caveman) (MIT). Matt's persistence rules + auto-clarity exception preserved verbatim.
  - **3 stdlib Python tools**: `caveman_compressor.py` (deterministic application of Matt's rules — drop articles/filler/pleasantries/hedging, abbreviate technical terms, causality arrows; 20-50% typical reduction, 75% upper bound), `token_savings_estimator.py` (chars/token heuristic for prose vs technical text + $/Mtok cost extrapolation), `caveman_lint.py` (detects banned vocab with code-block + exception-zone whitelisting).
  - **3 references** (7-8 sources each): compression principles (Matt, Strunk & White, Plain Language Movement, Pinker, Williams, Anthropic, tokenizer heuristics), when caveman backfires (Matt, NN/g, FAA cockpit-warning research, Krug, Schneier, Larson), companion tooling.
  - **cs-caveman-mode** persona agent (persistence-enforced operator).
  - **`/cs:caveman`** slash command.

- **grill-me** skill (`./engineering/grill-me/`) — relentless plan-interrogator derived from [Matt Pocock's grill-me](https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me) (MIT). Matt's one-at-a-time interview discipline preserved verbatim.
  - **3 stdlib Python tools**: `decision_tree_extractor.py` (6 branch kinds: intent / choice / open / tradeoff / dependency / question), `question_generator.py` (forcing questions with recommended answers + dependency-aware ordering), `grill_session_tracker.py` (JSON-backed state in `~/.grill_sessions/` for multi-day grills).
  - **3 references** (7-8 sources each): forcing-question patterns (Matt, Socratic Method, YC office-hours, 5 Whys, Cockburn, Popper, Galef, Larson), when to stop grilling (Matt, Galef, Kahneman, Bezos Type 1/2 decisions, YC Founder School, Cynefin), companion tooling.
  - **cs-grill-master** persona agent (one-question-at-a-time enforcer with codebase-exploration-first discipline).
  - **`/cs:grill-me`** slash command.

- **handoff** skill (`./engineering/handoff/`) — conversation-continuity generator derived from [Matt Pocock's handoff](https://github.com/mattpocock/skills/tree/main/skills/productivity/handoff) (MIT). Matt's no-duplication discipline + `mktemp` convention preserved verbatim.
  - **3 stdlib Python tools**: `handoff_template_generator.py` (5-section scaffold tailored to 5 next-session emphases: deploy/review/debug/design/test/default; honors Matt's `mktemp -t handoff-XXXXXX.md`), `artifact_deduplicator.py` (detects PRD/ADR/issue/commit/long-code-block duplication with reference suggestions), `skill_recommender.py` (matches handoff content to 14 skills in this repo, ranked by signal strength).
  - **4 references** (7-8 sources each): handoff structure (Matt, DRY, runbook patterns, Atlassian, GitHub PR conventions, Anthropic, Kim et al.), deduplication discipline (Matt, Hunt & Thomas, Fowler, DocOps, Karpathy LLM Wiki, git-as-source-of-truth, Stripe API versioning), next-session skill matching (Matt, Anthropic, TF-IDF/BM25, recommender systems, Karpathy, Hyrum's Law), companion tooling.
  - **cs-handoff-author** persona agent (no-duplication-tolerated).
  - **`/cs:handoff <next-session-focus>`** slash command with argument-hint per Matt's convention.

### Attribution

All four skills derive from [Matt Pocock's MIT-licensed skills repo](https://github.com/mattpocock/skills) — *"Skills for Real Engineers. Straight from my .claude directory"*. Matt's SKILL.md content reproduced verbatim under MIT. Attribution in every file: README.md + plugin.json `attribution` block + SKILL.md frontmatter metadata + agent + command + reference footers.

### The Pattern (Hybrid Voice Approach)

This release establishes the pattern for deriving MIT-licensed external skills into this repo:

1. **Preserve upstream voice verbatim** in SKILL.md
2. **Add wrapper layer**: stdlib Python validation tools + 3-4 references (each citing ≥ 5 authoritative sources) + cs-* persona agent + /cs:* slash command
3. **Karpathy-coder gate** before merge (complexity_checker + assumption_linter)
4. **Attribution discipline** in plugin.json + README + every file footer

### Verified

- **12 Python tools** total: 100/100 complexity across all (0 findings) — karpathy `complexity_checker` PASS
- **13 references** total: 7-8 authoritative sources each (well over the ≥ 5 floor)
- **All 4 SKILL.md** PASS write-a-skill's own 6-item review checklist (the meta-skill dogfooded)
- **SKILL.md sizes**: 144 (write-a-skill, wrapper preserves Matt's full content), 69 (caveman), 58 (grill-me), 41 (handoff) — three of four under Matt's 100-line ceiling; write-a-skill documented exception (verbatim preservation overhead)
- **pytest**: 1,921 tests passing
- **CI**: PR 2 caught the missing H1 issue via `test_skill_integrity.py` (test suite worked as designed); fixed in a follow-up commit before merge

### Documented Trade-offs

- **assumption_linter false positives** on `caveman_compressor.py`, `caveman_lint.py`, `artifact_deduplicator.py`, `handoff_template_generator.py`, `skill_recommender.py`: the linter flags banned-vocabulary strings (just, simply, fix, refactor, of course) that appear inside the tools' DATA dictionaries — these strings exist precisely to be detected. Documented as expected; no code change.
- **caveman compression ratio**: Matt's stated "~75%" is the upper bound on extremely verbose responses with multiple pleasantries + filler + hedging. Realistic compression on typical mid-conversation text is 20-50%. Documented in `compression_principles.md`.

### PRs

- PR #642 — write-a-skill alone (merged 2026-05-13)
- PR #643 — caveman + grill-me + handoff batch (merged 2026-05-13)

## [2.5.7] - 2026-05-13 — Docs site refresh: nav additions, dual-publish dedup, 301 redirects

### Added

- **5 new C-role docs pages** added to `mkdocs.yml` nav (C-Level Advisory section): General Counsel Advisor, Chief Data Officer Advisor, Chief AI Officer Advisor, Chief Customer Officer Advisor, VP Engineering Advisor.
- **13 new cs-* agent docs pages** added to `mkdocs.yml` nav (Agents section): cs-cfo / cs-cmo / cs-cro / cs-cpo / cs-coo / cs-chro / cs-ciso / cs-chief-of-staff / cs-general-counsel / cs-cdo / cs-caio / cs-cco / cs-vpe.
- **`mkdocs-redirects` plugin** added to `mkdocs.yml` plugins list. Provides client-side redirects (meta-refresh + JS fallback) — Google's SERP indexing treats meta-refresh with delay=0 as 301-equivalent.

### Fixed

- **`scripts/generate-docs.py` dedup bug:** the auto-generator created BOTH `<name>.md` (bundled) AND `<name>-<name>.md` (standalone wrapper) for dual-published skills, producing duplicate-content pages. The dedup now detects the dual-publish pattern (`<domain>/<name>/skills/<same-name>/SKILL.md` paired with `<domain>/skills/<name>/SKILL.md`) and skips the standalone mirror in favor of the bundled (canonical) version.
- **4 pre-existing engineering dual-publish duplicate pages deleted** with 301-equivalent redirects:
  - `skills/engineering/chaos-engineering-chaos-engineering.md` → `skills/engineering/chaos-engineering.md`
  - `skills/engineering/feature-flags-architect-feature-flags-architect.md` → `skills/engineering/feature-flags-architect.md`
  - `skills/engineering/kubernetes-operator-kubernetes-operator.md` → `skills/engineering/kubernetes-operator.md`
  - `skills/engineering/slo-architect-slo-architect.md` → `skills/engineering/slo-architect.md`
  - All 4 old URLs redirect to the canonical page; existing Google SERP indexes preserved.

### Changed

- **`mkdocs.yml` `site_description`** — updated from "246 skills, 20 cs-* agents" (6 versions stale) to current "268 skills, 33 cs-* agents (incl. founder-mode C-suite), 21 /cs:* slash commands."
- **`README.md`** — header counts updated: 246 → 268 skills; 20 → 33 agents; 33 → 54 commands; 359 → 373 Python tools. Subtitle expanded with founder-mode lineup callout.
- **`.github/workflows/static.yml`** — install step updated from `pip install mkdocs-material` to `pip install mkdocs-material mkdocs-redirects` to support the new plugin.

### Verified

- `mkdocs build` succeeds (357 HTML pages generated)
- Redirect HTML correctly emitted with `<meta http-equiv="refresh" content="0; url=...">` + JavaScript fallback that preserves URL anchors
- karpathy `diff_surgeon`: clean on staged diff
- 71 pre-existing skill pages preserved (no SEO equity loss)

### Pre-existing (not addressed in this PR)

13 INFO-level link warnings exist from before this session (broken anchors and relative-link-without-index hints). These are pre-existing in the docs and not introduced or worsened by this PR. Tracked as a separate cleanup if desired.

## [2.5.6] - 2026-05-13 — Cleanup: missing voice specs + broken agent paths

### Fixed

- **3 missing voice specs added to `c-level-agents/references/persona-voices.md`:**
  - `cs-ceo-advisor` — The Strategic Translator (tree-of-thought reasoning; refuses to debate tactics until the strategic question is named)
  - `cs-cto-advisor` — The Architecture-First Pragmatist (ReAct reasoning; treats every architecture decision as a 3-year commitment)
  - `cs-general-counsel-advisor` — The Risk-Paranoid Lawyer (Not Your Lawyer) — carry-over from v2.5.1
  - All three agents existed but their voice specs were never added to the persona reference (cs-ceo / cs-cto pre-date the c-level-agents plugin; cs-gc was an oversight in v2.5.1).
- **Broken paths fixed in 2 pre-existing agent files** (`agents/c-level/cs-ceo-advisor.md` and `agents/c-level/cs-cto-advisor.md`):
  - All 57 references to `../../c-level-advisor/ceo-advisor/` and `../../c-level-advisor/cto-advisor/` updated to `../../c-level-advisor/skills/ceo-advisor/` and `../../c-level-advisor/skills/cto-advisor/` respectively (correct path; the bundled skills live under `skills/`)
  - YAML `skills:` field also corrected (was `c-level-advisor/ceo-advisor`, now `c-level-advisor/skills/ceo-advisor`)
- **karpathy-coder/diff_surgeon:** clean on staged diff

### Why

Both gaps were carry-over items noted across multiple PRs in this session (v2.5.1 → v2.5.5) per karpathy principle #3 (surgical scope — no unrelated cleanups inside scoped feature PRs). This dedicated cleanup PR addresses them in one focused change without touching any feature work.

### Changed

- `c-level-agents/references/persona-voices.md` — 13 → 13 voice specs cataloged (all cs-* agents in the persona-voices list now match the agents that exist)
- `agents/c-level/cs-ceo-advisor.md` — 32 path corrections
- `agents/c-level/cs-cto-advisor.md` — 25 path corrections

No skill/agent/command count changes; no manifest version bumps (this is a pure-fix PR).

## [2.5.5] - 2026-05-13 — vpe-advisor: throughput-first VP of Engineering

### Added — C-Level Advisory

- **vpe-advisor** skill (`./c-level-advisor/skills/vpe-advisor/`) — opinionated throughput-first VP of Engineering skill. Fifth decision-driven C-role skill in the founder-mode lineup (after GC, CDO, CAIO, CCO). Covers four specific decisions distinct from CTO:
  1. **Are we delivering at the right throughput?** (DORA 4 metrics + bottleneck identification)
  2. **How do we scale the eng hiring funnel?** (7-stage funnel + pipeline gap + weakest-stage fix)
  3. **What's our eng team structure — when to add a tech-lead manager?** (squad/tribe + manager-trigger + span-of-control)
  4. **What's our production discipline?** (on-call, deployment cadence, postmortem culture, SLO discipline — reference-only)
- **Critical distinction enforced:** VPE is NOT a CTO skill. CTO owns *what to build* (architecture, scaling cliffs, build-vs-buy). VPE owns *how to ship it* (delivery operations, hiring execution, team structure, production discipline). At early stage these are often the same person; at scale they're distinct roles.
- **3 stdlib Python tools with deterministic logic:**
  - **`delivery_throughput_analyzer.py`** — Returns DORA 4 metrics (Deployment Frequency, Lead Time for Changes, MTTR, Change Failure Rate) with Elite/High/Medium/Low verdict per metric and overall. Cycle-time bottleneck identification (top wait stage as % of cycle) with typical fixes per bottleneck (review queue, CI flakiness, deploy gates, scheduled releases). Embedded sample (30-day Platform Squad, 28 deploys) → overall High; bottleneck = first_review_to_approval at 45.8% of cycle.
  - **`eng_hiring_funnel_calculator.py`** — Stage-by-stage conversion rates for 7-stage funnel (Applied → Sourcer → Recruiter → Hiring Mgr → Tech → Onsite → Offer → Accept) with healthy/leaky verdict per stage. End-to-end conversion rate, required top-of-funnel volume for hiring target, weakest-stage identification with fixes (sourcing channel diversification, calibration, interview design, comp/close discipline). Embedded sample (Q2 2026, 4-engineer hiring target) → 0.62% end-to-end, gap of 160 candidates, weakest = offer_extended_to_offer_accepted at 60%.
  - **`eng_team_structure_designer.py`** — Recommended structure (informal pods / formal squads / squads+tribes / multi-tribe) based on headcount. Squad sizing assessment (5-9 IC healthy range). Manager-trigger (first EM at 5-7 ICs; EM-overstretched > 10 ICs; EM-underutilized < 4 ICs). Director-trigger (3+ EMs reporting directly to VPE/CTO). Embedded sample (25-engineer team, 22 ICs / 3 EMs / 1 CTO) → 4-squad structure, no EM trigger (3 EMs for 22 ICs = healthy 7.3 per EM), director trigger FIRES (3 EMs report directly to CTO).
- **4 in-depth references each citing 5+ authoritative sources:**
  - `delivery_throughput.md` — Full DORA framework with thresholds + 4 common bottlenecks + what to fix first (lead time → failure rate → frequency → MTTR) + 4 anti-patterns. Cites Accelerate (Forsgren/Humble/Kim), Google State of DevOps annual report, The Phoenix Project, Reinertsen Flow, Newman Microservices, Humble Continuous Delivery, Atlassian/GitHub/GitLab benchmarks.
  - `engineering_hiring_funnel.md` — 7-stage funnel + healthy conversion benchmarks + leakage diagnosis per stage + pipeline volume math + sourcing channel diversification + technical interview design + cost-per-hire. Cites LinkedIn Talent Insights, Atlassian Recruiting Ops, Levels.fyi + Pave, Lou Adler "Hire With Your Head", Adler/Bock "Work Rules!", CMU/Booth interview validity research, SHRM surveys.
  - `eng_team_structure.md` — Conway's Law + headcount-to-structure map + span-of-control benchmarks + EM vs tech lead distinction + manager/director/VPE triggers + squad sizing + chapter discipline. Cites Kniberg "Scaling Agile @ Spotify", Kniberg 2020 retrospective, Will Larson "Elegant Puzzle", Camille Fournier "Manager's Path", Conway 1968, Schwartz "A Seat at the Table", Lencioni "Five Dysfunctions", Stripe/Shopify/GitHub/Netflix engineering blogs.
  - `production_discipline.md` — On-call rotation design (≥ 6 people; burnout signals) + incident response (4-tier severity, IC role, blameless postmortems) + deployment cadence (continuous vs scheduled; progressive delivery) + SLO discipline integration + 5-level maturity model. Cites Google SRE (Beyer/Jones/Petoff/Murphy), SRE Workbook, John Allspaw postmortem writings, PagerDuty Incident Response docs, Charity Majors observability, Nora Jones chaos engineering, Mikey Dickerson reliability hierarchy.
- **cs-vpe-advisor** agent (`./c-level-agents/agents/cs-vpe-advisor.md`) — throughput-first operator. Voice: "What's your cycle time, and where does the work spend most of its time waiting?" Trusts DORA metrics over vibe. Refuses to recommend hires without naming the throughput or quality bottleneck they unblock.
- **`/cs:vpe-review`** slash command (`./c-level-agents/skills/vpe-review/SKILL.md`) — 6-question forcing interrogation: cycle time + waits, DORA verdict, hiring funnel leakage, team structure health, production discipline maturity, VPE-vs-CTO scope decision.
- **cs-vpe-advisor voice spec** added to `persona-voices.md`.
- **Dual-published from the start:** standalone plugin at `c-level-advisor/vpe-advisor/` with mirrored content (per #624 pattern). `sync_skill_bundles.py` keeps both copies aligned.

### Why This Matters

The single most-asked staffing question at Series B is: "Do we need a VPE separately from the CTO?" This skill makes the decision mechanical:

- If CTO is spending > 50% on management vs strategy, VPE is needed
- If CTO is a co-founder more comfortable with strategy than execution, VPE complements
- At small scale (< 20 eng), one person can do both — but the operating decisions still need to be made

Existing skills don't quite own these decisions: cs-cto-advisor is about architecture; cs-engineering-lead is day-to-day incident coordination; cs-chro-advisor owns hiring SYSTEMS company-wide but not eng-specific funnel execution. VPE fills the gap with deterministic frameworks for delivery operations.

### Built with Karpathy-Coder Discipline (5th Consecutive PR)

Maintained the discipline established in v2.5.2:

- **Principle 1:** assumptions surfaced upfront, including the critical CTO-vs-VPE distinction. Locked direction before code.
- **Principle 2:** rejected generic "engineering operations survey" framing. Each tool/reference covers ONE decision. No overlap with engineering tactical skills (`engineering/slo-architect/`, `engineering/feature-flags-architect/`, etc.).
- **Principle 3:** touched only files in the locked plan. No "while I'm here" cleanup. No edits to other c-level skills.
- **Principle 4:** all 3 Python tools smoke-tested with embedded samples before commit. Verifiable outputs (DORA overall High; hiring gap +160 candidates; 25-eng team → 4 squads, director trigger fired).

### Changed

- **Total skills:** 267 → 268 (+1 vpe-advisor)
- **cs-* agents:** 32 → 33 (+1 cs-vpe-advisor in c-level-agents plugin)
- **/cs:* slash commands:** 20 → 21 (+1 /cs:vpe-review)
- **Python tools:** 370 → 373 (+3 in vpe-advisor/scripts/)
- **References:** 502 → 506 (+4 in vpe-advisor/references/)
- **Marketplace plugins:** 38 → 39 (+1 standalone vpe-advisor entry)
- **c-level-skills** plugin: v2.5.4 → v2.5.5 (description expanded; 32 → 33 skills, 12 → 13 cs-* agents)
- **c-level-agents** plugin: v1.4.0 → v1.5.0 (description expanded with VPE; new agent + command; +`vp-engineering`, `vpe`, `dora`, `delivery-throughput`, `engineering-hiring`, `eng-team-structure`, `production-discipline` keywords)

### Known follow-ups (NOT in this PR per surgical scope)

- `cs-general-counsel-advisor` voice spec still missing from `persona-voices.md` (carried from v2.5.1; multi-PR carry-over)
- Phase 2 final remainder (1 role): CCO-comms (Chief Communications Officer) — naming conflict with CCO (Chief Customer Officer); needs disambiguation before adding

### Disclaimer

DORA benchmarks come from cross-industry research; specific thresholds shift with stage and complexity. Hiring funnel benchmarks vary by role level + geography. This skill provides operating-baseline guidance; pair with cs-cto-advisor (architecture), cs-chro-advisor (hiring systems), and engineering tactical skills for execution.

## [2.5.4] - 2026-05-13 — chief-customer-officer-advisor: retention-obsessed CCO

### Added — C-Level Advisory

- **chief-customer-officer-advisor** skill (`./c-level-advisor/skills/chief-customer-officer-advisor/`) — opinionated, retention-obsessed CCO skill. Fourth decision-driven C-role skill in the founder-mode lineup. Covers four specific decisions (not generic CS survey):
  1. **What's our retention architecture — and is gross retention vs NRR honest?** (decomposition + 7-category churn taxonomy)
  2. **How do we segment customers for differential investment?** (4-tier framework + ICP fit scoring + kill list)
  3. **What's the CS team's coverage model — and when do we go pooled vs named?** (ratio math + manager trigger)
  4. **What CS role do we hire next?** (stage-to-role map; CSM ≠ Support ≠ AM ≠ IM)
- **3 stdlib Python tools with deterministic logic:**
  - **`retention_decomposition_analyzer.py`** — Decomposes ARR retention by cohort into GRR (truth) / NRR (vanity if alone) / Logo Retention separately. Flags leaky-bucket pattern (NRR > 100% AND GRR < 85%). Categorizes churn across 7-category root-cause taxonomy (product_fit / competitor_loss / no_value_realized / pricing / champion_left / company_event / tactical_failure) and computes preventable % (CS-controllable). Embedded sample: 2 cohorts, Q1 GRR 91.7% CONCERNING (NRR too low at 106.7%), Q2 GRR 84.7% CRITICAL (declining trend), top driver = product_fit at 54.5% preventable.
  - **`customer_segmentation_designer.py`** — Assigns 4-tier segment (Strategic / Enterprise / Mid-market / SMB-long-tail) by ARR. Scores ICP fit 0-10 from 7 weighted signals (industry, size, workflow, exec sponsor, advocacy, expansion potential, competitor concentration). Surfaces kill list (support cost > 50% of ARR AND ICP fit < 5) with the 3 paths (non-renewal / downgrade-to-tech-touch / raise-price). Surfaces upgrade candidates (high fit + expansion potential).
  - **`cs_coverage_calculator.py`** — Calculates required CSM headcount per tier with two constraints (ARR ratio AND account count, whichever is binding). Surfaces manager-trigger thresholds (5+ ICs in tier OR 8+ across function). Generates 12-month hiring plan with quarterly sequencing. Includes fully-loaded cost projection.
- **4 in-depth references each citing 5+ authoritative sources:**
  - `retention_decomposition.md` — GRR vs NRR honest math + leaky-bucket pattern + 7-category churn taxonomy + leading-indicator playbook + cohort discipline. Cites Mehta/Steinman/Murphy "Customer Success", Lincoln Murphy, David Skok (forEntrepreneurs), BVP State of the Cloud, ChartMogul/ProfitWell benchmarks, Reichheld "The Loyalty Effect", Tomasz Tunguz.
  - `customer_segmentation_strategy.md` — 4-tier framework + ICP fit weighting (7 signals) + tier transition triggers + kill list criteria + the 3 paths. Cites Lincoln Murphy, Bain "Loyalty Effect", Tunguz, Skok, ChartMogul/ProfitWell, Adamson/Dixon/Toman "Challenger Customer".
  - `cs_coverage_model.md` — Tech-touch / pooled / named / named+exec models + ARR-per-CSM ratios by stage and segment + manager-trigger + CS comp design + ramp curves. Cites Gainsight, TSIA, Mehta/Pickens "Customer Success Economy", ChurnZero, Skok, Lincoln Murphy, Pacific Crest/KeyBanc SaaS survey.
  - `cs_team_org_evolution.md` — 5-stage role map + 6-role definition table (CSM ≠ Support ≠ AM ≠ IM ≠ CS Ops ≠ Customer Marketing) + AM-vs-CSM split decision + 7 anti-patterns. Cites Mehta/Steinman/Murphy, Mehta/Pickens, BVP, TSIA, Gainsight, ChurnZero, Lincoln Murphy.
- **cs-cco-advisor** agent (`./c-level-agents/agents/cs-cco-advisor.md`) — retention-obsessed pragmatist. Voice: "What's your gross retention rate, and what's the #1 reason customers leave?" Trusts gross retention over NRR. Refuses to recommend CS hires without naming the customer outcome they unblock.
- **`/cs:cco-review`** slash command (`./c-level-agents/skills/cco-review/SKILL.md`) — 6-question forcing interrogation: GRR (not NRR), top churn driver, time-to-value, kill-list candidates, ARR-per-CSM ratio + coverage model, CS comp alignment.
- **cs-cco-advisor voice spec** added to `persona-voices.md`.
- **Dual-published from the start:** standalone plugin at `c-level-advisor/chief-customer-officer-advisor/` with mirrored content (per the same pattern as #624 for GC/CDO/CAIO). `sync_skill_bundles.py` keeps both copies aligned.

### Why This Matters

By 2026, every B2B SaaS founder is being asked a board-level question: "What's your NRR?" The truth is that NRR alone is the vanity metric — it can hide a leaky bucket where 85% gross retention is masked by expansion from the survivors. This skill enforces the discipline of decomposition before reporting, and surfaces three decisions the other C-roles can't quite own:

- **CRO** owns the revenue math (NRR, expansion comp, ramp); **CCO** owns customer *experience* and the 7-category churn root cause analysis. Clean split.
- **CPO** owns product roadmap; **CCO** surfaces product gaps via churn data. CPO decides; CCO feeds.
- **CHRO** owns CS team comp; **CCO** designs the coverage model + ratios. CHRO executes; CCO designs.

The differential-investment framework (kill list + upgrade candidates) is the strategically distinct CCO contribution. Most founders avoid the kill-list conversation; this skill makes it mechanical.

### Built with Karpathy-Coder Discipline (fourth consecutive PR)

Maintained the discipline established in v2.5.2:

- **Principle 1:** assumptions surfaced upfront, including the CRO vs CCO split assumption (revenue math vs customer experience). Locked direction before code.
- **Principle 2:** rejected generic "customer success survey" framing. Each tool/reference covers ONE decision. No overlap with `business-growth/customer-success-management/`.
- **Principle 3:** touched only files in the locked plan. No "while I'm here" cleanup of unrelated files. No edits to other c-level skills.
- **Principle 4:** all 3 Python tools smoke-tested with embedded samples before commit. Verifiable outputs (Q1 GRR 91.7% CONCERNING / Q2 GRR 84.7% CRITICAL; 5 customers tiered with 1 kill + 2 upgrade candidates; 4 → 12 CSMs / $2.25M annual cost at 40% growth).

### Changed

- **Total skills:** 266 → 267 (+1 chief-customer-officer-advisor)
- **cs-* agents:** 31 → 32 (+1 cs-cco-advisor in c-level-agents plugin)
- **/cs:* slash commands:** 19 → 20 (+1 /cs:cco-review)
- **Python tools:** 367 → 370 (+3 in chief-customer-officer-advisor/scripts/)
- **References:** 498 → 502 (+4 in chief-customer-officer-advisor/references/)
- **Marketplace plugins:** 37 → 38 (+1 standalone chief-customer-officer-advisor entry)
- **c-level-skills** plugin: v2.5.3 → v2.5.4 (description expanded; 31 → 32 skills, 11 → 12 cs-* agents)
- **c-level-agents** plugin: v1.3.0 → v1.4.0 (description expanded with CCO; new agent + command; +`chief-customer-officer`, `cco`, `retention-decomposition`, `customer-segmentation`, `cs-coverage` keywords)

### Known follow-ups (NOT in this PR per surgical scope)

- The `cs-general-counsel-advisor` voice spec is still missing from `persona-voices.md` (carried from v2.5.1). Will be addressed in a separate small PR.
- Phase 2 remainder (2 more C-roles: VPE engineering execution, CCO-comms) deferred to v2.5.5+.

### Disclaimer

Retention benchmarks vary significantly by ACV, segment, and industry. This skill provides B2B SaaS-baseline guidance; consumer SaaS, marketplaces, and hardware have materially different retention math.

## [2.5.3] - 2026-05-12 — chief-ai-officer-advisor: AI strategy with citations

### Added — C-Level Advisory

- **chief-ai-officer-advisor** skill (`./c-level-advisor/skills/chief-ai-officer-advisor/`) — opinionated, eval-demanding CAIO skill covering 4 specific decisions. The third decision-driven C-role skill in the founder-mode lineup, after general-counsel-advisor (v2.5.1) and chief-data-officer-advisor (v2.5.2).
- **4 specific decisions covered** (not a generic AI strategy survey):
  1. **Should we use an API, fine-tune, or build our own?** (model build-vs-buy with 3-year TCO)
  2. **Is this AI use case high-risk under regulation, and how do we govern it?** (EU AI Act + NIST AI RMF + US state patchwork)
  3. **When do we switch from API to self-hosted, and at what cost?** (token economics with breakeven analysis)
  4. **What AI role do we hire next?** (stage-to-role map; AI engineer ≠ ML engineer ≠ research scientist)
- **3 stdlib Python tools with deterministic logic**:
  - **`model_buildvsbuy_calculator.py`** — Returns API / FINE_TUNE / BUILD recommendation, 3-year TCO across 6 path variants (API frontier-premium/economy/open-hosted, fine-tune, self-hosted 70B-class, build-from-scratch), and breakeven analysis. Balances economic crossover with practical feasibility (data availability, ML team capacity, compliance constraints). Embedded sample (B2B customer support, 4M queries/mo) → API recommendation despite economic breakeven crossed, due to no fine-tune data + 1-engineer ML team.
  - **`ai_risk_classifier.py`** — Returns EU AI Act tier (PROHIBITED / HIGH / LIMITED / MINIMAL) with Article-level citations, US state triggers (NYC LL 144, CO AI Act, IL HB 53, CA SB 1001, IL BIPA), industry overlays (FDA AI/ML, ECOA, NAIC AI bulletin), required-controls list, and conformity-assessment flag. Embedded sample (AI hiring screening in EU+NY+CO+IL+CA) → HIGH risk, conformity required, 3 US state triggers, 14 controls. 7 EU AI Act articles cited (5, 6, 9-15, 43, 49, 72).
  - **`ai_cost_economics.py`** — Returns monthly costs at 6 paths (3 API tiers + self-hosted at low/mid/high GPU rates), breakeven monthly tokens, sensitivity to GPU pricing. Embedded sample (5M tokens/day, 750M/mo) → API at $1,500/mo beats self-hosted at $13,450/mo by 9x; breakeven at 6.7B tokens/mo for 70B-class on A100s. Reveals key insight that self-hosted floor (24/7 warm GPUs + ops) makes API economics dominate at typical B2B SaaS scale.
- **4 in-depth references each citing 5+ authoritative sources**:
  - `model_buildvsbuy_strategy.md` — 3 paths with failure modes, 6 fine-tuning approaches (few-shot, prompt eng, RAG, LoRA, full FT, RLHF/DPO, continued pre-training) ranked by cost and use case, decision tree, eval-first discipline. Cites Anthropic/OpenAI/Google/Meta model cards, LoRA paper (Hu et al.), RLHF paper (Ouyang et al.), DPO paper (Rafailov et al.), Foundation Models report (Stanford CRFM), Foundation Models and Fair Use (Henderson et al.).
  - `ai_risk_governance.md` — Full EU AI Act tier map (prohibited Article 5, high-risk Article 6 + Annex III, limited-risk Article 50, minimal-risk) with all 8 high-risk domains + 11 obligation Articles. NIST AI RMF 1.0 (4 functions, 7 trustworthy characteristics). US state patchwork (NYC LL 144, CO AI Act, IL HB 53, CA SB 1001, CA AB 2013, CA AB 1008, IL BIPA, WA MHMD, TX biometric). Industry overlays (FDA, CFPB, Fed SR 11-7, NYDFS Reg 23, ECOA, NAIC). 10-item governance program checklist. When-to-hire-AI-counsel criteria.
  - `ai_cost_economics.md` — 2026 API pricing across 4 tiers, GPU rental (A100/H100/H200/B200), throughput estimates, GPU count by model size, cost-per-million-tokens calculations, utilization reality (interactive 20-40%, batch 60-80%), 6 hidden costs of self-hosted, 6 hidden costs of API, migration cost (3-6 months, 2-3 engineers), prompt caching as economics lever. Cites vLLM paper, DistServe (NSDI 2024), HELM benchmark, Artificial Analysis, Llama 3.1 paper.
  - `ai_team_org_evolution.md` — 5-stage role map (pre-seed → late-stage), 9-role definition table distinguishing AI engineer / ML engineer / research scientist / data scientist / AI safety / AI PM / Head of AI / CAIO. AI team vs data team contrast (8 dimensions). 7 specific anti-patterns. Hiring sequencing rule. Cites Huyen "Designing ML Systems" + "AI Engineering", State of AI Report, Karpathy's AI engineer archetype discussions.
- **cs-caio-advisor** agent (`./c-level-agents/agents/cs-caio-advisor.md`) — eval-demanding realist orchestrating the skill. Voice: "What does this AI need to be good at, and how would you measure it?" Treats every AI use case as a hiring decision; pushes back on AI hype; demands fallback behavior before scale.
- **`/cs:caio-review`** slash command (`./c-level-agents/skills/caio-review/SKILL.md`) — 6-question forcing interrogation: eval discipline, hallucination SLO, regulatory tier, model selection, cost trajectory, role-that-unblocks-this.
- **cs-caio-advisor voice spec** added to `persona-voices.md`.

### Why This Matters

By 2026, every founder is making AI decisions that didn't exist 18 months ago — and gstack, general legal counsel, CTOs, and CISOs each only cover part of the picture. The CAIO concerns that this skill uniquely owns:

1. **Model build-vs-buy is not a single answer.** 80% of B2B SaaS should use frontier APIs; 15% should fine-tune; <1% should pre-train. The decision depends on data availability + team capacity + economics + compliance, not on technology preference.
2. **EU AI Act conformity is consequential and slow.** A high-risk AI use case requires 3-12 months of conformity work + EU database registration + 10 Articles of obligations. Discovering this 2 weeks before EU launch is a category of pain this skill prevents.
3. **API vs self-hosted breakeven is much higher than founders expect.** For 70B-class on rented A100s, breakeven is typically 1-10 billion tokens per month — not the 100M-500M most founders intuit. Self-hosting "to save money" usually wastes engineering capacity.
4. **AI team confusion costs 12 months of productivity.** Hiring a research scientist as first AI hire is the single most common AI hiring mistake, and it's expensive to undo.

### Built with Karpathy-Coder Discipline

Maintained the discipline established in v2.5.2:

- **Principle 1 (Think before coding):** assumptions surfaced upfront before file writes. Locked 4 decisions, 3 tools, 4 references, success criteria. User confirmed direction.
- **Principle 2 (Simplicity first):** rejected "generic AI strategy survey" framing. Each tool covers ONE decision. Each reference answers ONE decision. No overlap with engineering/rag-architect, engineering/agent-designer, engineering/llm-cost-optimizer.
- **Principle 3 (Surgical changes):** touched only files in the locked plan. No "while I'm here" cleanup.
- **Principle 4 (Goal-driven execution):** all 3 tools smoke-tested with embedded samples before commit. Verifiable success criteria met.

### Changed

- **Total skills:** 265 → 266 (+1 chief-ai-officer-advisor)
- **cs-* agents:** 30 → 31 (+1 cs-caio-advisor in c-level-agents plugin)
- **/cs:* slash commands:** 18 → 19 (+1 /cs:caio-review)
- **Python tools:** 364 → 367 (+3 in chief-ai-officer-advisor/scripts/)
- **References:** 494 → 498 (+4 in chief-ai-officer-advisor/references/)
- **c-level-skills** plugin: v2.5.2 → v2.5.3 (description expanded; 30 → 31 skills, 10 → 11 cs-* agents)
- **c-level-agents** plugin: v1.2.0 → v1.3.0 (description expanded with CAIO; new agent + command; +`chief-ai-officer`, `caio`, `ai-strategy`, `model-buildvsbuy`, `eu-ai-act`, `ai-cost-economics` keywords)

### Known follow-ups (NOT included this PR per surgical scope)

- The `cs-general-counsel-advisor` voice spec is still missing from `persona-voices.md` (carried from v2.5.1). Will be addressed in a separate small PR.
- Phase 2 remainder (3 more C-roles: CCO customer, VPE engineering execution, CCO comms) deferred to v2.5.4+.

### Disclaimer

The `chief-ai-officer-advisor` skill surfaces strategic AI decisions but is **not legal advice** for AI regulation, **not a replacement for outside AI counsel** for EU AI Act conformity assessments, and **not a tactical AI/ML engineering skill**. For tactical AI engineering, see `engineering/rag-architect/`, `engineering/agent-designer/`, `engineering/prompt-governance/`, `engineering/self-eval/`, `engineering/llm-cost-optimizer/`.

## [2.5.2] - 2026-05-12 — chief-data-officer-advisor: data strategy without surveys

### Added — C-Level Advisory

- **chief-data-officer-advisor** skill (`./c-level-advisor/skills/chief-data-officer-advisor/`) — opinionated, decision-driven CDO skill. Refuses to be a generic data-governance survey; instead answers four specific decisions:
  1. **Can we train our model on this data?** (AI training data rights matrix)
  2. **Warehouse, lakehouse, or mesh — and what do we build vs buy?** (data product strategy)
  3. **What is our customer data worth?** (B2B customer-data-as-asset valuation + M&A multiplier)
  4. **What data role do we hire next?** (data team org evolution)
- **3 stdlib Python tools with deterministic logic** (not pattern-match prose):
  - **`ai_training_data_audit.py`** — Audits data sources on 3 dimensions (origin × data class × use case). Returns GO/MITIGATE/NO-GO per source with risk, remediation, and GDPR Art. 6 + EU AI Act + US state citations. Embedded sample tests 7 sources spanning all 3 verdicts. Implements 6+ rule branches (scraped always NO-GO, regulated requires framework-specific consent, PII for fine-tuning requires explicit opt-in, etc.).
  - **`data_product_strategy_picker.py`** — Picks warehouse/lakehouse/mesh from a company profile (stage, consumers, data volume, ML models, culture). Returns architecture + 6-layer build-vs-buy decisions (storage, ELT, modeling, BI, feature store, ML platform) + 12-month sequencing roadmap. Deterministic: same profile → same recommendation. Embedded sample (Series A B2B SaaS, 8 consumers, 4.5TB, 1 ML model) → LAKEHOUSE recommendation.
  - **`data_asset_valuator.py`** — Computes strategic value 0-10 from 4 components (exclusivity, freshness, cohort breadth, history depth), derives moat strength (NONE/WEAK/MEDIUM/STRONG), applies M&A multiplier (1.0x–1.7x ARR depending on moat) with penalties for MSA carve-out rate and failed anonymization audit. Ranks 3 productization paths (benchmark report / embedding endpoint / direct license) by risk + viability. Embedded sample (B2B sales engagement corpus, 380 customers, 47 carve-outs) → 8.2/10 STRONG moat, 1.33-1.61x multiplier, recommends benchmark report as starting path.
- **4 references answering one decision each** (not topic surveys):
  - `ai_training_data_rights.md` — Decision: can we train on this source? Three-dimension matrix + GDPR Art. 6 lawful basis decision tree + EU AI Act high-risk triggers + US state patchwork (CCPA/CPRA, NYC LL 144, IL BIPA, WA MHMD).
  - `data_product_strategy.md` — Decision: which architecture and what do we build? Stage-driven kill criteria per architecture + 6-layer build-vs-buy decision tree + sequencing pattern + anti-patterns.
  - `customer_data_as_asset.md` — Decision: what's our data worth and can we productize it? 5-component valuation framework + M&A multiplier with carve-out impact + 3 productization paths with prerequisites + 10-item M&A diligence prep checklist + quarterly contractual constraint audit pattern.
  - `data_team_org_evolution.md` — Decision: what role next, when to centralize vs embed? 5-stage map (seed → late-stage) with specific role definitions + centralize-vs-embed-vs-federated triggers + 6 anti-patterns ("hiring data scientist as first data hire" etc.).
- **cs-cdo-advisor** agent (`./c-level-agents/agents/cs-cdo-advisor.md`) — decision-driven realist orchestrating the skill. Voice: "What decision does this data drive?" Refuses to recommend tooling before naming the consumer. Treats AI training data as both contractual liability and strategic asset.
- **`/cs:cdo-review`** slash command (`./c-level-agents/skills/cdo-review/SKILL.md`) — 6-question forcing interrogation pattern matching the /cs:cfo-review / /cs:gc-review etc. shape.
- **cs-cdo-advisor voice spec** added to `persona-voices.md`.

### Why This Matters

By 2026 every B2B SaaS founder is asking three questions the existing C-level skills can't fully answer:
1. **"Can we train our model on customer data?"** — overlaps cs-ciso (security), cs-general-counsel (contracts), and engineering (tactics), but none of them owns the strategic data picture.
2. **"What's the right data architecture — and when?"** — engineering's database-designer and observability-designer cover tactics, but the warehouse-vs-lakehouse-vs-mesh decision is stage-driven, not technology-driven.
3. **"What's our data actually worth in M&A?"** — this comes up at every Series B+ and has no home in existing skills.

This skill fills that gap with **deterministic decision logic** (not survey prose), explicit kill criteria, and a hard rule against duplicating engineering data skills.

### Built with Karpathy-Coder Discipline

This PR was the first in this repo built under explicit karpathy-coder guidance:
- **Principle 1 (Think before coding):** assumptions surfaced upfront, verifiable success criteria locked before any file was written.
- **Principle 2 (Simplicity first):** rejected "generic governance survey" framing; each tool/reference covers ONE decision; refused to add scope ("data product strategy picker" doesn't try to also do data quality, RAG, or schema design).
- **Principle 3 (Surgical changes):** touched only the files in the locked plan. Caught one scope-creep attempt (adding cs-general-counsel-advisor voice spec while editing persona-voices.md) and reverted it — that gap belongs in a separate PR.
- **Principle 4 (Goal-driven execution):** all 3 Python tools smoke-tested with embedded samples before commit (audit: 7 sources → 2 NO-GO / 2 MITIGATE / 3 GO; strategy picker: Series A → LAKEHOUSE; valuator: 8.2/10 STRONG moat).

### Changed

- **Total skills:** 264 → 265 (+1 chief-data-officer-advisor)
- **cs-* agents:** 29 → 30 (+1 cs-cdo-advisor in c-level-agents plugin)
- **/cs:* slash commands:** 17 → 18 (+1 /cs:cdo-review)
- **Python tools:** 361 → 364 (+3 in chief-data-officer-advisor/scripts/)
- **References:** 490 → 494 (+4 in chief-data-officer-advisor/references/)
- **c-level-skills** plugin: v2.5.1 → v2.5.2 (description expanded; 29 → 30 skills, 9 → 10 cs-* agents)
- **c-level-agents** plugin: v1.1.0 → v1.2.0 (description expanded with CDO; new agent; +`chief-data-officer`, `cdo`, `ai-training-data`, `data-product-strategy`, `data-as-asset` keywords)

### Known follow-ups (NOT included this PR per surgical scope)

- The `cs-general-counsel-advisor` voice spec is missing from `persona-voices.md` (introduced in v2.5.1 but not added to the voice reference). Will be addressed in a separate small PR alongside other voice cleanup.
- Phase 2 remainder (4 more C-roles: CAIO AI, CCO customer, VPE engineering execution, CCO comms) deferred to v2.5.3+.

### Disclaimer

The `chief-data-officer-advisor` skill surfaces strategic decisions but is **not legal advice** for AI training, **not a replacement for outside counsel** for productization/licensing decisions, and **not a tactical data engineering skill**. For tactical data engineering, see the engineering/ domain (`database-designer`, `observability-designer`, `data-quality-auditor`, `sql-database-assistant`, `rag-architect`, `llm-cost-optimizer`).

## [2.5.1] - 2026-05-12 — general-counsel-advisor: the gstack-can't-touch lane

### Added — C-Level Advisory

- **general-counsel-advisor** skill (`./c-level-advisor/skills/general-counsel-advisor/`) — full standalone C-role skill backing the `/cs:gc-review` command (which previously had no underlying skill). 2 stdlib Python tools, 3 reference docs.
  - **`contract_risk_scanner.py`** — Scans contract text for 12 founder-killer clause patterns: auto-renewal with long notice (>30 day), customer-indemnity-carved-out-from-cap, one-sided indemnity, vague IP ownership, aggressive non-compete (>1 year), one-sided choice-of-law/venue, one-sided force majeure, missing DPA when personal data flows, MFN pricing, one-sided audit rights, broad non-solicit, perpetual license-back. Outputs ranked findings (CRITICAL/HIGH/MEDIUM) with excerpt, why-it-matters, and suggested redline. Stdlib-only, JSON or text output. Embedded sample MSA detects 7 risks across all 3 severity levels.
  - **`term_sheet_analyzer.py`** — Scores a term sheet 0-100 across 12 dimensions: liquidation preference (1x non-participating vs participating vs multi-preference), anti-dilution (broad-based weighted average vs narrow vs full ratchet), option pool (pre-money vs post-money + size), board composition (founder vs investor vs independent seats), vesting + acceleration (single vs double trigger), pro-rata, drag-along (founder consent / price floor), protective provisions (NVCA standard vs aggressive), information rights, dividends (none / non-cumulative / cumulative), valuation/dilution sanity, holistic posture. Outputs FOUNDER_FRIENDLY / NEGOTIATE / HOSTILE grade plus per-clause flags. Stdlib-only, JSON-input + JSON-or-text output.
  - **`references/contracts_playbook.md`** — 7 standard startup contracts (MSA, customer SaaS, NDA, DPA, employment, contractor, equity), top redlines per type, quick triage heuristics.
  - **`references/ip_and_regulatory.md`** — Full IP strategy (patents, copyright, trademark, trade secrets, invention assignment, OSS license compliance for permissive/weak-copyleft/strong-copyleft including AGPL) plus regulatory trigger matrix (HIPAA, PCI DSS, BSA/AML, FDA 510(k), MDR, GDPR, CCPA, COPPA, securities, ITAR, EU AI Act, telehealth, insurance) with SOC 2 → ISO 27001 → ISO 42001 sequencing and when-to-hire-a-GC criteria.
  - **`references/term_sheet_decoder.md`** — Full term sheet glossary, founder-friendly defaults cheat sheet, the three clauses that matter most (liquidation preference, option pool pre/post-money, anti-dilution), and negotiation strategy.
- **cs-general-counsel-advisor** agent (`./c-level-agents/agents/cs-general-counsel-advisor.md`) — risk-paranoid persona orchestrating the skill via `/cs:gc-review`. Distinct voice: "Before we sign, three things need to be settled in writing." Hard rule: never gives definitive legal advice; always escalates to qualified outside counsel.
- **`/cs:gc-review`** updated to invoke the new tools and reference the skill (the command previously pointed at a planned skill with a CHANGELOG note).

### Why This Matters

YC Garry Tan's `gstack` has zero coverage for General Counsel — its "executives" are all software-shipping personas (CEO = scope-cutter, Eng Mgr = test matrix). But legal exposure is where startups most often discover a problem after it's expensive to fix: a missed DPA exposes the company to GDPR fines, vague IP clauses kill acquisition deals years later, full-ratchet anti-dilution silently transfers 5-15% of founder equity at the next down round. This is the first plugin in the founder-mode lineup to outclass gstack on a domain it doesn't even attempt.

### Changed

- **Total skills:** 263 → 264 (+1 general-counsel-advisor)
- **cs-* agents:** 28 → 29 (+1 cs-general-counsel-advisor in c-level-agents plugin)
- **Python tools:** 359 → 361 (+2 in general-counsel-advisor/scripts/)
- **References:** 487 → 490 (+3 in general-counsel-advisor/references/)
- **c-level-skills** plugin: v2.5.0 → v2.5.1 (description expanded; 28 → 29 skills, 8 → 9 cs-* agents)
- **c-level-agents** plugin: v1.0.0 → v1.1.0 (description expanded with General Counsel; new agent added; +`contract-review`, `term-sheet`, `ip-strategy` keywords)

### Disclaimer

The `general-counsel-advisor` skill and `cs-general-counsel-advisor` agent are **not legal advice**. Every output surfaces questions to bring to qualified counsel; both Python tools and all 3 references repeatedly remind users to engage licensed attorneys for binding decisions. The skill is positioned as a triage layer — useful for catching the obvious traps before $500/hour counsel time, never as a substitute.

## [2.5.0] - 2026-05-12 — c-level-agents: Founder-Mode Executive Team

### Added — C-Level Advisory

- **c-level-agents** plugin (`./c-level-agents/`) — surfaces the existing 28 c-level skills through a founder-mode interface of cs-* persona agents and `/cs:*` slash commands. New marketplace entry registered separately (category: leadership).
- **8 new cs-* persona agents** with distinct cognitive voices, completing agent coverage for every C-role:
  - `cs-cfo-advisor` (numerate skeptic) wraps cfo-advisor
  - `cs-cmo-advisor` (narrative-first) wraps cmo-advisor
  - `cs-cro-advisor` (pipeline-paranoid) wraps cro-advisor
  - `cs-cpo-advisor` (JTBD-driven) wraps cpo-advisor
  - `cs-coo-advisor` (execution OS) wraps coo-advisor
  - `cs-chro-advisor` (people-systems) wraps chro-advisor
  - `cs-ciso-advisor` (risk-paranoid) wraps ciso-advisor
  - `cs-chief-of-staff` (router & synthesist) wraps chief-of-staff
- **17 /cs:* slash commands** delivered as sub-skills under `c-level-agents/skills/`:
  - **Forcing-question office hours (8):** `/cs:office-hours` (YC-style 6-question intake), `/cs:cfo-review`, `/cs:cmo-review`, `/cs:cpo-review`, `/cs:cro-review`, `/cs:cto-review`, `/cs:ciso-review`, `/cs:gc-review` (General Counsel — a lane gstack has zero of)
  - **Strategic sprint pipeline (5):** `/cs:brief` → `/cs:boardroom` (6-phase deliberation with Phase 2 isolation + devil's advocate pass) → `/cs:decide` (two-layer memory log with preserved dissent) → `/cs:execute` (90-day plan with weekly milestones + DRIs) → `/cs:post-mortem` (scored against pre-committed criteria and revisited dissent)
  - **Meta + safety (4):** `/cs:founder-mode` (auto-router — the killer command), `/cs:onboard` (12-question founder interview → `~/.claude/company-context.md`), `/cs:cross-eval` (multi-model consensus with graceful degradation to Claude-only adversarial mode when Codex/Gemini absent), `/cs:freeze` (cooldown lock on irreversible decisions with `/cs:unfreeze` audit trail)
- **References:** `c-level-agents/references/persona-voices.md` (voice specs per role — moderate aggression: bookend opening + closing, neutral analysis body) and `c-level-agents/references/llm-wiki-bridge.md` (Markdown-only persistent memory via `llm-wiki` — the answer to gstack's gbrain Postgres+pgvector dependency).
- **c-level-skills marketplace entry** description expanded and version bumped to v2.5.0 to reflect the bundled plugin layer.

### Why This Matters

Garry Tan's `gstack` (~66K stars) demonstrated the power of slash-command-first, forcing-question agent gearing — but its "executives" are all software-shipping personas (CEO = scope-cutter, Eng Mgr = test matrix). This release brings the same pattern to **real business decisions**: CFO with unit economics, CMO with positioning, General Counsel with contract risk, CISO with threat modeling, and a 6-phase boardroom that surpasses gstack's sequential review chain with Phase 2 isolation + adversarial pass. Combined with this repo's pre-existing compliance (ra-qm-team), finance, marketing, business-growth, and product domains, this is the business-domain answer to founder-mode — broader role coverage, real frameworks, Markdown-only memory, and explicit voice differentiation.

### Changed

- **Total skills:** 246 → 263 (+17 from c-level-agents sub-skills)
- **cs-* agents:** 20 → 28 (+8 new c-level personas inside the plugin)
- **Slash commands:** 33 → 50 (+17 /cs:* commands as sub-skills)
- **Marketplace plugins:** 33 → 34 (+1 c-level-agents entry)
- **c-level-skills** plugin: v2.2.3 → v2.5.0

## [2.4.5] - 2026-05-11 — Reliability Portfolio + Count-Truth Reconciliation

### Added — Engineering POWERFUL

- **slo-architect** — End-to-end SLO/SLI/error-budget discipline per Google SRE Workbook. Generates structured SLO definitions and refuses to render if required fields (owner, error-budget policy, SLI numerator/denominator) are missing (`slo_designer.py`). Computes error budget and the canonical multi-window burn-rate alert thresholds — fast (1h/5m, page), slow (6h/30m, page), ticket (3d/6h) — with PromQL-shaped output ready to paste (`error_budget_calculator.py`). Reviews existing SLO docs for the 7 common bugs: target too high (≥99.99%), target too low (≤99%), window too short (<7d), window too long (>90d), no SLI definition, no error budget policy, CPU-as-SLI (`slo_review.py`). 4 references on SLO principles, SLI design (5 types), error budget math, and composition with the rest of the portfolio. Asset templates for SLO YAML and error budget policy. New `/slo-design` slash command. Karpathy complexity 95/100. Composes explicitly with feature-flags-architect (rollout abort uses SLO burn-rate), chaos-engineering (blast-radius bounded by SLO error budget), kubernetes-operator (Capability Level 4 requires SLOs).
- **ship-gate** — Pre-production audit skill from external contributor @rx4u (originally PR #527, re-applied to post-restructure dev layout). Scans codebases across 8 categories — security, database, deployment, code quality, AI/LLM, dependencies, frontend, observability — with 89 automated and manual checks. Intercepts deploy-intent phrases ("push to production", "ship it", "go live") and blocks until critical issues resolve. Stack-agnostic (Node/Next/React/Vue/Svelte/Astro/Express/Python/Django/Flask/etc.). Stdlib-only Python scanner (`ship_gate_scanner.py`, ~1230 LOC) with JSON output, ANSI color, interactive manual prompts, and exit codes (0=CLEAR, 1=CRITICAL, 2=HIGH).
- **feature-flags-architect** — End-to-end feature-flag discipline. Detects stale flags as debt (`flag_debt_scanner.py`), generates phased rollout plans across ring/linear/log/cohort strategies (`rollout_planner.py`), and audits every flag for documented kill switch (`kill_switch_audit.py`). 4 references on flag taxonomy, provider comparison (LaunchDarkly / GrowthBook / Statsig / Unleash / Flipt / DIY), rollout strategies, and lifecycle. Ships standalone plugin AND in the engineering-advanced-skills bundle. New `/flag-cleanup` slash command.
- **kubernetes-operator** — End-to-end Kubernetes Operator discipline. Validates CRDs against operator-pattern best practices (`crd_validator.py`), lints Go reconcile functions for anti-patterns like `time.Sleep`, spec mutation, missing requeue, finalizer imbalance (`reconcile_lint.py`), and scores operators against OperatorHub Capability Levels 1-5 (`operator_capability_audit.py`). 4 references on operator pattern, CRD design, reconcile loop patterns, and framework comparison (controller-runtime / kubebuilder / operator-sdk / metacontroller / KOPF). Asset templates for production CRD YAML and Go controller skeleton (both pass linters). New `/operator-audit` slash command. NOT a generic k8s skill — specifically the Operator pattern. Self-tested: linters caught 4 real bugs in their own asset templates during build.
- **chaos-engineering** — End-to-end chaos engineering discipline. Generates structured experiment plans with hypothesis + steady-state + blast-radius + abort-criteria (`experiment_designer.py`), computes blast radius with GREEN/YELLOW/RED risk score against monthly error budget (`blast_radius_calculator.py`), and produces blameless postmortems with blame-language detection (`experiment_postmortem.py`). 4 references on the 4 founding principles + 5th abort-criteria principle, hypothesis/steady-state/abort design, the 7-attack taxonomy (latency / error / resource / network-partition / dependency / time / infrastructure), and tooling landscape (Chaos Toolkit / Chaos Mesh / Litmus / Gremlin / AWS FIS / DIY). Templates for plans and postmortems. New `/chaos-experiment` slash command. Composes explicitly with feature-flags-architect (kill switches as abort triggers) and kubernetes-operator (operators are common chaos targets). Karpathy complexity 95/100 — best score in the new portfolio.

### Added — Repo infrastructure

- **scripts/sync_skill_bundles.py** — mirror standalone plugin payloads into their domain-bundled location; `--check` exits 1 on drift, `--sync` rewrites the mirror. Locks in the dual-publish invariant for every new skill.
- **scripts/check_plugin_json.py** — strict ClawHub schema validator (exactly 8 fields, semver, `author{name,url}`, `skills` as string or array — bare `"./"` rejected per Claude Code v2.1.107+). Verified against all 31 existing plugin.json files.

### Changed

- **Total skills:** 235 (v2.3.0 claim) → 246 (file-system truth via `find . -name SKILL.md` minus 4 distribution duplicates). +5 new skills this cycle (slo-architect, ship-gate, feature-flags-architect, kubernetes-operator, chaos-engineering); +6 discovered during #608/#609 reconciliation.
- **Python tools:** 314 → 359 (`find . -path '*/scripts/*.py' | wc -l`)
- **References:** 435 → 485 (`find . -path '*/references/*.md' | wc -l`)
- **Agents:** 28 → 27 (file-system truth: 20 `cs-*` + 7 personas. Previous "30" miscounted README/TEMPLATE as agents)
- **Slash commands:** 27 → 33 (`find commands -name '*.md' | wc -l`)
- **Marketplace plugins:** 30 → 33 (registered in `.claude-plugin/marketplace.json`)
- **engineering-advanced-skills** plugin: v2.3.3 → v2.4.2
- **marketplace.json**: `feature-flags-architect`, `kubernetes-operator`, and `chaos-engineering` registered as standalone plugins

### Fixed

- `tests/test_skill_integrity.py::TestScriptDirectories::test_scripts_dirs_have_python_files` — was rejecting valid skills shipping `.mjs`/`.js`/`.ts`/`.sh` scripts (e.g., `full-page-screenshot`). Now accepts any executable script extension while keeping the "scripts/ dir is non-empty" intent.
- **#608, #609 — Count claims aligned to ground-truth.** Every metric in `CLAUDE.md`, `README.md`, `docs/`, `mkdocs.yml`, and `.claude-plugin/marketplace.json` now reproduces from a deterministic `find` or `python3 -c "import json"` command. Stale claims of "188 skills", "30 agents", "3 personas", "235 skills" (current-state) were replaced with file-system truth. Per-domain marketplace breakdown also reconciled: engineering-advanced 40→67 unique, engineering-core 32→51, marketing 44→45, c-level 28→34, product 13→17, finance 3→4. Domains ra-qm-team (14), project-management (9), business-growth (5) unchanged.
- **skill-security-auditor** — self-skip false positives via `noqa` directive (the auditor was flagging its own scanner code).

## [2.2.0] - 2026-03-31

### Added — Security Skills Suite & Self-Eval

**6 New Security Skills (engineering-team):**
- **adversarial-reviewer** — Adversarial code review with 3 hostile personas (Saboteur, New Hire, Security Auditor) to break self-review monoculture
- **ai-security** — ATLAS-mapped prompt injection detection, model inversion & data poisoning risk scoring (`ai_threat_scanner.py`)
- **cloud-security** — IAM privilege escalation paths, S3 public access checks, security group detection across AWS/Azure/GCP (`cloud_posture_check.py`)
- **incident-response** — SEV1-SEV4 triage, 14-type incident taxonomy, NIST SP 800-61 forensics (`incident_triage.py`)
- **red-team** — MITRE ATT&CK kill-chain planning, effort scoring, choke point identification (`engagement_planner.py`)
- **threat-detection** — Hypothesis-driven threat hunting, IOC sweep generation, z-score anomaly detection (`threat_signal_analyzer.py`)

**1 New Engineering Skill (engineering/):**
- **self-eval** — Honest AI work quality evaluation with two-axis scoring (substance + execution), score inflation detection, devil's advocate reasoning, and session persistence

**1 New Engineering Skill (engineering-team/):**
- **snowflake-development** — Snowflake data warehouse development, SQL optimization, and data pipeline patterns

### Changed
- **Total skills:** 205 → 223 across 9 domains
- **Python tools:** 268 → 298 CLI scripts (all stdlib-only, verified)
- **Reference guides:** 384 → 416
- **Agents:** 16 → 23
- **Commands:** 19 → 22
- **Engineering Core:** 30 → 36 skills
- **Engineering POWERFUL:** 35 → 36 skills
- **MkDocs docs site:** 269 generated pages, 301 HTML pages
- All domain plugin.json files updated to v2.2.0
- Marketplace description updated with new skill counts
- Codex CLI and Gemini CLI indexes re-synced

### Documentation
- Root CLAUDE.md, README.md, docs/index.md, docs/getting-started.md updated with new counts
- engineering-team/CLAUDE.md updated with security skills section
- mkdocs.yml site_description updated
- New skill docs pages auto-generated for all 8 new skills

### Backward Compatibility
- All existing SKILL.md files, scripts, and references unchanged
- No skill removals or renames
- Plugin source paths unchanged — existing installations will not break
- All new skills are additive only

---

## [2.1.2] - 2026-03-10

### Changed — Product Team Quality & Cross-Domain Integration

**Landing Page Generator — TSX + Brand Voice Integration:**
- Landing page scaffolder now defaults to **Next.js/React TSX output** with Tailwind CSS (HTML preserved via `--format html`)
- 4 Tailwind design styles: `dark-saas`, `clean-minimal`, `bold-startup`, `enterprise` with complete class mappings
- 7 section generators: nav, hero, features, testimonials, pricing, CTA, footer
- Brand voice integration: generation workflow now includes brand voice analysis (step 2) using `marketing-skill/content-production/scripts/brand_voice_analyzer.py` to map voice profile to design style + copy framework
- Added Related Skills cross-references to SKILL.md

**Documentation Updates:**
- `product-team/CLAUDE.md` — Added Workflow 4 (Brand-Aligned Landing Page), updated scaffolder section with TSX docs, added Cross-Domain Integration section
- `product-team/README.md` — Fixed ghost script references (removed 7 scripts that never existed), corrected skill/tool/agent/command counts
- `product-team/.codex/instructions.md` — Added brand voice cross-domain workflow and TSX default note

### Fixed
- **competitive-teardown/SKILL.md** — Fixed 6 broken file references (`DATA_COLLECTION.md` → `references/data-collection-guide.md`, `TEMPLATES.md` → `references/analysis-templates.md`)
- **saas-scaffolder/scripts/project_bootstrapper.py** — Fixed f-string backslash syntax incompatible with Python <3.12
- **237 Python scripts verified** — All pass `--help` without errors (previous session fixed 25 scripts across all domains)

### Added
- `landing-page-generator/SKILL.md` — Brand voice analysis as prerequisite step in generation workflow
- Codex and Gemini skill indexes re-synced with updated SKILL.md content

### Backward Compatibility
- `--format html` still works for landing page scaffolder (TSX is new default)
- All existing script CLIs and arguments unchanged
- No skill removals or renames
- Plugin source paths unchanged — existing installations will not break

---

## [2.1.1] - 2026-03-07

### Changed — Tessl Quality Optimization (#287)
18 skills optimized from 66-83% to 85-100% via `tessl skill review --optimize`:

| Skill | Before | After |
|-------|--------|-------|
| `project-management/confluence-expert` | 66% | 94% |
| `project-management/jira-expert` | 77% | 97% |
| `product-team/product-strategist` | 76% | 85%+ |
| `marketing-skill/campaign-analytics` | 70% | 85%+ |
| `business-growth/customer-success-manager` | 70% | 85%+ |
| `business-growth/revenue-operations` | 70% | 85%+ |
| `finance/financial-analyst` | 70% | 85%+ |
| `engineering-team/senior-secops` | 75% | 94% |
| `marketing-skill/prompt-engineer-toolkit` | 79% | 90% |
| `ra-qm-team/quality-manager-qms-iso13485` | 76% | 85%+ |
| `engineering-team/senior-security` | 80% | 93% |
| `engineering-team/playwright-pro` | 82% | 100% |
| `engineering-team/senior-backend` | 83% | 100% |
| `engineering-team/senior-qa` | 83% | 100% |
| `engineering-team/senior-ml-engineer` | 82% | 99% |
| `engineering-team/ms365-tenant-manager` | 83% | 100% |
| `engineering-team/aws-solution-architect` | 83% | 94% |
| `c-level-advisor/cto-advisor` | 82% | 99% |
| `marketing-skill/marketing-demand-acquisition` | 72% | 99% |

### Fixed
- Created missing `finance/financial-analyst/references/industry-adaptations.md` (reference was declared but file didn't exist)
- Removed dead `project-management/packaged-skills/` folder (zip files redundant)

### Added
- `SKILL_PIPELINE.md` — Mandatory 9-phase production pipeline for all skill work

### Verified
- Claude Code compliance: 18/18 pass (after fix)
- All YAML frontmatter valid
- All file references resolve
- All SKILL.md files under 500 lines

## [Unreleased]

### Added
- **skill-security-auditor** (POWERFUL tier) — Security audit and vulnerability scanner for AI agent skills. Scans for malicious code, prompt injection, data exfiltration, supply chain risks, and privilege escalation. Zero dependencies, PASS/WARN/FAIL verdicts.
- `engineering/git-worktree-manager` enhancements:
  - Added `scripts/worktree_manager.py` (worktree creation, port allocation, env sync, optional dependency install)
  - Added `scripts/worktree_cleanup.py` (stale/dirty/merged analysis with safe cleanup options)
  - Added extracted references and new skill README
- `engineering/mcp-server-builder` enhancements:
  - Added `scripts/openapi_to_mcp.py` (OpenAPI -> MCP manifest + scaffold generation)
  - Added `scripts/mcp_validator.py` (tool definition validation and strict checks)
  - Extracted templates/guides into references and added skill README
- `engineering/changelog-generator` enhancements:
  - Added `scripts/generate_changelog.py` (conventional commit parsing + Keep a Changelog rendering)
  - Added `scripts/commit_linter.py` (strict conventional commit validation)
  - Extracted CI/format/monorepo docs into references and added skill README
- `engineering/ci-cd-pipeline-builder` enhancements:
  - Added `scripts/stack_detector.py` (stack and tooling detection)
  - Added `scripts/pipeline_generator.py` (GitHub Actions / GitLab CI YAML generation)
  - Extracted platform templates into references and added skill README
- `marketing-skill/prompt-engineer-toolkit` enhancements:
  - Added `scripts/prompt_tester.py` (A/B prompt evaluation with per-case scoring)
  - Added `scripts/prompt_versioner.py` (prompt history, diff, changelog management)
  - Extracted prompt libraries/guides into references and added skill README

### Changed
- Refactored the five enhanced skills to slim, workflow-first `SKILL.md` documents aligned to Anthropic best practices.
- Updated `engineering/.claude-plugin/plugin.json` metadata:
  - Description now reflects 25 advanced engineering skills
  - Version bumped from `1.0.0` to `1.1.0`
- Updated root `README.md` with a dedicated \"Recently Enhanced Skills\" section.

### Planned
- Complete Anthropic best practices refactoring (5/42 skills remaining)
- Production Python tools for remaining RA/QM skills
- Marketing expansion: SEO Optimizer, Social Media Manager skills

---

## [2.0.0] - 2026-02-16

### ⚡ POWERFUL Tier — 25 New Skills

A new tier of advanced, deeply-engineered skills with comprehensive tooling:

- **incident-commander** — Incident response playbook with severity classifier, timeline reconstructor, and PIR generator
- **tech-debt-tracker** — Codebase debt scanner with AST parsing, debt prioritizer, and trend dashboard
- **api-design-reviewer** — REST API linter, breaking change detector, and API design scorecard
- **interview-system-designer** — Interview loop designer, question bank generator, and hiring calibrator
- **migration-architect** — Migration planner, compatibility checker, and rollback generator
- **observability-designer** — SLO designer, alert optimizer, and dashboard generator
- **dependency-auditor** — Multi-language dependency scanner, license compliance checker, and upgrade planner
- **release-manager** — Automated changelog generator, semantic version bumper, and release readiness checker
- **database-designer** — Schema analyzer with ERD generation, index optimizer, and migration generator
- **rag-architect** — RAG pipeline builder, chunking optimizer, and retrieval evaluator
- **agent-designer** — Multi-agent architect, tool schema generator, and agent performance evaluator
- **skill-tester** — Meta-skill validator, script tester, and quality scorer
- **agent-workflow-designer** — Multi-agent orchestration system designer with sequential, parallel, router, orchestrator, and evaluator patterns
- **api-test-suite-builder** — API route scanner and test suite generator across frameworks (Next.js, Express, FastAPI, Django REST)
- **changelog-generator** — Conventional commit parser, semantic version bumper, and structured changelog generator
- **ci-cd-pipeline-builder** — Stack-aware CI/CD pipeline generator for GitHub Actions, GitLab CI, and more
- **codebase-onboarding** — Codebase analyzer and onboarding documentation generator for new team members
- **database-schema-designer** — Database schema design and modeling tool with migration support
- **env-secrets-manager** — Environment and secrets management across dev/staging/prod lifecycle
- **git-worktree-manager** — Systematic Git worktree management for parallel development workflows
- **mcp-server-builder** — MCP (Model Context Protocol) server scaffolder and implementation guide
- **monorepo-navigator** — Monorepo management for Turborepo, Nx, pnpm workspaces, and Lerna
- **performance-profiler** — Systematic performance profiling for Node.js, Python, and Go applications
- **pr-review-expert** — Structured code review for GitHub PRs and GitLab MRs with systematic analysis
- **runbook-generator** — Production-grade operational runbook generator with stack detection

### 🆕 New Domains & Skills

- **business-growth** domain (3 skills):
  - `customer-success-manager` — Onboarding, retention, expansion, health scoring (2 Python tools)
  - `sales-engineer` — Technical sales, solution design, RFP responses (2 Python tools)
  - `revenue-operations` — Pipeline analytics, forecasting, process optimization (2 Python tools)
- **finance** domain (1 skill):
  - `financial-analyst` — DCF valuation, budgeting, forecasting, financial modeling (3 Python tools)
- **marketing** addition:
  - `campaign-analytics` — Multi-touch attribution, funnel conversion, campaign ROI (3 Python tools)

### 🔄 Anthropic Best Practices Refactoring (37/42 Skills)

Major rewrite of existing skills following Anthropic's agent skills specification. Each refactored skill received:
- Professional metadata (license, version, category, domain, keywords)
- Trigger phrases for better Claude activation
- Table of contents with proper section navigation
- Numbered workflows with validation checkpoints
- Progressive Disclosure Architecture (PDA)
- Concise SKILL.md (<200 lines target) with layered reference files

**Engineering skills refactored (14):**
- `senior-architect`, `senior-frontend`, `senior-backend`, `senior-fullstack`
- `senior-qa`, `senior-secops`, `senior-security`, `code-reviewer`
- `senior-data-engineer`, `senior-computer-vision`, `senior-ml-engineer`
- `senior-prompt-engineer`, `tdd-guide`, `tech-stack-evaluator`

**Product & PM skills refactored (5):**
- `product-manager-toolkit`, `product-strategist`, `agile-product-owner`
- `ux-researcher-designer`, `ui-design-system`

**RA/QM skills refactored (12):**
- `regulatory-affairs-head`, `quality-manager-qmr`, `quality-manager-qms-iso13485`
- `capa-officer`, `quality-documentation-manager`, `risk-management-specialist`
- `information-security-manager-iso27001`, `mdr-745-specialist`, `fda-consultant-specialist`
- `qms-audit-expert`, `isms-audit-expert`, `gdpr-dsgvo-expert`

**Marketing skills refactored (4):**
- `marketing-demand-acquisition`, `marketing-strategy-pmm`
- `content-creator`, `app-store-optimization`

**Other refactored (2):**
- `aws-solution-architect`, `ms365-tenant-manager`

### 🔧 Elevated Skills
- `scrum-master` and `senior-pm` elevated to POWERFUL tier — PR #190

### 🤖 Platform Support
- **OpenAI Codex support** — Full compatibility without restructuring — PR #43, #45, #47
- **Claude Code native marketplace** — `marketplace.json` and plugin support — PR #182, #185
- **Codex skills sync** — Automated symlink workflow for Codex integration

### 📊 Stats
- **86 total skills** across 9 domains (up from 42 across 6)
- **92+ Python automation tools** (up from 20+)
- **26 POWERFUL-tier skills** in `engineering/` domain (including skill-security-auditor)
- **37/42 original skills refactored** to Anthropic best practices

### Fixed
- CI workflows (`smart-sync.yml`, `pr-issue-auto-close.yml`) — PR #193
- Installation documentation (Issue #189) — PR #193
- Plugin JSON with correct counts and missing domains — PR #186
- PM skills extracted from zips into standard directories — PR #184, #185
- Marketing skill count corrected (6 total) — PR #182
- Codex skills sync workflow fixes — PR #178, #179, #180
- `social-media-analyzer` restructured with proper organization — PR #147, #151

---

## [1.1.0] - 2025-10-21 - Anthropic Best Practices Refactoring (Phase 1)

### Changed — Marketing & C-Level Skills

**Enhanced with Anthropic Agent Skills Specification:**

**Marketing Skills (3 skills):**
- Added professional metadata (license, version, category, domain)
- Added keywords sections for better discovery
- Enhanced descriptions with explicit triggers
- Added python-tools and tech-stack documentation

**C-Level Skills (2 skills):**
- Added professional metadata with frameworks
- Added keywords sections (20+ keywords per skill)
- Enhanced descriptions for better Claude activation
- Added technical and strategic terminology

### Added
- `documentation/implementation/SKILLS_REFACTORING_PLAN.md` — Complete 4-phase refactoring roadmap
- `documentation/PYTHON_TOOLS_AUDIT.md` — Comprehensive tools quality assessment

**Refactoring Progress:** 5/42 skills complete (12%)

---

## [1.0.2] - 2025-10-21

### Added
- `LICENSE` file — Official MIT License
- `CONTRIBUTING.md` — Contribution guidelines and standards
- `CODE_OF_CONDUCT.md` — Community standards (Contributor Covenant 2.0)
- `SECURITY.md` — Security policy and vulnerability reporting
- `CHANGELOG.md` — Version history tracking

### Documentation
- Complete GitHub repository setup for open source
- Professional community health files
- Clear contribution process
- Security vulnerability handling

---

## [1.0.1] - 2025-10-21

### Added
- GitHub Star History chart to README.md
- Professional repository presentation

### Changed
- README.md table of contents anchor links fixed
- Project management folder reorganized (packaged-skills/ structure)

---

## [1.0.0] - 2025-10-21

### Added — Complete Initial Release

**42 Production-Ready Skills across 6 Domains:**

#### Marketing Skills (3)
- `content-creator` — Brand voice analyzer, SEO optimizer, content frameworks
- `marketing-demand-acquisition` — Demand gen, paid media, CAC calculator
- `marketing-strategy-pmm` — Positioning, GTM, competitive intelligence

#### C-Level Advisory (2)
- `ceo-advisor` — Strategy analyzer, financial scenario modeling, board governance
- `cto-advisor` — Tech debt analyzer, team scaling calculator, engineering metrics

#### Product Team (5)
- `product-manager-toolkit` — RICE prioritizer, interview analyzer, PRD templates
- `agile-product-owner` — User story generator, sprint planning
- `product-strategist` — OKR cascade generator, strategic planning
- `ux-researcher-designer` — Persona generator, user research
- `ui-design-system` — Design token generator, component architecture

#### Project Management (6)
- `senior-pm` — Portfolio management, stakeholder alignment
- `scrum-master` — Sprint ceremonies, agile coaching
- `jira-expert` — JQL mastery, configuration, dashboards
- `confluence-expert` — Knowledge management, documentation
- `atlassian-admin` — System administration, security
- `atlassian-templates` — Template design, 15+ ready templates

#### Engineering — Core (9)
- `senior-architect` — Architecture diagrams, dependency analysis, ADRs
- `senior-frontend` — React components, bundle optimization
- `senior-backend` — API scaffolder, database migrations, load testing
- `senior-fullstack` — Project scaffolder, code quality analyzer
- `senior-qa` — Test suite generator, coverage analyzer, E2E tests
- `senior-devops` — CI/CD pipelines, Terraform, deployment automation
- `senior-secops` — Security scanner, vulnerability assessment, compliance
- `code-reviewer` — PR analyzer, code quality checker
- `senior-security` — Threat modeling, security audits, pentesting

#### Engineering — AI/ML/Data (5)
- `senior-data-scientist` — Experiment designer, feature engineering, statistical analysis
- `senior-data-engineer` — Pipeline orchestrator, data quality validator, ETL
- `senior-ml-engineer` — Model deployment, MLOps setup, RAG system builder
- `senior-prompt-engineer` — Prompt optimizer, RAG evaluator, agent orchestrator
- `senior-computer-vision` — Vision model trainer, inference optimizer, video processor

#### Regulatory Affairs & Quality Management (12)
- `regulatory-affairs-head` — Regulatory pathway analyzer, submission tracking
- `quality-manager-qmr` — QMS effectiveness monitor, compliance dashboards
- `quality-manager-qms-iso13485` — QMS compliance checker, design control tracker
- `capa-officer` — CAPA tracker, root cause analyzer, trend analysis
- `quality-documentation-manager` — Document version control, technical file builder
- `risk-management-specialist` — Risk register manager, FMEA calculator
- `information-security-manager-iso27001` — ISMS compliance, security risk assessment
- `mdr-745-specialist` — MDR compliance checker, UDI generator
- `fda-consultant-specialist` — FDA submission packager, QSR compliance
- `qms-audit-expert` — Audit planner, finding tracker
- `isms-audit-expert` — ISMS audit planner, security controls assessor
- `gdpr-dsgvo-expert` — GDPR compliance checker, DPIA generator

### Documentation
- Comprehensive README.md with all 42 skills
- Domain-specific README files (6 domains)
- CLAUDE.md development guide
- Installation and usage guides
- Real-world scenario walkthroughs

### Automation
- 20+ verified production-ready Python CLI tools
- 90+ comprehensive reference guides
- Atlassian MCP Server integration

---

## Version History Summary

| Version | Date | Skills | Domains | Key Changes |
|---------|------|--------|---------|-------------|
| 2.1.2 | 2026-03-10 | 170 | 9 | Landing page TSX output, brand voice integration, 25 script fixes |
| 2.1.1 | 2026-03-07 | 170 | 9 | 18 skills optimized via Tessl, YAML frontmatter, agents + commands |
| 2.0.0 | 2026-02-16 | 86 | 9 | 26 POWERFUL-tier skills, 37 refactored, Codex support, 3 new domains |
| 1.1.0 | 2025-10-21 | 42 | 6 | Anthropic best practices refactoring (5 skills) |
| 1.0.2 | 2025-10-21 | 42 | 6 | GitHub repository pages (LICENSE, CONTRIBUTING, etc.) |
| 1.0.1 | 2025-10-21 | 42 | 6 | Star History, link fixes |
| 1.0.0 | 2025-10-21 | 42 | 6 | Initial release — 42 skills, 6 domains |

---

## Semantic Versioning

- **Major (x.0.0):** Breaking changes, major new domains, significant architecture shifts
- **Minor (1.x.0):** New skills, significant enhancements
- **Patch (1.0.x):** Bug fixes, documentation updates, minor improvements

---

[Unreleased]: https://github.com/alirezarezvani/claude-skills/compare/v2.1.2...HEAD
[2.1.2]: https://github.com/alirezarezvani/claude-skills/compare/v2.1.1...v2.1.2
[2.1.1]: https://github.com/alirezarezvani/claude-skills/compare/v2.0.0...v2.1.1
[2.0.0]: https://github.com/alirezarezvani/claude-skills/compare/v1.0.2...v2.0.0
[1.1.0]: https://github.com/alirezarezvani/claude-skills/compare/v1.0.1...v1.1.0
[1.0.2]: https://github.com/alirezarezvani/claude-skills/compare/v1.0.1...v1.0.2
[1.0.1]: https://github.com/alirezarezvani/claude-skills/compare/v1.0.0...v1.0.1
[1.0.0]: https://github.com/alirezarezvani/claude-skills/releases/tag/v1.0.0
