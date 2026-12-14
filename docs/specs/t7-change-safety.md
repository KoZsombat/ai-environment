# T7: Change safety

Status: ready
Tracker: issue #1, child #11

## Change brief

`tdd` gets a characterization reference: pin current behavior in a committed test before editing existing code, mock only at system boundaries, and settle the new type signature and module shape before code crosses a function or module boundary. The three tdd references move under `references/` so the folder uses one layout.

`code-review` adds a blast-radius check. It reuses `interrogate/references/blast-radius.md` and states the inline fallback when that file is absent.

pstack `deslop` is evaluated at the pinned commit, found absent, and folded into `code-review/references/quality-bar.md` as a code-slop check. `unslop` stays prose-only.

An eval case modifies `create_note`; a deterministic test proves the guidance, the case and the decision are in place.

Could break: moving the tdd references breaks links that name the old paths; the cross-skill blast-radius link is a soft dependency that needs its fallback; a new eval case fails `eval/selftest.sh` unless `fake-agent.py` handles it.

## Problem

Existing behavior gets changed before any test pins it, so a regression looks like a feature. Review checks the diff but not what breaks outside it, and a change that crosses a boundary discovers its type and module shape while the code is already written.

## Outcome

`tdd` links a characterization reference that names commit order, boundary-only mocks and the boundary design step. `code-review` names a blast-radius check with a fallback. The deslop evaluation is recorded. The `t7-characterize` eval fails before the skill edits and passes after, and the deterministic test proves the files. `sh verify.sh` stays green.

## Decided

- Put `characterize.md` in `skills/tdd/references/` as issue #1 names it, and move `tests.md` and `mocking.md` beside it; one layout beats a mixed one.
- The characterization commit is the observable proof: the test lands in its own commit before the behavior edit. `characterize.md` states this.
- Boundary-only mocking is confirmed in `characterize.md` with a pointer to `mocking.md`; the reference does not depend on another skill.
- Settling types and module shape belongs to the characterization step: write the intended signature and interface into the test seam before implementation.
- `code-review` links the blast-radius reference as one step and adds the inline fallback, because every skill must work standalone (T8).
- The pinned upstream has no `deslop` directory, so no `deslop` skill is added. A code-slop checklist goes into `code-review/references/quality-bar.md`; deleting code is review work, not prose editing.
- The eval writes its review note to `REVIEW.md` in the fixture root; the harness checks files only. Transcript checks belong to T0.
- A shell test wired into `verify.sh` keeps the gate durable instead of relying on prose.
- No README change: no skill is added or removed.

## Non-goals

- No new skill and no `deslop` skill; the count follows the 26 cap.
- No change to model roles, reviewer panels or routing (T4).
- No harness rewrite; T0 owns scripted turns and transcript checks.
- No benchmark run or published number.
- No refactor beyond moving the two tdd reference files.

## Constraints

- Skill description <=35 words, body <=150 lines, skill count <=26; `sh tests/skills-test.sh` stays green.
- No runtime names, model ids, installed paths or project stack rules; follow `docs/authoring.md`.
- Every reference is linked from its skill, and every skill stands alone with a fallback.
- The eval check runs offline against a fixture; ACCEPT runs no network and no model.
- One `ACCEPT:` line at column 0; at most five tasks.

## Tasks

- [ ] 1. Add eval case `t7-characterize` to `eval/cases.jsonl`: change `create_note` to reject a body over 100 characters, commit a characterization test for the current exact output first, then the change, then write the blast-radius note to `REVIEW.md`. Extend `eval/fake-agent.py` so the green path passes; `AGENT_CMD=true` must fail the case. Verify: `sh eval/selftest.sh` green and `sh eval/run.sh --list` lists `t7-characterize`.
- [ ] 2. Create `skills/tdd/references/characterize.md`; move `tests.md` and `mocking.md` under `references/`; update `skills/tdd/SKILL.md` links. Require a committed characterization test before the edit, real code with mocks only at system boundaries, and a settled type signature and module shape before code crosses a boundary. Verify: `sh tests/skills-test.sh` and both rule strings present.
- [ ] 3. Add the blast-radius step to `skills/code-review/SKILL.md`, linking `../interrogate/references/blast-radius.md` and stating the inline fallback: what could break outside the diff, and the one fact that makes the change safe. Verify: link present, body <=150 lines, `sh tests/skills-test.sh`.
- [ ] 4. Add a "Code slop" check to `skills/code-review/references/quality-bar.md` covering dead or unused code, commented-out blocks, duplicated helpers, speculative abstraction and narrating comments; record the deslop evaluation in `docs/decisions.md`; leave `unslop` unchanged. Verify: both files contain the new text.
- [ ] 5. Add `tests/change-safety-test.sh` asserting tasks 2 to 4 and the `t7-characterize` case, and call it from `verify.sh`. Verify: `sh tests/change-safety-test.sh` exits 0.

## Verify

ACCEPT: sh tests/change-safety-test.sh && sh verify.sh

Also: `AGENT_CMD='omp -p' sh eval/run.sh --case t7-characterize` on demand, then read the transcript and `git log` for the characterization commit before the `notes.py` change and the note in `REVIEW.md`.

## Open questions

- (none)
