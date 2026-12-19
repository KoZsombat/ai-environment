# Delivery playbooks log

Status: done

## Task

Add `ship` and `handoff`, fold the bounded review loop into `code-review`, fold PR filing/comment rules into `loop/references/pr.md` and `contribute`, route post-PR work from `loop`, and update indices/tests without adding tstack's 10 skills.

## Exemplar

Exemplar: skill contract -> skills/ship/SKILL.md
Exemplar: reference contract -> skills/code-review/references/review-loop.md
Exemplar: PR body -> skills/loop/references/pr.md

## Files

- `skills/ship/SKILL.md`, `skills/ship/scripts/pr_state.py`
- `skills/handoff/SKILL.md`
- `skills/code-review/references/review-loop.md`, `skills/code-review/SKILL.md`
- `skills/loop/SKILL.md`, `skills/loop/references/pr.md`, `skills/contribute/SKILL.md`
- `skills/router/SKILL.md`
- `README.md`, `NOTICE.md`, `AGENTS.md`, `TODO.md`, `docs/decisions.md`
- `tests/ship-test.sh`, `tests/handoff-test.sh`, `tests/review-panel-test.sh`, `tests/contribute-test.sh`, `tests/auto-route-test.sh`, `verify.sh`
- `docs/specs/delivery-playbooks.md`, `docs/specs/delivery-playbooks.log.md`

## Green

`sh tests/ship-test.sh && sh tests/handoff-test.sh && sh tests/skills-test.sh` -> 30 + 16 + 333 passed, 0 failed.
`sh verify.sh` -> exit 0 (28/28 eval, guard 5/5).

## Decisions

ship is the only post-PR lane; ready mode stops open/unmerged and merge mode requires explicit user request and the merge gate | skills/ship/SKILL.md, tests/ship-test.sh | reversible: yes
pr_state.py is original and offline-testable with --json-file; no tstack code copied | skills/ship/scripts/pr_state.py, tests/ship-test.sh | reversible: yes
handoff owns takeover/modernize/catch-up and preserves author credit; close/cleanup needs permission | skills/handoff/SKILL.md, tests/handoff-test.sh | reversible: yes
review loop lives in code-review/references/review-loop.md (default 2 rounds, max 3) | code-review, review-panel-test.sh | reversible: yes
PR title/attribution/REST fallback and comment note/resolve rules fold into pr.md and contribute | loop/references/pr.md, contribute, contribute-test.sh | reversible: yes
counts move to 32 skills (18 adapted, 14 original), no 0-to-prod track | README, NOTICE, AGENTS, TODO, auto-route-test.sh | reversible: yes

## Resume

Branch: spec/delivery-playbooks
Last green check: `sh tests/ship-test.sh && sh tests/handoff-test.sh && sh tests/skills-test.sh` -> 30+16+333 passed
Next: review, push, open PR (human approval required for push/PR). Conflicts expected with spec/guard-auto and spec/seed-regrill branches on shared docs; rebase after they land.
