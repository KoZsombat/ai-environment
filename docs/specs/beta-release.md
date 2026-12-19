# Beta release v1.0.0-beta.1

Status: ready
Tracker: none

## Change brief
- Problem: The kit has no public beta: browser runtime proof is prose-only, pull requests always ask for approval, releases cut plain patches, and the webapp/open-source path has not been run on real work.
- Current behavior: 27 skills pass `verify.sh`; `TODO.md` holds the ordered gaps; no shipped browser driver, contribution flow, host distribution or beta release path exists yet.
- Proposed approach: Ship beta as 17 separate PRs: a prerelease-support PR first, then Open blockers 1–8, 10–11, 15 and Universal 1–3, a docs PR, then a promotion PR. Each PR cuts the next release by its TODO label under the new script mapping (`Release: major` = x.y+1.0, `Release: minor` = x.y.z+1, no label = x.y.z+1), and the promotion PR carries `Release: release` and auto-cuts `v1.0.0-beta.1`, suppressing auto-release while a prerelease is latest. After beta, one loop-built landing site (`site/`, GitHub Pages after your visual sign-off) and one user-picked OSS PR approved/merged gate stable `v1.0.0`.
- What could break: Changing the release script's bump semantics alters every future release label; 17 sequential PRs will conflict and need rebasing; a failed blocker, missing sign-off or rejected OSS PR holds stable `v1.0.0`; the design skill stays excluded from beta blockers.

## Problem
The kit passes its own checks but has no public beta release path. Runtime verification and browser evidence are prose-only, there is no shipped browser driver or contribution flow, releases auto-cut plain patches, host support and docs are not ready for external users, and the pre-beta work has not been split into reviewable per-item PRs with explicit release bumps.

## Outcome
- The 17 beta PRs merge separately and in order: prerelease-support; Open 1–8, 10–11, 15; Universal 1–3; docs; promotion.
- Every blocker PR carries its TODO `Release:` label as a PR release label; patch/default PRs carry no label and cut x.y.z+1.
- Release version mapping is deterministic: `major` bumps x.y+1.0, `minor` and default/patch bump x.y.z+1, `release` bumps x+1.0.0.
- The prerelease-support PR updates `scripts/next-version.sh`, `.github/workflows/release.yml`, `tests/release-test.sh` and docs for the new mapping, `release:release`, automatic `v1.0.0-beta.1` on the promotion PR, and suppression of auto-release while the latest tag is a prerelease. After stable `v1.0.0`, auto-release resumes.
- The promotion PR carries `release:release`; when it merges on green main the workflow cuts `v1.0.0-beta.1` automatically and suppresses auto-release while that prerelease is the latest tag.
- The web path ships the neutral surface driver contract, the `browser-verify` skill (Chrome DevTools safety boundaries + per-scenario evals), and runtime evidence. The Python stdlib CLI fixture and Express REST API fixture both run the same observe/act/state/evidence contract in CI.
- `contribute` exists for external PRs; `security-review` exists if distinct; host distribution supports omp fully, Claude Code install + guard smoke with role routing documented unverified, and other Markdown hosts plain-path.
- README and QUICKSTART present webapp/OSS first path with accurate verified/unverified claims. `TODO.md` marks Open 1–8, 10–11, 15 and Universal 1–3 as beta.1 blockers, Open 16 as the stable graduation gate, and the rest post-stable.
- `tests/beta-release-test.sh` passes and is registered in `verify.sh`; `sh verify.sh` stays green.
- Post-beta graduation criteria are fixed: one loop-built landing site (`site/`), merged after runtime evidence (1440/390 screenshots, console clean, interaction video, a11y/CWV) and explicit user visual sign-off recorded under `docs/evidence/beta-launch/`, deployed to GitHub Pages only after sign-off; one user-picked OSS PR approved or merged; both gate stable `v1.0.0`, which is cut manually after graduation; auto-release resumes after stable.

## Decided
- Public beta tags immediately after the pre-beta PRs merge; landing site, trials and OSS PR are post-beta graduation gates for stable `v1.0.0`.
- Pre-beta blocker set: Open 1–8, 10–11, 15 and Universal 1–3 basics; design skill (Open 9) excluded; Open 9, 12–14, 17–22 and Universal 4–6 post-stable.
- One PR per item, merged in order; no giant beta PR.
- Change release script semantics to the user's names: `major` = x.y+1.0, `minor` = x.y.z+1, `release` = x+1.0.0, default/patch = x.y.z+1.
- Only minor/major PRs carry a release label; patch/default PRs carry none.
- Prerelease-support PR merges first, before any blocker PR, so every blocker label uses the new bump semantics; docs PR and promotion PR follow after the 14 blockers; promotion PR auto-cuts `v1.0.0-beta.1`; auto-release suppressed while prerelease is latest.
- omp fully verified; Claude Code install + guard smoke only, role routing documented unverified.
- Web adapter + Python CLI + Express REST API fixtures both run the full contract in CI; Express is an API fixture, not a shipped host adapter.
- Docs are a beta blocker; TODO ordering update is part of the docs PR.
- Landing site is the same website trial: static HTML/CSS/JS under `site/`, full launch content, GitHub Pages after explicit visual sign-off, design skill not a blocker but usable if it lands.
- OSS trial: one attempt, user picks repo/issue, first external push/PR asks, later same-branch pushes allowed, approved or merged gates stable.
- Exemplar: original skill -> `skills/split-build/SKILL.md`; skill body -> `skills/verify/SKILL.md`; install smoke test -> `tests/install-test.sh`.

## Non-goals
- No build of the landing site, no OSS PR attempt, no stable `v1.0.0` cut in this spec; they follow this spec as the graduation gate.
- No design skill in beta; no scaffold, init or framework files; `workplace` stays plan-only.
- No mobile/native/desktop/library adapters; only the Python CLI and Express REST API fixtures.
- No new hosts beyond omp + Claude Code smoke; no changes to `docs/tracker.md` state.
- No weakening `verify.sh`; no new dependencies; no network in tests.

## Constraints
- Every PR is its own branch and PR, rebased on main before merge; conflicts are fixed in the PR that hits them, never by rewriting merged history.
- PR release labels follow `TODO.md`: Open 1–3 `release:major`, 4 `release:minor`, 5–6 `release:major`, 7–8 `release:minor`, 10–11 `release:minor`, 15 `release:minor`; Universal 1 `release:minor`, 2 `release:major`, 3 `release:minor`; prerelease-support and docs no label; promotion `release:release`.
- Release mapping must be deterministic in `scripts/next-version.sh`: `patch` and `minor` -> x.y.z+1, `major` -> x.y+1.0, `release` -> x+1.0.0, `stable` -> strip a prerelease suffix to cut the stable version; `v1.0.0-beta.1` suffix is produced only by the promotion PR path.
- Auto-release skips `workflow_run` on main while the latest tag contains `-`; `workflow_dispatch` still allows manual stable cut after trials.
- Skills stay stack-neutral, <=35 word descriptions, <=150 line bodies, each with a test and README/NOTICE entries. `contribute` and `security-review` follow the one-job rule.
- Plain Markdown, POSIX sh, no network in tests; existing docs/ state layout only.
- Landing site (post-beta): static site under `site/`, no framework, served with `python3 -m http.server`, deployed by GitHub Pages only after sign-off; must include hero, loop diagram, benchmark/eval numbers, install/quickstart, star CTA and docs links.

## Vocabulary
- release major - PR label `release:major` or TODO `Release: major`; bumps x.y+1.0 and zeroes z.
- release minor - PR label `release:minor` or TODO `Release: minor`; bumps x.y.z+1.
- release - PR label `release:release` or TODO `Release: release`; bumps x+1.0.0; on the promotion PR cuts `v1.0.0-beta.1`.
- default/patch - a PR with no release label; bumps x.y.z+1, same numeric result as release minor.
- prerelease window - period while the latest tag is a prerelease such as `v1.0.0-beta.1`; auto-release is suppressed and stable v1.0.0 is cut manually after graduation.
- stable - manual bump that drops a prerelease suffix and cuts the stable version, e.g. `v1.0.0-beta.1` -> `v1.0.0`.
- graduation - stable v1.0.0 gate: landing site PR signed off by the user with runtime evidence in `docs/evidence/beta-launch/`, plus one user-picked OSS PR approved or merged.

## Tasks
- [ ] Phase 1 PR: prerelease-support PR with no label — `next-version.sh` new semantics including `stable` and optional prerelease suffix, `.github/workflows/release.yml` `release:release`, automatic `v1.0.0-beta.1` promotion path, prerelease suppression, updated `tests/release-test.sh`, and release docs.
- [ ] Phase 2 PRs: Open 1 runtime surface contract + `tests/beta` fixture, Open 2 runtime verification + `browser-verify` + evidence gate, Open 3 guardrail pack. One PR each with `release:major`, tests registered in `verify.sh`.
- [ ] Phase 3 PRs: Open 4 commit/branch/PR conventions, Open 5 branch-aware autonomy, Open 6 landing loop, Open 7 existing-repo + `contribute`, Open 8 workplace web planning path. One PR each with labels `release:minor`, `release:major`, `release:major`, `release:minor`, `release:minor`; workplace writes only `docs/workplace-plan.md`.
- [ ] Phase 4 PRs: Open 10 `security-review`, Open 11 skill validation + routing eval, Open 15 host distribution + invocation metadata; Universal 1–3 (`release:minor`, `release:major`, `release:minor`) with Python CLI + Express REST API fixtures running the same contract. One PR each; omp full verification, Claude install + guard smoke only.
- [ ] Phase 5 PRs: docs PR (no label; README/QUICKSTART first path, verified/unverified host claims, TODO ordering marks) and promotion PR carrying `release:release`, adding `tests/beta-release-test.sh` and registering it in `verify.sh`; merged on green main auto-cuts `v1.0.0-beta.1`, suppresses auto-release while prerelease is latest, and leaves stable `v1.0.0` for the post-beta graduation gate.

## Verify
ACCEPT: sh tests/beta-release-test.sh
Also: sh verify.sh, sh tests/release-test.sh, sh tests/skills-test.sh

## Open questions
- (none)
