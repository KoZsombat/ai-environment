# Workplace plan before changes

Status: ready
Tracker: none

## Change brief
- Problem: `workplace` cannot set up a repo without first making changes, and it has no way to inspect an arbitrary project and hand off a concrete plan for approval.
- Current behavior: `workplace` describes create/refactor/setup tracks, but a run can start editing files before the user approves the direction, and it does not produce a standalone plan for any project, including an empty one.
- Proposed approach: have `workplace` read the current project (even empty), classify it as `create`, `refactor` or `operate`, and write one Markdown plan at `docs/workplace-plan.md` with exact steps plus a ready-to-paste `grill-me` start prompt. It creates no app or workplace files before approval.
- What could break: the skill body must stay within 150 lines and description within 35 words; references must stay linked; the 27-skill count is unchanged; the plan format becomes a contract that future edits can drift from.

## Problem
Pointing `workplace` at an arbitrary project (including an empty directory) has no safe read-only path. The agent needs to inspect what exists, classify the repo's state, and give the user a concrete, reviewable plan they can approve or grill before any files are created or changed.

## Outcome
- `skills/workplace/SKILL.md` instructs the agent to read the current project, even when empty, and classify it as `create` (empty/new), `refactor` (existing project) or `operate` (already high-trust, checks green).
- It writes exactly one plan at `docs/workplace-plan.md` with required sections `## Mode`, `## Audit`, `## Steps`, `## Start the loop`.
- `## Steps` is numbered, concrete file paths and commands, and distinct for the create track and refactor track.
- `## Start the loop` contains a ready-to-paste first prompt starting with `grill-me` pointing at `docs/workplace-plan.md`, e.g. "Grill me about docs/workplace-plan.md. Read that file first and turn it into a spec."
- The skill creates no app or workplace files before approval and never starts editing on its own; only the plan is written.
- `skills/workplace/SKILL.md` body is <=150 lines, description <=35 words, has the source line after frontmatter, every reference is linked, and the `Related` fallback is intact.
- No new skill is added; the 27-skill count is unchanged.
- `sh tests/workplace-test.sh` passes; `sh verify.sh` stays green.

## Decided
- Artifact path is `docs/workplace-plan.md` for all modes.
- Modes are `create` for an empty/new project, `refactor` for an existing project, and `operate` for an already high-trust project with green checks.
- The plan always includes `## Mode`, `## Audit`, `## Steps`, `## Start the loop`.
- Steps are numbered with concrete file paths and commands, and split into create-track vs refactor-track specifics.
- `## Start the loop` holds the first `grill-me` prompt pointing at the plan; the skill never starts editing by itself.
- No new skill and no change to the 27-skill count.
- Keep `skills/workplace/SKILL.md` body <=150 lines, description <=35 words, source line after frontmatter, every reference linked, and the Related fallback intact.

## Non-goals
- No new skill and no changes to the skill count.
- No app code, workplace docs or state files created before approval.
- No automatic start of `grill-me` or any spec loop by the skill itself.
- No changes to `loop`, `swarm`, starter templates or other skills.
- No new dependencies or stack-specific rules.

## Constraints
- Plain Markdown skill; POSIX sh tests; no network.
- Existing skill budgets: body <=150 lines, description <=35 words; source line after frontmatter.
- Every reference linked; `Related` fallback kept intact.
- Existing docs/ state layout; the plan is the only file written before approval.
- The 27-skill count stays unchanged; README, NOTICE, AGENTS and future docs remain consistent.
- `sh verify.sh` stays green.

## Tasks
- [x] Update `skills/workplace/SKILL.md` to read the current project (even empty), classify `create`/`refactor`/`operate`, write only `docs/workplace-plan.md` with `## Mode`, `## Audit`, `## Steps`, `## Start the loop`, and make no app/workplace edits before approval; keep body <=150 lines, description <=35 words, source line, linked references and `Related` fallback.
- [x] Define concrete, numbered create-track and refactor-track steps with exact file paths and commands, plus the ready-to-paste `grill-me` prompt pointing at `docs/workplace-plan.md`.
- [x] Ensure any references used by the skill are linked and consistent with the contract; keep the 27-skill count unchanged.
- [x] Add `tests/workplace-test.sh` assertions for the plan path, modes, required headings, create/refactor steps, `grill-me` start prompt, no-edit-before-approval rule, skill budgets, linked references, Related fallback and unchanged skill count.
- [x] Run the ACCEPT command and `sh verify.sh`.

## Verify
ACCEPT: sh tests/workplace-test.sh
Also: sh verify.sh

## Open questions
- (none)
