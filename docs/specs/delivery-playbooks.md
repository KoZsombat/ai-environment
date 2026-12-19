# Delivery playbooks from tstack gaps
Status: done
Tracker: none

## Change brief
- Problem: the kit has no post-PR lane, bounded review loop, PR filing/comment rules or way to inherit old work with credit, all of which tstack covers.
- Current behavior: `loop` stops at opening a PR; `code-review` runs one panel; `pr.md` and `contribute` omit attribution, REST fallback, title and comment rules.
- Proposed approach: add two skills (`ship`, `handoff`), fold the review loop, PR details and comment rules into existing skills, and keep the set small.
- What could break: `ship` could be read as granting merge permission; its text must defer permissions to the profile and require an explicit merge request. Counts and README/router indices must stay consistent.

## Problem

The loop ends at PR creation. There is no procedure for watching an open PR through CI
and review, no bounded re-review after findings are fixed, no old-work takeover or
cleanup path with credit preservation, and the PR reference lacks tstack's filing and
comment details.

## Outcome

After a PR opens, `ship` can watch it with a deterministic status script, verify and fix
findings newer than the last push, rebase on drift, stop at ready, and merge only when
explicitly asked. `handoff` resumes or clears a PR, branch or old thread while preserving
author credit and checking intent. `code-review` has a bounded re-review loop. PR bodies
and comments carry attribution, secret previews, existing-PR checks and REST fallback.

## Decided

- Two new original skills, not ten copies: `ship` owns post-PR watching/fixing/merge gate;
  `handoff` owns takeover, modernization and catch-up. Both are original text inspired by
  tstack, attributed in `NOTICE.md` as ideas, not copied code.
- `ship` grants no permissions. `ready` is the default and stops open/unmerged; `merge`
  requires an explicit user request, the merge gate, and no `--admin`/auto-merge.
- `ship` ships a dependency-free `scripts/pr_state.py` using `gh pr view --json`; tests run
  offline with `--json-file`. No new dependency and no network in tests.
- Review loop folds into `code-review/references/review-loop.md`: default budget 2 rounds
  (max 3), fresh re-review, verify/dispute findings, scope-growth stop.
- PR filing details fold into `loop/references/pr.md`: why-first titles, existing-PR check,
  `Agent:` attribution line, secret preview, REST fallback, `Tests kept: none`.
- Comment format and reply rules fold into `contribute` and `ship`: attribution callout,
  secret preview, reply with commit SHA and check result, resolve only after push and green.
- Counts update to 32 skills (18 adapted, 14 original); README, router, NOTICE, AGENTS and
  TODO records stay consistent. No 0-to-prod or scaffold track.
- Update `loop` routing to hand post-PR work to `ship`; keep the loop's human-merge rule.

## Non-goals

- No T3 Code or other host-specific watcher API; portable commands only.
- No copy of tstack's `pr-wait` script; our status script is original and tested offline.
- No auto-merge, merge queue handler, or permission grant in skill prose.
- No new dependency.

## Constraints

- Every skill description <=35 words, body <=150 lines, source line, linked references,
  `Related:` fallbacks; no hidden skill mentions except in `loop`/`router`.
- Keep existing `tests/skills-test.sh` PR heading tokens (`What`, `Why`, `Could break`,
  `ACCEPT`, `Evidence`) and "stop at" text in `loop/references/pr.md`.
- Update exact-count tests in `tests/auto-route-test.sh` with the new count contracts.
- `verify.sh` runs both new test scripts.

## Vocabulary

- gate: check/review/merge state from `pr_state.py` and the merge checklist.
- ready mode: stop with the PR open, unmerged and merge-gated.
- handoff: continuing or closing existing work without losing author credit or intent.

## Tasks

- [ ] Add `skills/ship/SKILL.md` and `skills/ship/scripts/pr_state.py` with offline parser.
- [ ] Add `skills/handoff/SKILL.md` for takeover, MODERNIZE/REWORK/CLOSE and catch-up.
- [ ] Add `skills/code-review/references/review-loop.md` and link it from `code-review`.
- [ ] Extend `skills/loop/references/pr.md` and `skills/contribute/SKILL.md` with filing and
      comment rules; route post-PR work from `loop`.
- [ ] Add `tests/ship-test.sh` and `tests/handoff-test.sh`, wire both into `verify.sh`, and
      update README/router/NOTICE/AGENTS/TODO/count tests/decisions.
- [ ] Run ACCEPT and `sh verify.sh`.

## Verify

ACCEPT: sh tests/ship-test.sh && sh tests/handoff-test.sh && sh tests/skills-test.sh

Also: `sh verify.sh`; inspect `pr_state.py` output on ready, pending and hold fixtures and
confirm offline tests never call `gh`.

## Open questions

- (none)
