# Auto-route log

Status: done

## Task

Add the `auto-route` skill beside explicit `router`, add the route-first rule, and update indexes, counts and tests.

## Exemplar

Exemplar: original skill -> skills/split-build/SKILL.md
Exemplar: skill body -> skills/verify/SKILL.md

## Files

- `skills/auto-route/SKILL.md`
- `rules/global.md`, `README.md`, `NOTICE.md`, `AGENTS.md`, `future.md`, `docs/CONTEXT.md`, `docs/decisions.md`
- `tests/auto-route-test.sh`, `verify.sh`
- `docs/evidence/auto-route/accept.txt`, `docs/evidence/auto-route/verify.txt`

## Red

`sh tests/auto-route-test.sh` -> 3 passed, 11 failed (skill, README/NOTICE/AGENTS/future counts and route rule absent).

## Green

`sh tests/auto-route-test.sh` -> 37 passed, 0 failed.
`sh verify.sh` -> exit 0.
Review fixes: the no-match path skips confirmation; named skills never let unnamed matches skip confirmation; `Related` sits after the source line and guardrails are grouped under `## Rules`; dead test helper removed; tests cover the no-match and unnamed-match paths.

## Review panel

reviewer-a (Standards) -> `commandcode/deepseek/deepseek-v4.1-flash:low` (DeepSeek), tokens: not measured, wall: 6m3s
reviewer-b (Spec) -> `commandcode/deepseek/deepseek-v4.1-flash:low` (DeepSeek), tokens: not measured, wall: 3m21s
panel 2 reviewers, 1 family: cross-family panel was not met
panel total tokens: not measured, wall: 9m24s

## Cost auto-route

budget: standard
panel: 2
tokens: not measured
wall: not measured

## Decisions

added auto-route as a separate skill beside explicit router | skills/auto-route/SKILL.md; tests/auto-route-test.sh | reversible: yes
confirm the unnamed selected skills unless the user named every selected skill | skills/auto-route/SKILL.md; tests/auto-route-test.sh | reversible: yes

## Resume

Branch: spec/auto-route
Last green check: `sh tests/auto-route-test.sh` -> 37 passed, 0 failed
Next: open PR for review.
