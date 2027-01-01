# TODO

Current state, gaps and ordered next work. Last reviewed: 2026-12-31. Nothing here is committed to; each item lands with tests and `sh verify.sh` green.

**Priority:** rerun the quality benchmark against [`docs/evidence/quality-benchmark/baseline.json`](docs/evidence/quality-benchmark/baseline.json), then close the switch-worthiness gates. The default-context cut exists on `spec/proof-program` (core profile: 10 skills, 220 description words, 590 startup words) but is not merged yet.

## Goal

Feature addition from request to verified done in a high-trust workplace, with no human line-by-line diff review (at most a small sample). Trust comes from the environment: architecture, deterministic checks, runtime verification and a landing loop. Humans still sign product decisions and `one-way` changes and sample merged history.

## Now

Forty-one skills: twenty-two adapted from eight MIT-licensed packs and nineteen original. No hard cap, but every skill needs one distinct job and a test; pruning or merging beats adding. Beta status (2026-12-19): `v1.0.0-beta.1` released; stable `v1.0.0` shipped 2026-12-28; `main` shipped `v1.0.1` and `v1.1.0` on 2026-12-31.

Shipped v1.0.0: request-to-verified loop (`grill-me` -> spec -> `planning-and-task-breakdown` -> `tdd`/`split-build`/`swarm` -> `code-review` -> `verify` -> PR) with pre-spec and post-implementation `council`; project-scale `audit` (security, performance, accessibility, data-dependencies, general unnamed mode); `ship`/`handoff` and PR rules; `product-ui` revision 2; `workplace` plan and PR preview/deploy; landing page; 10x checks; `slop-audit`, `mistakes-evals`, routines, `humanizer`, `marketing-council`, `ponytail`, `brag`; repo-context ratchet at a 1,700-word always-loaded cap (1,695 used); release automation, pre-commit and CI gates, eval harness and benchmark v2.

Recent done (2026-12-29 to 31): `main` merged the brag visual-world contract, the modular brief-driven `product-ui` revision (floor-versus-taste lint, 320/200% proof, restored tools, five brief fixtures), kit hardening (omp-only host, role defaults, 50% context auto-compaction, 1,000-line PR-size gate) and release bump/stale-run automation. Unmerged `spec/proof-program` worktree adds the default `core` profile (10 skills, 220 description words, 590 startup words) and opt-in packs, scoped `scripts/verify-fast.sh` pre-commit, paid-proof preflight/baseline reuse/claim check, task-3 non-web CLI benchmark + trust controls, 41-skill behavior coverage (39 pass, 2 blocked: `browser-verify`, `prototype`), and the core-profile switching matrix (verdict **not proven**: task 2 +120% tokens, task 3 +20%, two task-1 timeouts). It also verified 18/18 acceptance and zero trust violations on the quality benchmark.

Runtime verification stays stack-neutral: one driver contract over surfaces, stack mechanics as adapters/fixtures, never in skill rules. `workplace` reads any repo, classifies `create`/`refactor`/`operate`, writes `docs/workplace-plan.md` and stops with the `grill-me` handoff; it does not scaffold or refactor.

Benchmark (2026-12-29 output quality): full-profile environment vs plain, DeepSeek `deepseek-v4.1-flash`, 3 tasks × 3 replicates, thinking low: 18/18 acceptance both arms, zero trust violations, verdict **quality proven** (task 1 27/27 checks vs 23/27 and 0 vs 18 violations; task 2 23/27 both, 18 vs 22 violations, 406 vs 485 changed lines; task 3 7/7 both, 114 vs 116 changed lines). The 2026-12-15 v2 benchmark (token ratios 0.80/0.65) and cost proof are historical; second model family unmeasured. Evidence: [`docs/evidence/quality-benchmark/report.md`](docs/evidence/quality-benchmark/report.md); compressed comparison baseline: [`docs/evidence/quality-benchmark/baseline.json`](docs/evidence/quality-benchmark/baseline.json). Competitor scan (2026-12-28, official READMEs and GitHub metadata): see [`docs/competitor-research.md`](docs/competitor-research.md).

## Not doing

- No production-grade scaffold/create template, no 0-to-prod benchmark, no `workplace` scaffolding.
- No single all-in-one skill; compose focused skills, scripts and templates.
- No automatic remote, branch protection, 2FA or CI secrets.
- Never weaken `verify.sh`; never add a second state place (`docs/` is state; policy in `docs/security.md` and `AGENTS.md`).

## Next (ordered)

### Switch-worthiness gates (top priority, from 2026-12-29 quality benchmark)

The quality-proven verdict compares the full environment with bare plain on one model family. These gates are required before claiming people should switch from other setups.

- **Competitor setup baseline.** Run the same quality matrix against the strongest competing skill/rules setup, not `--no-skills --no-rules`. Acceptance: environment vs competitor on identical fixtures, models, thinking level and replicates; report states win/tie/loss per task.
- **Second model family plus more replicates.** Add Claude (when the subscription is available) or another family; 5+ replicates per arm, thinking level recorded. Free candidates failed or timed out on task-3 qualification (2026-12-29). Acceptance: at least two families × 5 replicates, no unreported blocked cells or timeouts.
- **Real-task benchmark breadth.** Task 3 non-web Python CLI fixture landed on `spec/proof-program`; still add 5-8 tasks including real brownfield repos, backend/API work and a larger multi-file feature, not only small web fixtures. Acceptance: each task has a validation check; at least one non-UI task; task 2/3 margins are stronger than the current 16%/2-line results.
- **Blind human quality rating.** Blindly rate screenshots and a sample of diffs from both arms against a stated rubric. Acceptance: preference rate and rater/rubric details recorded; the verdict either keeps the quality claim or records it as not proven.
- **Quality-adjusted cost.** Cost and wall time per accepted task are now recorded in the proof reports; still report per clean-quality task and quantify reviewer time saved when the environment costs ~2× tokens. Acceptance: cost per clean task for environment and competitor, plus the review-time break-even.

1. **Rerun the quality benchmark and compare it to the stored baseline.** Re-run the same quality matrix (same model, 3 tasks × 3 replicates, thinking low) and compare each cell and per-task median against [`docs/evidence/quality-benchmark/baseline.json`](docs/evidence/quality-benchmark/baseline.json) and the tables in [`report.md`](docs/evidence/quality-benchmark/report.md). Acceptance: 18/18 cells complete with no blocked runs; report records acceptance, quality checks, violations, changed/source lines, tokens, cost and wall deltas per task and arm, states win/tie/loss and any regression; update the baseline only after the rerun is recorded. Release: patch.
2. **OSS PR trials and new-skill dogfood.** Website loop trial shipped in v1.0.0; run several OSS PRs through `contribute`/`ship`, log human interventions and failed trials, turn each failure into a gate or skill fix. On the next non-trivial PR, use `council` pre-spec/post and `audit`, and record whether each caught real issues or only added ceremony. Acceptance: trials land without diff review; every failure maps to a landed change or a recorded drop. Release: patch.
3. **Brownfield delta specs.** OpenSpec and Spec Kit lead on existing-code changes. Add an explicit `Added`/`Modified`/`Removed` behavior delta to the local spec and PR body, plus adoption notes in `workplace`; keep persistent baseline state opt-in only so the local-only spec rule stands. Acceptance: an existing-repo fixture change records what changed against the current system and survives into the PR body. Release: minor.
4. **Product-ui stack parity and verification breadth.** The 2026-12-31 modular revision on `main` landed floor-versus-taste lint, the brief-driven editable `prototype/index.html` handoff, 320×568/200% proof, `--states`/`--flows`, critique/asset checks, Tailwind/tonal token bridges and five brief fixtures; reconcile the stale [`docs/product-ui-backlog.md`](docs/product-ui-backlog.md) with the rewrite and finish the remaining stack parity: declared stack profiles and native limits, per-stack fixtures and verification commands, TS/Compose/SwiftUI/Flutter token emitters, and wider surface/evidence evaluation. Keep until fixture plus negative proof exists per stack. Release: minor.
5. **Spec, ticket and fresh-context execution flow.** Add `grill-with-docs`, `to-spec`/`to-tickets` with blocking edges, `implement-spec` (task graph, fresh-context implementers, worktrees, integration branch), plus `wayfinder`, `wizard` and tracker/label/docs setup; refresh stale adapted copies. Acceptance: a fixture spec produces blocked tickets and a fresh-context implementer builds without hidden chat state. Release: minor.
6. **Proof strength: original-vs-fixed and reset boundaries.** Trust-control detectors (fake completion, skipped/weakened/deleted tests, scope edits, secret sentinel, unbacked route claim) landed on `spec/proof-program` with mutation tests. Extend `create-verification-skill`, `verify` and `interrogate` blast-radius checks so proofs replay the same input against original and patched builds with build IDs, controlled-boundary probes, paired unchanged-behavior assertions, reset/restart/checkpoint probes and untested paths named explicitly. Acceptance: fixture bug passes only when both builds run the same input and record boundary values; a missing control yields `blocked`. Release: minor.
7. **Scenario matrix with fault and restore.** Run named roles across several instances against shared state, assert cross-instance consistency, inject a state fault, observe every instance, restore and assert recovery with replayable evidence. Acceptance: inconsistent shared state fails and replay reproduces the verdict on a clean environment. Release: minor.
8. **Install lifecycle and discoverability.** `core`/full/pack profiles and `--list` profile output landed on `spec/proof-program`; still add a manifest of owned install files, non-destructive updates with conflict reporting, `doctor` and `repair`, and any zero-lock-in listing path (plugin/skills CLI) while `install.sh` stays the zero-network fallback. Competitor evidence: ECC ships guided install + doctor/repair; Addy/BMad/OpenSpec advertise `npx`/plugin marketplaces. Acceptance: an edited installed skill survives update or reports conflict; doctor reports drift; repair restores owned files; foreign folders stay untouched. Release: minor.
9. **Host matrix, product-derived layers and benchmark evidence.** The 2026-12-30 decision made the kit omp-only (Claude Code adapter removed), so verify omp and one unknown plain-Markdown host instead of a Claude Code matrix; keep generated layers product-derived and install zero-network/host-neutral; add the second benchmark model family plus measured model cards (also a switch-worthiness gate). Acceptance: two fixture stacks produce different generated files from the same skill flow; host matrix and second-family results recorded. Release: minor.
10. **Executable orchestrator and behavioral surface map.** Turn `docs/program.md` queue, worktrees, one build/test lease, waves and recovery into executable orchestration, and hand a machine-readable reachable-state/action report to agents. Start only when multi-session pain is observed. Acceptance: several ready specs run with no path collisions or lost updates; a regression maps to source from the report. Release: minor.
11. **Engineering checklists and skill behavior evals.** 41-skill behavior coverage landed on `spec/proof-program` (`dev/eval/skill-coverage.jsonl`; 39 pass, 2 blocked `browser-verify`/`prototype`). Fold shared test/a11y/perf/security/observability/orchestration checklists into existing skills; add on-demand pressure evals, record/regrade and standardized skill sections to existing `dev/eval/`; resolve or re-scope the two coverage blockers. Acceptance: a feature touching API/CI/docs finds its checklist in one existing skill; fixture evals catch pressure cases. Release: minor.

## Parked (not prioritized)

- Post research: `reframe`/`sharpen`, action-approval policy, report intake/clustering, `arena` bakeoff, task-mode classifier, `automate-me`.
- Deferred trust features: component-state UI matrix, chief-of-staff portfolio watch, event-triggered remediation/re-runnable proof.
- Decision-log TSV/cross-model audit, formal-verification outputs and maintain-verification-skill.

## Skill scope

`product-ui` is installed. Do not add skills for web planning, CI-fix, PR response, git conventions, host distribution or web checklists; extend `workplace`, `loop`, `code-review`, `verify` or repo-local content. Covered and not repeated: `in-your-own-words`, `swarm`, `create-verification-skill`, `blast-radius`, `no-prose` (in `retro`), `principles`, skill authoring/validation, `browser-verify`, performance traces, boundary imports, Aider CLI, merge approval gate (loop/ship).

## Keep

- Feature addition stays the primary path.
- Checks beat prose; a repeated mistake becomes a gate: architecture, type, lint, test, hook, then docs.
- State in `docs/`; loop specs/logs/scratch stay local until explicit good; `docs/evidence/<slug>/` commits as the PR-proof exception. Humans sign product and `one-way` decisions; parked ideas need explicit promotion.
