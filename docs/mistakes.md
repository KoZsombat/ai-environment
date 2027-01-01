# Mistakes and gates

One row per mistake class. A row without a runnable replay proof is rejected;
`python3 skills/retro/references/retro-enforce.py record --file docs/mistakes.md`
enforces the columns.

| mistake | enforcer | level | replay proof | status | eval |
| --- | --- | --- | --- | --- | --- |
| README and docs claimed 14 skills after 4 were added | `dev/tests/skills-test.sh` | test | `sh dev/tests/skills-test.sh` | active | no-eval: the skill index count is a repo docs fact checked by dev/tests/skills-test.sh |
| three reference files were never linked from a skill | `dev/tests/skills-test.sh` | test | `sh dev/tests/skills-test.sh` | active | no-eval: reference reachability is a repo layout check in dev/tests/skills-test.sh |
| benchmark environment arm read zero skills | `dev/benchmark/PROMPT.md` names `tdd` and `verify` | docs | `grep -q 'tdd and verify' dev/benchmark/PROMPT.md` | active | no-eval: benchmark prompt wording is a static grep and eval tests stay offline without model spend |
| benchmark had one run and no internal tests | `dev/benchmark/acceptance.mjs` runs `npm test` and a browser flow | test | `grep -q 'npm test' dev/benchmark/acceptance.mjs` | active | no-eval: benchmark harness structure is repo tooling proved by dev/eval/selftest.sh, not agent behavior |
| pre-commit and CI were absent | `.github/workflows/verify.yml` and the installed pre-commit hook | ci | `test -f .github/workflows/verify.yml` | active | no-eval: CI workflow presence is repo infrastructure checked by verify.sh, not agent behavior |
| a repeated mistake became another prose line instead of a failing check | `skills/retro/references/retro-enforce.py` via `skills/retro/references/enforce.md` | lint | `sh dev/tests/retro-test.sh` | active | t6-enforce |
