# Ground-up seed spec and per-task re-grill
Status: done
Tracker: none

## Change brief
- Problem: a fresh project needs a spec from zero, but the current flow pretends the whole design is knowable before any feature exists.
- Current behavior: `grill-me` requires every open question closed before `ready`, and `loop` builds tasks without a task-scoped re-grill.
- Proposed approach: write a coarse seed spec with deferred decisions tied to tasks, then run a bounded re-grill before each deferred task and update the same spec and log.
- What could break: a deferred decision may change scope or `ACCEPT`; the loop then stops for human approval instead of building.

## Problem

`workplace` can classify a new or empty project as `create`, but `grill-me` and `loop` have no
ground-up path: every question must be answered before the spec is ready, and a task cannot
reopen a deferred decision. A from-scratch spec is therefore either guessed too early or
refused.

## Outcome

An empty project can go from `workplace` create plan to a ground-up seed spec whose tasks
mark their deferred decisions. Before a deferred task, `loop` runs one bounded task-scoped
re-grill, records the answers in the same spec and log, then builds. No second spec or
0-to-prod scaffold is created.

## Decided

- No new skill: the behavior lives in `grill-me`, `planning-and-task-breakdown`, `loop` and
  `workplace`.
- `grill-me` has two scopes: a **seed spec** for a new/empty project asks only constraints,
  outcome and first vertical slice; a **task re-grill** reads the current spec, log and code
  and asks only that task's unresolved decisions.
- The spec template gains an optional `## Deferred` section, only for seed specs, with one
  line per deferred decision tied to a task number. `## Open questions` stays empty before
  `Status: ready`.
- `planning-and-task-breakdown` marks a task `Re-grill: task N` when deferred entries exist
  and resolves them before implementation.
- `loop` step 4 (and resume from `## Resume`) runs one bounded re-grill before a marked task,
  updates `## Decided`/`## Tasks`/the log, and stops for approval if scope or `ACCEPT`
  changes.
- `workplace` create track hands off to the seed spec and re-grill path and stays
  stack-neutral; 0-to-prod creation/benchmark stays not done.

## Non-goals

- No 0-to-prod scaffold, template or benchmark.
- No interactive re-grill on tasks that have no deferred decisions.
- No new state file; the spec and log stay the state.

## Constraints

- Every skill body stays within 150 lines and keeps description/fallback rules.
- Keep `docs/specs/README.md` compatible: one spec file and one log per feature.
- Tests must prove the skill contract strings without adding a new skill.

## Vocabulary

- seed spec: a ground-up spec that fixes only what the first vertical slice needs.
- re-grill: one bounded, task-scoped round of questions that settles deferred decisions.

## Tasks

- [ ] Update `skills/grill-me/SKILL.md`: two scopes, optional `## Deferred` template block,
      seed sizing and task re-grill procedure within 150 body lines.
- [ ] Update `skills/planning-and-task-breakdown/SKILL.md`: task `Re-grill` marker for
      deferred entries.
- [ ] Update `skills/loop/SKILL.md`: re-grill before a deferred task and on resume, with the
      scope/ACCEPT change stop.
- [ ] Update `skills/workplace/SKILL.md` and `references/plan.md`: create track hands off to
      seed spec + re-grill; drop the web-only wording.
- [ ] Extend `tests/workplace-test.sh` with seed/re-grill contract checks and update
      `docs/CONTEXT.md` glossary; run `sh verify.sh`.

## Verify

ACCEPT: sh tests/workplace-test.sh && sh tests/skills-test.sh

Also: `sh verify.sh`; read the seed spec + re-grill path end to end and confirm one spec file
is updated in place.

## Open questions

- (none)
