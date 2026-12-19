# Changelog

User-visible changes to this repo. Format follows Keep a Changelog; versions
follow Semantic Versioning.

## [1.0.0-beta.1] - 2026-12-19

### Changes

- test(release): add beta release acceptance gate (#66)


## [0.6.2] - 2026-12-19

### Changes

- docs: document webapp and OSS first path for beta (#64)


## [0.6.1] - 2026-12-19

### Changes

- feat(verify): prove stack detection uses the repo's own tools (#62)


## [0.6.0] - 2026-12-19

### Changes

- feat(verify): prove non-web surface adapters and forbid browser assumption (#60)


## [0.5.6] - 2026-12-19

### Changes

- feat(verify): enforce stack-neutral core skill invariant (#58)


## [0.5.5] - 2026-12-19

### Changes

- feat(host): add plugin manifests, wrappers and host installer (#56)


## [0.5.4] - 2026-12-19

### Changes

- feat(scripts): validate skill structure and routing owner pairs (#54)


## [0.5.3] - 2026-12-19

### Changes

- feat(security-review): add security skill and deterministic scanner (#52)


## [0.5.2] - 2026-12-19

### Changes

- feat(workplace): plan web product trust environment without scaffold (#50)


## [0.5.1] - 2026-12-19

### Changes

- feat(contribute): add external PR skill and refactor doctor (#48)


## [0.5.0] - 2026-12-19

### Changes

- feat(scripts): add landing loop for issue start and green gates (#46)


## [0.4.2] - 2026-12-19

### Changes

- feat(guard): allow agent branch pushes and keep main protected (#44)


## [0.4.1] - 2026-12-19

### Changes

- feat(scripts): infer commit and changelog conventions from history (#42)


## [0.4.0] - 2026-12-19

### Changes

- feat(verify): add deterministic guardrail pack (#40)


## [0.3.0] - 2026-12-19

### Changes

- feat(browser-verify): add browser evidence skill and risk-tier gate (#38)


## [0.2.0] - 2026-12-19

### Changes

- feat(verify): add surface driver contract and adapter fixture (#36)


## [0.1.9] - 2026-12-19

### Changes

- feat(release): support beta bump mapping and prerelease window (#34)
- docs: add upstream gaps to TODO (#33)


## [0.1.8] - 2026-12-18

### Changes

- docs: rename future.md to TODO.md and refresh open work (#31)


## [0.1.7] - 2026-12-18

### Changes

- feat(workplace): plan-only workplace skill (#29)


## [0.1.6] - 2026-12-18

### Changes

- fix(release): merge generated release PR without auto-merge (#27)


## [0.1.5] - 2026-12-18

### Changes

- feat(auto-route): apply matching installed skills after confirmation (#24)


## [0.1.4] - 2026-12-18

### Changes

- feat(context): enable omp notes-backed context without a cap (#23)
- docs: record goal gaps and implementation order; add root AGENTS.md [skip ci]


## [0.1.3] - 2026-12-16

### Changes

- feat: integrate workplace setup and multi-feature orchestrator (#21)


## [0.1.2] - 2026-12-15

### Changes

- feat: benchmark v2, split-build and folded workflow gaps (#19)


## [0.1.1] - 2026-12-14

### Changes

- fix(release): merge the changelog through a PR (#17)
- feat(loop): restate before the spec, PR and release boundaries; add in-your-own-words
- feat(release): automatic patch release, generated changelog, minor/major labels
- docs: explain the loop's gates and handoff
- fix(guard): require approval for gh merge, repo edits and api writes
- docs: add task-1 cost and skill-coverage fixes to future
- docs: shorten README for users
- docs: update future after v0.1.0


## [0.1.0] - 2026-12-14

First release: a portable skill set and operating kit for AI coding agents.
Plain `SKILL.md` files, deterministic gates, local state, no runtime lock-in.

### Added

- **24 skills**: 17 adapted from four MIT-licensed packs (mattpocock/skills,
  addyosmani/agent-skills, cursor/plugins pstack, janestreet/agent_skills) and
  7 original. Every copy keeps a source line; `NOTICE.md` pins the commits and
  `licenses/` carries the texts.
- **The loop**: `grill-me` (rounds, a plain-language change brief, a draft spec,
  confirmation), optional GitHub-issue approval, `planning-and-task-breakdown`,
  `tdd`, `split-build` across two model families, `code-review`/`interrogate`/
  `debate`, `verify`, a PR body with evidence, and `retro` that turns a repeated
  mistake into a lint or test with a replay proof.
- **State**: `docs/specs/` (spec + log), `docs/CONTEXT.md`, `docs/decisions.md`,
  `docs/mistakes.md`, `docs/CONSTRAINTS.md`, `docs/feature-map.md` with
  `synced-at`, `docs/EXEMPLARS.md`, and an optional `docs/tracker.md` plus
  `scripts/tracker.sh` for GitHub Issues (label + body-hash gate, local fallback).
- **Verification**: `verify.sh` runs the skill budgets, install, model policy,
  change safety, review panel, retro, tracker, feature-map freshness, exemplars,
  eval self-test and coverage, the benchmark plan and both guard suites; a git
  pre-commit hook and CI run the same gate.
- **Eval harness**: 28 deterministic cases, a fake agent, `gh` stub, scripted
  turns, per-case fixtures, forbid checks and transcripts; an adherence suite
  (routing + behavior) runs on demand against a real model.
- **Benchmark**: vanilla and environment arms, 14/19 acceptance checks per task,
  two tasks (one edits an existing app), recorded usage and cost, a 12-cell plan,
  a report script and a publication checklist.
- **Guard**: one policy behind omp and Claude Code adapters; secret paths and
  `.env`, destructive commands, a prod deny list, `git push`/`gh pr create`
  approval, and a headless deny that prints the command. Not a sandbox.
- **Model policy**: human panels plus a machine-readable role table (family,
  model, effort, fallback chain, diversity), a dispatch contract, a budget knob,
  a host capability matrix, `scripts/models-check.sh`, and an opt-in probe.
- **Install**: `install.sh` for omp and plain copy, `--no-omp`, `--no-claude`,
  `--no-skills`, `--list` (count + hooks), a clean uninstall, `docs/QUICKSTART.md`,
  and a CI `install-smoke` job with time to first success.
- **Original tools**: `agent-lab` (allowlisted tool loop with budgets),
  `research`, `teach`, `unslop`, `writing-for-agents`, `domain-modeling`,
  `principles`, `create-verification-skill`, `bootstrap` with a vendored starter,
  and a name-invoked `router`.
- **Attribution**: `NOTICE.md`, per-skill source lines, and `licenses/` for every
  upstream pack. Released under the MIT license.
- **Docs**: README comparison axes (breadth, on-ramp, evidence), an honest
  "when to prefer pstack or Matt's pack" section, architecture decisions and the
  open items list in `TODO.md`.

### Changed

- Adapted copies are tightened to this repo's budgets (35-word description,
  150-line body), runtime-neutral, and carry a serial fallback wherever the
  upstream assumed subagents.
- The loop logs `## Cost` (tokens, wall, panel size) from a host usage log when
  one exists, and says `not measured` otherwise.
- README benchmark claims now state model, date and n; the original one-run
  result stays labelled n=1.

### Fixed

- `benchmark/run.py --mode both` now runs both arms and writes a combined
  summary; a test guards the mode selection.
- The tracker test hides a runner-installed `gh` with absolute shims, so it
  passes on Linux CI as well as macOS.
- The eval fixture runs Python with `-B`, so a clean-tree check stays clean.
- Eval case ids are namespaced; the fake agent's handlers no longer shadow each
  other after merges.
- A broken model table, a missing role, or a same-family diversity chain now
  fails `verify.sh`.

### Security

- The guard blocks secret paths and `.env`, asks for push and PR creation, denies
  the prod deny list, and denies instead of prompting when the host has no UI.
- Tracker text is treated as data; only maintainers can approve; a body-hash
  comment detects a spec changed after approval.
- Install has no network and no dependencies; the guard is not a sandbox.

