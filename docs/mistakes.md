# Mistakes and gates

One row per mistake class. A row without a runnable replay proof is rejected;
`python3 skills/retro/references/retro-enforce.py record --file docs/mistakes.md`
enforces the columns.

| mistake | enforcer | level | replay proof | status |
| --- | --- | --- | --- | --- |
| README and docs claimed 14 skills after 4 were added | `tests/skills-test.sh` | test | `sh tests/skills-test.sh` | active |
| three reference files were never linked from a skill | `tests/skills-test.sh` | test | `sh tests/skills-test.sh` | active |
| benchmark environment arm read zero skills | `benchmark/PROMPT.md` names `tdd` and `verify` | docs | `grep -q 'tdd and verify' benchmark/PROMPT.md` | active |
| benchmark had one run and no internal tests | `benchmark/acceptance.mjs` runs `npm test` and a browser flow | test | `grep -q 'npm test' benchmark/acceptance.mjs` | active |
| pre-commit and CI were absent | `.github/workflows/verify.yml` and the installed pre-commit hook | ci | `test -f .github/workflows/verify.yml` | active |
| a repeated mistake became another prose line instead of a failing check | `skills/retro/references/retro-enforce.py` via `skills/retro/references/enforce.md` | lint | `sh tests/retro-test.sh` | active |
