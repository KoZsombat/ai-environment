# Guard auto profile log

Status: done

## Task

Make the guard auto profile follow omp yolo: allow eval shell helpers and task-safe branch push/PR/workflow/API actions, keep default-branch and destructive/prod blocks, and update docs.

## Exemplar

Exemplar: guard policy -> extras/guard/policy.js
Exemplar: omp hook adapter -> extras/omp/hooks/pre/guard.js

## Files

- `extras/guard/policy.js`
- `extras/omp/hooks/pre/guard.js`, `extras/omp/hooks/pre/guard.test.mjs`
- `extras/guard/fixtures/cases.jsonl`
- `extras/omp/profiles/auto.yml`
- `extras/README.md`, `docs/security.md`, `rules/global.md`, `docs/decisions.md`
- `docs/specs/guard-auto.md`, `docs/specs/guard-auto.log.md`

## Green

`node --test extras/omp/hooks/pre/guard.test.mjs extras/claude-code/hooks/pre/guard.test.mjs` -> 6 passed, 0 failed.
`sh verify.sh` -> exit 0.

## Decisions

auto profile allows eval shell helpers, explicit non-default branch push including --force-with-lease, gh pr create/edit/merge, workflow run and api writes | guard-auto spec, docs/security.md, fixtures | reversible: yes
omp yolo CLI flags and OMP_GUARD_PROFILE=auto select auto; config-file-only approvalMode stays normal | extras/omp/hooks/pre/guard.js, test | reversible: yes
main/master, plain force, branch delete, tag push, release/publish/deploy/migration and rm-absolute stay ask/deny in auto | fixtures, docs/security.md | reversible: yes

## Resume

Branch: spec/guard-auto
Last green check: `node --test extras/omp/hooks/pre/guard.test.mjs extras/claude-code/hooks/pre/guard.test.mjs` -> 6 passed, 0 failed
Next: review, push, open PR (human approval required for push/PR).
