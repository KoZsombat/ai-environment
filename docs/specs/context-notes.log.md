# Context notes log

Status: done

## Task

Enable omp notes-backed context in a shared launcher overlay with no threshold cap, add the portable note-refresh rule, and verify install and docs.

## Exemplar

Exemplar: omp profile -> extras/omp/profiles/auto.yml
Exemplar: launchers -> extras/omp/bin/omp-auto

## Files

- `extras/omp/profiles/context.yml`
- `extras/omp/bin/omp-normal`, `omp-auto`, `omp-normal.cmd`, `omp-auto.cmd`
- `rules/global.md`
- `extras/README.md`, `docs/CONTEXT.md`, `docs/decisions.md`
- `tests/context-notes-test.sh`, `tests/install-test.sh`, `verify.sh`
- `docs/evidence/context-notes/accept.txt`, `docs/evidence/context-notes/verify.txt`

## Red

`sh tests/context-notes-test.sh` -> 12 passed, 15 failed (profile, launchers, rule, README and install absent).

## Green

`sh tests/context-notes-test.sh` -> 22 passed, 0 failed.
`sh verify.sh` -> exit 0.
Review fixes: launcher checks now match the executable `--config` line instead of any substring; a negative fixture proves a comment-only overlay fails.

## Review panel

reviewer-a (Standards) -> `commandcode/deepseek/deepseek-v4.1-flash:low` (DeepSeek), tokens: not measured, wall: 3m23s
reviewer-b (Spec) -> `commandcode/deepseek/deepseek-v4.1-flash:low` (DeepSeek), tokens: not measured, wall: 4m3s
panel 2 reviewers, 1 family: cross-family panel was not met
panel total tokens: not measured, wall: 7m26s

## Cost context-notes

budget: standard
panel: 2
tokens: not measured
wall: not measured

## Decisions

shipped notes-backed context as a shared launcher overlay with no threshold cap | extras/omp/profiles/context.yml; tests/context-notes-test.sh | reversible: yes
kept the note-refresh instruction portable in rules/global.md | rules/global.md:17; tests/context-notes-test.sh | reversible: yes

## Resume

Branch: spec/context-notes
Last green check: `sh tests/context-notes-test.sh` -> 22 passed, 0 failed
Next: open PR for review.
