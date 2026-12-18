# Workplace plan before changes

Status: ready
Tracker: none

## Change brief
- Problem: `workplace` cannot plan a workplace without first making changes, and it has no way to inspect an arbitrary project and hand the plan to the normal loop for approval.
- Current behavior: `workplace` mixes planning with execution stages (idea, interview, plan, distribute, build, lock rules, orchestrate), so a run can start editing files before the user approves the direction, and it does not produce a standalone plan for any project, including an empty one.
- Proposed approach: make `workplace` plan-only. It reads the current project (even empty), classifies it as `create`, `refactor` or `operate`, writes one Markdown plan at `docs/workplace-plan.md` with exact steps plus a ready-to-paste handoff prompt, and stops. Actual creation, refactor and orchestration belong to the normal loop (`grill-me`, `planning-and-task-breakdown`, `loop`).
- What could break: the skill body must stay within 150 lines and description within 35 words; references must stay linked and the execution-stage references removed; the 27-skill count is unchanged; the plan format becomes a contract that future edits can drift from.

## Problem
Pointing `workplace` at an arbitrary project (including an empty directory) has no safe read-only path. The agent needs to inspect what exists, classify the repo's state, and give the user a concrete, reviewable plan they can approve or grill before any files are created or changed. Executing create/refactor/orchestration stages inside `workplace` also bypasses that approval gate and duplicates the loop.

## Outcome
- `skills/workplace/SKILL.md` is plan-only: it instructs the agent to read the current project, even when empty, and classify it as `create` (empty/new), `refactor` (existing project) or `operate` (already high-trust, checks green).
- It writes exactly one plan at `docs/workplace-plan.md` with required sections `## Mode`, `## Audit`, `## Steps`, `## Start the loop`, in the format of `skills/workplace/references/plan.md`.
- The plan's `## Steps` is numbered, concrete file paths and commands, and distinct for the create, refactor and operate tracks.
- `## Start the loop` contains the ready-to-paste prompt: "Grill me about docs/workplace-plan.md. Read that file first and turn it into a spec."
- The skill creates no app or workplace files before approval and never starts editing or executing stages on its own; only the plan is written, then it stops and shows the handoff prompt.
- Creation, refactor and orchestration execution live in the normal loop (`grill-me`, `planning-and-task-breakdown`, `loop`), not in `workplace`.
- `skills/workplace/SKILL.md` body is <=150 lines, description <=35 words, has the source line after frontmatter, every reference is linked, and the `Related` fallback is intact.
- Unused execution-stage reference files (`pipeline.md`, `environment.md`, `refactor.md`, `orchestration.md`, `program-check.sh`) are removed; `references/plan.md` keeps concrete tracks and has no link to a deleted file.
- No new skill is added; the 27-skill count is unchanged.
- `sh tests/workplace-test.sh` passes; `sh verify.sh` stays green.

## Decided
- Artifact path is `docs/workplace-plan.md` for all modes.
- Modes are `create` for an empty/new project, `refactor` for an existing project, and `operate` for an already high-trust project with green checks.
- The plan always includes `## Mode`, `## Audit`, `## Steps`, `## Start the loop`.
- Steps are numbered with concrete file paths and commands, and split into create-track vs refactor-track specifics.
- `workplace` only writes the plan and hands off; it does not execute create, refactor or orchestration stages. The generated plan's Steps still contain concrete create and refactor steps.
- `## Start the loop` holds the first prompt pointing at the plan; the skill never starts editing or the loop by itself.
- No new skill and no change to the 27-skill count.
- Keep `skills/workplace/SKILL.md` body <=150 lines, description <=35 words, source line after frontmatter, every reference linked, and the Related fallback intact.

## Non-goals
- No new skill and no changes to the skill count.
- No app code, workplace docs or state files created before approval.
- No automatic start of `grill-me` or any spec loop execution by the skill itself.
- No changes to `loop`, `swarm`, starter templates or other skills.
- No new dependencies or stack-specific rules.

## Constraints
- Plain Markdown skill; POSIX sh tests; no network.
- Existing skill budgets: body <=150 lines, description <=35 words; source line after frontmatter.
- Every reference linked; `Related` fallback kept intact; no unlinked or dead references.
- Existing docs/ state layout; the plan is the only file written before approval.
- The 27-skill count stays unchanged; README, NOTICE, AGENTS and future docs remain consistent.
- `sh verify.sh` stays green.

## Tasks
- [x] Trim `skills/workplace/SKILL.md` to plan-only: read the current project (even empty), classify `create`/`refactor`/`operate` with evidence, write only `docs/workplace-plan.md` with `## Mode`, `## Audit`, `## Steps`, `## Start the loop`, stop and show the handoff prompt; remove execution stages; keep body <=150 lines, description <=35 words, source line, linked reference and `Related` fallback.
- [x] Keep `skills/workplace/references/plan.md` with concrete create/refactor/operate tracks and required headings, inlining anything that pointed to a deleted reference.
- [x] Remove unused execution-stage references (`pipeline.md`, `environment.md`, `refactor.md`, `orchestration.md`, `program-check.sh`) and ensure no unlinked reference remains.
- [x] Update `tests/workplace-test.sh`: keep loop/swarm/starter and plan-contract checks, drop assertions for removed references/stages, add assertions that `workplace` executes no creation stages and only writes the plan.
- [x] Update README and contradictory `future.md` lines to plan-only wording while keeping the 27-skill count unchanged.
- [x] Run the ACCEPT command and `sh verify.sh`.

## Verify
ACCEPT: sh tests/workplace-test.sh
Also: sh verify.sh

## Open questions
- (none)
