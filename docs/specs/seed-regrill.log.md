# Seed spec and re-grill log

Status: done

## Task

Add ground-up seed specs with task-tied `## Deferred` entries and a bounded task-scoped re-grill before deferred tasks, folded into existing skills with no new skill or 0-to-prod track.

## Exemplar

Exemplar: skill contract -> skills/grill-me/SKILL.md
Exemplar: handoff -> skills/workplace/references/plan.md

## Files

- `skills/grill-me/SKILL.md`
- `skills/planning-and-task-breakdown/SKILL.md`
- `skills/loop/SKILL.md`
- `skills/workplace/SKILL.md`, `skills/workplace/references/plan.md`
- `docs/CONTEXT.md`, `docs/decisions.md`
- `tests/workplace-test.sh`
- `docs/specs/seed-regrill.md`, `docs/specs/seed-regrill.log.md`

## Green

`sh tests/workplace-test.sh && sh tests/skills-test.sh` -> 89 passed (workplace) and 315 passed (skills).
`sh verify.sh` -> exit 0.

## Decisions

seed spec asks only constraints, outcome and first slice; later decisions go in `## Deferred` tied to tasks | skills/grill-me/SKILL.md, tests/workplace-test.sh | reversible: yes
planning marks deferred tasks `Re-grill: task N`; loop runs one bounded task re-grill before build and on resume, stopping if scope or ACCEPT changes | skills/planning-and-task-breakdown/SKILL.md, skills/loop/SKILL.md | reversible: yes
workplace create plan stays plan-only and hands off to seed spec + re-grill; 0-to-prod scaffolding stays out | skills/workplace/SKILL.md, skills/workplace/references/plan.md | reversible: yes

## Resume

Branch: spec/seed-regrill
Last green check: `sh tests/workplace-test.sh && sh tests/skills-test.sh` -> 89 + 315 passed, 0 failed
Next: review, push, open PR (human approval required for push/PR).
