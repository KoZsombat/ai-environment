# T8: standalone skills, explicit invocation

Status: ready
Tracker: issue #1, child TBD

## Change brief

Every skill becomes usable with none of the others installed and no `docs/` in the repo. A cross-skill mention survives only as a pointer on a `Related:` line, and each pointer says what to do when the other skill is absent. `loop` stays the only skill allowed to say "run X, then Y". `tests/skills-test.sh` stops counting when a skill names another as a prerequisite and checks that each pointer carries a fallback. The cap rises to 26 for one addition: `router`, which maps a request to a skill only when I ask it to. Three evals prove `tdd`, `verify` and `code-review` finish alone in the docs-free fixture. Could break: the audit rewrites ~40 lines across 12 skills, so a careless edit can change behavior or drop a real hand-off that `loop` depends on.

## Problem

Twelve skills tell the agent to run another skill first (`agent-lab` → `create-verification-skill`, `interrogate` → `code-review`/`verify`, `split-build` → `tdd`/`verify`, `tdd` → `principles`). Each is a hard dependency when that skill is not installed, and nothing tests for it.

## Outcome

A skill file names another skill only on `Related:` lines whose clauses carry `fallback:` text; `loop` alone composes steps. `tests/skills-test.sh` fails on any other mention and on a missing fallback clause, and its own negative fixture proves it. `router` exists, is listed in `README.md` and `NOTICE.md`, and records a request-to-skill mapping. Eval cases `t8-alone-tdd`, `t8-alone-verify` and `t8-alone-review` run `tdd`, `verify` and `code-review` alone in a repo with no `docs/`, and each check asserts the artifact the skill must produce.

## Decided

- A cross-skill reference is a backticked skill name (`` `tdd` ``), so prose verbs like "verify" do not trip the test.
- `Related:` may repeat; each comma-separated clause is `<skill> (fallback: <text>)` with no commas inside the text.
- Any backticked other-skill name outside a `Related:` line fails, except in `loop` (composes by design) and `router` (its table is the contract). The source line (`>`) is exempt.
- `loop` keeps composing, but each delegated step names what to do when the skill, a subagent or the runtime is absent; this is read by a human, not the test.
- Audit rewrites wording only: no skill loses a hand-off it needs alone, and fallbacks are concrete next actions ("write the failing test yourself"), never "install it".
- `router` is original to this repo (the mapping is our own); its source line is `> Original to this repo.` and `NOTICE.md` gains an `## Original skills` entry so the index stays complete.
- `router` description is name-invoked: "Use only when I ask which skill applies. Maps the request to one skill in this set, or says none fits. It never governs a turn on its own." No `disable-model-invocation` key (authoring forbids it); the wording plus a body line "Invoke only when the user names it" is the guard.
- `router` ends a mapping with "no skill fits; say so and stop", never by invoking the chosen skill.
- The three evals reuse the existing docs-free `eval/fixture` and add no harness fields; the code-review case has the agent create the diff it reviews so no per-case fixture is needed.
- Count after this task is 23 of 26; `bootstrap` (T12) consumes the remaining room.

## Non-goals

- Auto-routing, routing hooks, or session-start behavior.
- The `bootstrap` skill (T12) and the `models.md`/reviewer work (T4).
- Routing evals, one per skill (P6, T10).
- Rewriting bodies for quality; only the dependency wording changes.
- Fixing the two skills whose source lines mention skills in prose; the source line is exempt.

## Constraints

- `MAX_SKILLS=26`; do not raise the description (35) or body (150) budgets.
- One skill added (`router`); no second addition in this task.
- No runtime names, model ids, hook names or new dependencies in any skill.
- `sh verify.sh` stays green; no network at install; the fixture stays docs-free.
- Existing eval ids keep their meaning; new cases are appended.

## Tasks

- [ ] Raise `MAX_SKILLS` to 26 in `tests/skills-test.sh` and add two checks: a backticked other-skill name outside `Related:` lines is a failure (skip `loop`, `router`, source lines), and every `Related:` clause names a skill with a `fallback:`. Add a self-test that copies a skill to a temp dir, injects "run `tdd` first", and fails the run unless the check catches it.
- [ ] Audit all 22 skill bodies: move each other-skill mention onto a `Related:` line with a concrete fallback, reword the sequence sentences in `interrogate`, `split-build`, `tdd`, `debate` and `domain-modeling`, and give each `loop` delegation its fallback. The check from task 1 now passes; `sh tests/skills-test.sh` is green.
- [ ] Add `skills/router/SKILL.md` (original, 29-word description, table mapping a request to one skill with "no fit" as a valid answer), plus a README index row and a NOTICE `## Original skills` entry. The skills-test finds it at 23 skills and in both files.
- [ ] Append eval cases `t8-alone-tdd`, `t8-alone-verify` and `t8-alone-review` to `eval/cases.jsonl` for `tdd`, `verify` and `code-review` alone: no `docs/` may be created, code the skill must not touch is checked with `git diff --quiet`, and the required artifact (`VERIFICATION.md`, `REVIEW.md`) is asserted by content. `python3 eval/run.py --list` shows them and `sh eval/selftest.sh` stays green.
- [ ] Update `docs/authoring.md` (cap 26, current 23; cross-skill rule and `Related:` form under Portability) and add one line to `docs/decisions.md` recording explicit invocation plus the fallback rule.

## Verify

ACCEPT: sh tests/skills-test.sh && grep -Eq '"id":"(t8-alone-tdd|t8-alone-verify|t8-alone-review)"' eval/cases.jsonl

Also: `sh eval/selftest.sh`; run `t8-alone-tdd`, `t8-alone-verify` and `t8-alone-review` against one agent (`AGENT_CMD=... python3 eval/run.py --case t8-alone-tdd`) and confirm each finishes in the docs-free fixture; delete the fallback from one `Related:` clause and confirm the test fails; ask "which skill do I use to check my tests?" and confirm `router` answers with a skill name and invokes nothing.

## Open questions

- (none)
