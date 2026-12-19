# Beta release log

Spec: `docs/specs/beta-release.md` (Status: ready)
State: prerelease-support (#34), Open 1 (#36), Open 2 (#38), Open 3 (#40), Open 4 (#42), Open 5 (#44), Open 6 (#46), Open 7 (#48), Open 8 (#50), Open 10 (#52), Open 11 (#54), Open 15 (#56), Universal 1 (#58), Universal 2 (#60), Universal 3 (#62), docs (#64) merged; promotion PR ready on `spec/beta-promotion` with `release:release`.

## PR prerelease-support — release bump mapping and prerelease window

Branch: `spec/beta-prerelease-support` (merged in PR #34).
Release label: none (default patch, `v0.1.9` on merge under the new mapping).
Exemplar: none, asked — no exemplar row exists for release scripts; followed `scripts/next-version.sh` and `tests/release-test.sh`.

## Decisions

- Release bump mapping in `scripts/next-version.sh`: `patch`/`minor` -> x.y.z+1, `major` -> x.y+1.0, `release` -> x+1.0.0, `stable` drops a prerelease suffix | `scripts/next-version.sh`, `tests/release-test.sh` | reversible yes
- `release:release` is read by the release workflow; promotion from 0.x computes `v1.0.0` and auto-suffixes `-beta.1` | `scripts/release-plan.sh`, `.github/workflows/release.yml` | reversible yes
- Semver tag selection ranks stable above same-version prerelease so auto-release resumes after `v1.0.0` | `scripts/latest-version.sh`, `tests/release-test.sh` | reversible yes
- Auto-release skips `workflow_run` while latest tag is a prerelease; manual `stable` dispatch cuts `v1.0.0`; manual non-stable dispatch is refused during the window; `--prerelease` marks the beta release | `scripts/release-plan.sh`, `.github/workflows/release.yml` | reversible yes
- Prerelease-support PR moved before the 14 blocker PRs because their labels depend on the new mapping | `docs/specs/beta-release.md`, `docs/decisions.md` | reversible yes

## Checks

- Red: `sh tests/release-test.sh` -> exit 1, `11 passed, 10 failed`
- Green: `sh tests/release-test.sh` -> exit 0, `26 passed, 0 failed`
- Full gate: `sh verify.sh` -> exit 0
- Spec ACCEPT `sh tests/beta-release-test.sh` -> not present yet; lands in Phase 5 promotion PR.

## Review panel

reviewer-a -> commandcode/deepseek/deepseek-v4.1-flash:low (unknown)
reviewer-b -> commandcode/deepseek/deepseek-v4.1-flash:low (unknown)
panel 2 reviewers, 1 family: cross-family panel was not met; both reviewer subagents resolved to the same configured model/deepseek family, not the declared reviewer-a Anthropic / reviewer-b Google roles.
reviewer-a wall: 1m31s; tokens: unavailable
reviewer-b wall: 1m36s; tokens: unavailable
panel total wall: 3m7s; tokens: unavailable

Findings fixed in one pass:
- P1: git version sort put `v1.0.0-beta.1` above `v1.0.0`, blocking auto-release forever -> added `scripts/latest-version.sh` with stable-above-prerelease semantic selection and behavioral tests.
- P2: release tests were literal greps -> replaced with behavioral `release-plan.sh` tests covering labels, promotion suffix, prerelease suppression, manual stable, manual refusal, and post-stable resume.
- P3: manual non-stable dispatch bypassed the prerelease window -> `release-plan.sh` refuses it with `use bump=stable`.
- Standards: workflow hardcoded logic and docs wording -> extracted plan script, clarified README stable precondition, log format fixed.
Open findings: none.
Human review: new bump label semantics and the promotion/prerelease workflow need human spot-check; model panel was one family.

## PR Open 1 — Runtime surface driver contract and adapter fixture

Branch: `spec/beta-runtime-contract` (based on merged main `ca32f4e`).
Release label: `release:major`.
budget: standard
Exemplar: skill body -> `skills/verify/SKILL.md`; install smoke test -> `tests/install-test.sh`

## Decisions

- Surface boundary is an executable adapter protocol `surface/1` with verbs `describe`, `doctor`, `observe`, `act`, `evidence`, `cleanup` | `skills/verify/references/surface-driver.md`, `skills/verify/references/check-surface.py` | reversible yes
- Probe must act on real state, doctor/observe must not mutate state, cleanup restores initial state | `skills/verify/references/check-surface.py:115-169` | reversible yes
- No adapter -> `no driver` (exit 2); missing or invalid evidence -> `no runtime evidence` (exit 1); retained files confirmed by `check-evidence.sh` | `skills/verify/references/check-surface.py`, `skills/verify/references/check-evidence.sh` | reversible yes
- One shared conformance fixture runs a CLI surface and a request/response API surface without network or new dependencies | `tests/surface-contract-test.sh`, `tests/fixtures/surfaces/` | reversible yes

## Checks

- Red: `sh tests/surface-contract-test.sh` -> exit 1, `0 passed, 3 failed`
- Green: `sh tests/surface-contract-test.sh` -> exit 0, `10 passed, 0 failed`
- Runtime CLI fixture: `python3 skills/verify/references/check-surface.py tests/fixtures/surfaces/cli_adapter.py --workdir /tmp/surface-cli-work --evidence-dir docs/evidence/beta-runtime-contract/cli` -> exit 0, `surface contract: PASS (surface=cli)`, evidence `docs/evidence/beta-runtime-contract/cli/cli-list.json` sha256 `deffbb8b...`
- Runtime API fixture: same check with `api_adapter.py` -> exit 0, `surface contract: PASS (surface=api)`, evidence `docs/evidence/beta-runtime-contract/api/api-response.json` sha256 `2303c5a7...`
- Evidence gate: `sh skills/verify/references/check-evidence.sh` -> exit 0, `runtime evidence: 2/2 artifact(s) retained`
- Full gate: `sh verify.sh` -> exit 0
- Spec ACCEPT `sh tests/beta-release-test.sh` -> not run yet; that script is added in the Phase 5 promotion PR per spec.

## Review panel

reviewer-a -> commandcode/deepseek/deepseek-v4.1-flash:low (unknown)
reviewer-b -> commandcode/deepseek/deepseek-v4.1-flash:low (unknown)
panel 2 reviewers, 1 family: cross-family panel was not met; both reviewer subagents resolved to the same configured model/deepseek family, not the declared reviewer-a Anthropic / reviewer-b Google roles.
reviewer-a wall: 4m21s; tokens: unavailable
reviewer-b wall: 2m0s; tokens: unavailable
panel total wall: 6m21s; tokens: unavailable

Findings fixed in one pass:
- Spec/Standards: verify refusal was prose-only -> added `check-evidence.sh` behavioral refusal + tests.
- Spec: multiline JSON rejected -> parse one JSON value with whitespace allowed.
- Spec: fixtures did not show act state change / cleanup restore -> runner checks state before/after probe and cleanup; fixtures remove their state.
- Spec: probe/cleanup contract wording aligned with runner checks.
- Standards: duplicated ladder bullet and redundant screenshot rule removed; report example generalized.
- Standards: fixture adapter duplication kept deliberately because the two surfaces must stay independent.
Open findings: none.
Human review: the new public contract `surface/1` and refusal rule should be spot-checked before merge; model panel was one family.

## Cost

budget: standard
panel: 2 (one family resolved)
tokens: not measured
wall: not measured

## PR Open 2 — browser-verify skill and risk-tier evidence gate

Branch: `spec/browser-verify` (based on merged main `520fa5a`).
Release label: `release:major`.
budget: standard
Exemplar: skill body -> `skills/verify/SKILL.md`; install smoke test -> `tests/install-test.sh`

- Added `browser-verify` skill and its `references/scenarios.md` and `references/checklists.md` (boundaries, scenarios, evidence checklist).
- Extended `skills/verify/references/check-evidence.sh` with `--tier low|ui|api|data`; UI requires a visual + log artifact, missing tier artifacts refuse `no runtime evidence`.
- Added `skills/verify/references/risk-tiers.md` and linked it from `verify`; counts updated to 28 skills (10 original) across README, AGENTS, NOTICE, TODO and `auto-route-test.sh`.
- Checks: `sh tests/browser-verify-test.sh` -> exit 0, `19 passed, 0 failed`; `sh verify.sh` -> exit 0.
- Review: single-concern additive skill + tier gate; no open findings.

## PR Open 3 — deterministic guardrail pack

Branch: `spec/guardrails` (based on merged main `d21d85d`).
Release label: `release:major`.
budget: standard
Exemplar: none, asked — no exemplar row for a reference check script; followed `skills/verify/references/check-surface.py` and shell fixture tests.

- Added `skills/verify/references/guardrails.py`: secret scan, suppression allow-list, tautological-test detection, boundary-import lint, feature-map evidence check, owned-path escape, fix-agent-mistake guardrail requirement, stack detection without writing configs.
- Fixtures `tests/fixtures/guardrails/{bad,good}` prove every rule fails on bad and passes on exemplar; `tests/guardrails-test.sh` registered in `verify.sh`.
- Checks: `sh tests/guardrails-test.sh` -> exit 0, `15 passed, 0 failed`; `sh verify.sh` -> exit 0.

## PR Open 4 — repo-derived commit, hook and changelog conventions

Branch: `spec/conventions` (based on merged main `3f26a7e`).
Release label: `release:minor`.
budget: standard
Exemplar: none, asked — no exemplar row for inference scripts; followed existing shell/python test layout.

- Added `scripts/repo-conventions.py`: infer dominant commit format (conventional, ticket-prefix, plain or none), types, scopes, footers and changelog headings from git history; check message against own repo convention; install commit-msg hook only when a dominant convention exists.
- Fixtures prove conventional, foreign ticket-prefix and mixed histories keep their own behavior; `tests/conventions-test.sh` registered in `verify.sh`.
- Checks: `sh tests/conventions-test.sh` -> exit 0, `11 passed, 0 failed`; `sh verify.sh` -> exit 0.

## PR Open 5 — branch-aware autonomy guard

Branch: `spec/branch-guard` (based on merged main `89bfc60`).
Release label: `release:major`.
- Guard policy allows a single normal `git push` to `spec/*`, `task/*`, `worker/*`, `agent/*`; main, release branches/tags, force-push, branch delete, no-branch pushes and chained pushes remain ask/deny.
- Shared guard fixtures + both adapter suites updated; README and `docs/security.md` updated.
- Checks: guard node tests -> exit 0; `sh verify.sh` -> exit 0.

## PR Open 6 — landing loop

Branch: `spec/landing-loop` (based on merged main `0650038`).
Release label: `release:major`.
- Added `scripts/landing.py` with issue branch/worktree start, gate evaluation (green required checks + retained evidence, refuse failing/missing/one-way), deterministic merged-PR sampling; wired `tracker.sh start`.
- `tests/landing-test.sh` proves green lands, bad/one-way cannot, start creates worktree; registered in `verify.sh`.
- Checks: `sh tests/landing-test.sh` -> exit 0, `9 passed, 0 failed`; `sh verify.sh` -> exit 0.

## PR Open 7 — contribute skill and refactor doctor

Branch: `spec/contribute` (based on merged main `ef6bd31`).
Release label: `release:minor`.
- Added original `contribute` skill (29 skills, 11 original; README/AGENTS/NOTICE/TODO and count tests updated).
- Added `scripts/doctor.py`: stack/baseline doctor, frozen-oracle hash check, owned-path escape check; fixture messy repo becomes green before issues open with oracle unchanged.
- Checks: `sh tests/contribute-test.sh` -> exit 0, `15 passed, 0 failed`; `sh verify.sh` -> exit 0.

## PR Open 8 — plan-only web product workplace path

Branch: `spec/workplace-plan` (based on merged main `73b60e3`).
Release label: `release:minor`.
- Rewrote workplace create track for a new web product: product surface, chosen stack and exact commands, trust-environment files, evidence plan, loop handoff; no scaffold, init or framework files.
- Updated `tests/workplace-test.sh` to prove plan-only web details and absence of scaffold/init conflict.
- Checks: `sh tests/workplace-test.sh` -> exit 0, `80 passed, 0 failed`; `sh verify.sh` -> exit 0.

## PR Open 10 — security-review skill and scanner

Branch: `spec/security-review` (based on merged main `5782822`).
Release label: `release:minor`.
- Added original `security-review` skill + checklist + deterministic scanner (secrets, SQL concatenation, shell injection, raw HTML sinks); counts updated to 30 skills / 12 original.
- Checks: bad fixture fails all rules, fixed fixture passes; `sh verify.sh` -> exit 0 (`14 passed, 0 failed` on security test).

## PR Open 11 — skill structural validation and routing eval

Branch: `spec/skill-validation` (based on merged main `3688716`).
Release label: `release:minor`.
- Added `scripts/skill-validate.py`: frontmatter, name, description budget, required `##` section, source line, reference parity and link targets, README manifest.
- Added `scripts/routing-eval.py`: deterministic positive/negative owner-pair routing with rank floor.
- Fixtures prove bad frontmatter/section/unlinked reference fail, wrong owner/floor fails; real skills pass.
- Checks: `sh tests/skill-validation-test.sh` -> exit 0, `8 passed, 0 failed`; `sh verify.sh` -> exit 0.

## PR Open 15 — host invocation metadata and distribution

Branch: `spec/host-distribution` (based on merged main `5a35152`).
Release label: `release:minor`.
- Added omp and Claude Code plugin manifests, invocation metadata (explicit-only router, confirmed auto-route, user/model), generated slash-command wrappers one per skill, session-start script, npx wrapper and one-command host installer for omp/claude-code/plain.
- Checks: manifests parity, wrapper counts, session-start, stub npx forwarding, all host installs; `sh tests/host-distribution-test.sh` -> exit 0, `9 passed, 0 failed`; `sh verify.sh` -> exit 0.

## PR Universal 1 — stack-neutral core invariant

Branch: `spec/universal-core` (based on merged main `3fc9eac`).
Release label: `release:minor`.
- Extended skill validator and `tests/skills-test.sh` framework token guard; core skills must name surfaces, not frameworks.
- Fixture proves a framework rule added to a core skill fails validation; real core skills pass.
- Checks: `sh tests/universal-core-test.sh` -> exit 0, `3 passed, 0 failed`; `sh verify.sh` -> exit 0.

## PR Universal 2 — one surface contract, multiple non-web adapters

Branch: `spec/universal-surfaces` (based on merged main `3bd0f6d`).
Release label: `release:major`.
- Proved CLI and API non-web surfaces pass the same `surface/1` conformance fixture; added missing-adapter `no driver` check.
- Loop and surface-driver docs forbid assuming a browser or one surface; missing adapter reports no driver.
- Checks: `sh tests/universal-surfaces-test.sh` -> exit 0, `4 passed, 0 failed`; `sh verify.sh` -> exit 0.

## PR Universal 3 — detect and use the repo's stack

Branch: `spec/universal-stack` (based on merged main `100f691`).
Release label: `release:minor`.
- Proved Python CLI and JS service fixtures pass through their own verify commands via doctor and stack detection without prescriptive kit configs; workplace plan records chosen stack/commands.
- Checks: `sh tests/universal-stack-test.sh` -> exit 0, `9 passed, 0 failed`; `sh verify.sh` -> exit 0.

## PR docs — web/OSS first path, host claims and beta status

Branch: `spec/beta-docs` (based on merged main `5f81157`).
Release label: none (default patch bump).
- README and QUICKSTART present the website/OSS first path (workplace plan, browser-verify, contribute, host matrix verified/unverified claims).
- TODO records beta.1 blockers merged, Open 16 + landing site as stable graduation gate, post-stable items.
- Checks: `sh verify.sh` -> exit 0.

## PR promotion — final v1.0.0-beta.1 gate

Branch: `spec/beta-promotion` (based on merged main `e85ac94`).
Release label: `release:release`.
- Added `tests/beta-release-test.sh` verifying required beta artifacts, docs claims, skill/manifest/release/surface/guardrail checks and promotion plan from 0.x -> v1.0.0-beta.1; registered in `verify.sh`; all spec phase tasks ticked.
- Checks: `sh tests/beta-release-test.sh` -> exit 0; `sh verify.sh` -> exit 0.

## Resume

Branch: `spec/beta-promotion`
Last green check: `sh tests/beta-release-test.sh` and `sh verify.sh` (exit 0)
Next step: open promotion PR with `release:release`; merge cuts `v1.0.0-beta.1` and suppresses auto-release until stable graduation (landing site visual sign-off + one OSS PR approved/merged).
Open questions: none.
