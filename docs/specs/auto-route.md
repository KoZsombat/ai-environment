# Auto-route a prompt to installed skills

Status: done
Tracker: none

## Change brief
- Problem: matching skills don't run unless you name them or ask.
- Current behavior: skills fire only on explicit mention or `router`.
- Proposed approach: add an auto-router skill that checks installed skills, picks every match, confirms the picks unless you named them, then applies them.
- What could break: the new skill adds a confirmation turn when skills aren't named; docs, counts and tests need updating.

## Problem
A normal request can match one or more installed skills, but the kit only applies a skill when the user names it or asks `router` which one applies. Applicable skills are missed, and the user has no chance to check a selection before work starts.

## Outcome
- `skills/auto-route/SKILL.md` exists: original source line, description <=35 words, body <=150 lines, one job.
- On a request, the skill checks the installed skill catalog, selects every skill whose job matches the prompt, shows the selected skill names and one-line reasons, and waits for a yes before starting the work. If the user named the skill(s), it skips confirmation and applies them. If none match, or the host exposes no catalog, it says so and continues the request without a skill.
- It loads each selected skill's `SKILL.md` and follows it; conflicting selected skills are surfaced before acting.
- `router` stays explicit-only: it answers one skill name when asked and never routes a turn on its own.
- README, NOTICE, AGENTS and future list 27 skills (18 adapted, 9 original) and include `auto-route`; `rules/global.md` routes first (<=20 lines).
- `sh tests/auto-route-test.sh` passes; `sh verify.sh` stays green.

## Decided
- Add a separate `auto-route` skill and leave `router` explicit-only (user answer).
- Confirm the selected skills before starting work unless the user named them (user answer).
- Select every matching skill, not one; no match or no catalog means continue without a skill.
- Match against the installed skill catalog the host exposes, not the README table; the repo map stays in `router`.
- The body names no other skill except a `Related:` clause with a fallback; no runtime, tool or installed-path names.
- Exemplar: original skill -> `skills/split-build/SKILL.md`; skill body -> `skills/verify/SKILL.md`.

## Non-goals
- No change to `router`'s explicit behavior.
- No automatic invocation without confirmation when the user did not name the skill(s).
- No changes to skill discovery, install layout or hooks.
- No hard gate forcing the skill to load on every turn beyond its description and the rule line.

## Constraints
- Plain Markdown skills; no stack rules; POSIX sh tests.
- Existing skill budgets, mention rule, README index and NOTICE checks pass.
- One new skill; no skill count cap.
- `rules/global.md` stays at or under 20 lines.

## Vocabulary
- auto-route - the skill that selects every installed skill matching a prompt, confirms the selection unless the user named the skills, then applies them.

## Tasks
- [x] Add `skills/auto-route/SKILL.md` with installed-catalog selection, the confirmation gate, the named-skill skip, the no-match path and conflict handling; list it in README, NOTICE, AGENTS and future counts.
- [x] Add the route-first line to `rules/global.md` (<=20 lines) without changing `router`.
- [x] Add `tests/auto-route-test.sh` and register it in `verify.sh`; assert the budget, source line, index entries, confirmation gate, named-skill skip, no-match path, conflict handling, Related fallback, route rule and that `router` stays explicit-only.
- [x] Record the term and decision in `docs/CONTEXT.md` and `docs/decisions.md`, then run the ACCEPT and `sh verify.sh`.

## Verify
ACCEPT: sh tests/auto-route-test.sh
Also: sh verify.sh

## Open questions
- (none)
