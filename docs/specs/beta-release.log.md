# Beta release log

Spec: `docs/specs/beta-release.md` (Status: ready)
State: Phase 1 prerelease-support PR ready on `spec/beta-prerelease-support`; Open 1 is implemented locally on `spec/beta-runtime-contract` (`04dddfa`) and waits for this PR to merge first.

## PR prerelease-support — release bump mapping and prerelease window

Branch: `spec/beta-prerelease-support` (includes approved planning baseline `12e05fd`).
Release label: none (default patch, `v0.2.0` on merge under the new mapping).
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

## Cost

budget: standard
panel: 2 (one family resolved)
tokens: not measured
wall: not measured

## Resume

Branch: `spec/beta-prerelease-support`
Last green check: `sh tests/release-test.sh` (26/26) and `sh verify.sh` (exit 0)
Next step: open PR with no release label, merge before Open 1; then rebase `spec/beta-runtime-contract` on main and open its PR with `release:major`.
Open questions: none.
