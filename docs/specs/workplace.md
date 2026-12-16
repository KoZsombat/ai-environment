# Integrated workplace and orchestrator

Status: ready
Tracker: none

## Change brief
- Problem: the kit builds one feature well but has no integrated path from an idea to a trustworthy workplace with owned-path issues, and no orchestration for several features in one session.
- Current behavior: bootstrap only copies a starter into an empty directory; loop owns one feature per session; the workplace idea is named but not implemented.
- Proposed approach: add the `workplace` skill for create/refactor/setup and issue handoff; make the main agent the orchestrator in `loop` for one or many ready specs; extend the starter with program, mistake, and feature-map gates.
- What could break: more skills and state files increase prose weight and drift; the orchestrator rules add process for small single-feature changes.

## Problem
An agent needs a repo where any agent can take a small issue, prove its own result and land it without a human reading every diff. The kit has pieces but no integrated workplace setup or multi-feature orchestration.

## Outcome
- `skills/workplace/SKILL.md` and its references describe the full pipeline, create/refactor tracks, guardrails, and orchestration.
- `skills/loop/SKILL.md` allows one or many ready features through one orchestrator and points at `references/program.md`; `swarm` follows the same rules.
- `templates/starter/` ships docs/feature-map.md, docs/mistakes.md, docs/program.md with deterministic check scripts and tests.
- The 26-skill cap is removed from tests and docs.
- README explains plain-chat use without installing skills.

## Decided
- One new skill: `workplace` (user answer).
- Full ShipLARP front half integrated across existing skills, issues and tracker.
- Main agent is always the orchestrator, with a serial fallback when subagents are unavailable.
- Existing repos use the in-place incremental refactor path.
- No skill cap.

## Non-goals
- No separate runner, supervisor or ShipLARP repo.
- No stack-specific lint packs or app generator.
- No production operation, canaries, chaos tests or A/B tests.
- No new dependencies.

## Constraints
- Plain Markdown skills, POSIX sh scripts, no network in tests.
- Skill descriptions <=35 words; skill bodies <=150 lines.
- Existing docs/ state layout; no second state convention.
- PR opened only after review and verify pass.

## Tasks
- [x] Add workplace skill and references.
- [x] Extend loop and swarm for orchestration.
- [x] Extend starter gates and tests.
- [x] Remove cap and update docs.
- [x] Add plain-chat README section.
- [x] Run verify and review.

## Verify
ACCEPT: sh tests/workplace-test.sh
Also: sh verify.sh

## Open questions

- (none)
