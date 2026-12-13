# Mistakes and gates

One row per mistake class. A gate is stronger than a reminder.

| date | what the agent did | why wrong | gate added | commit |
| --- | --- | --- | --- | --- |
| 12-13 | README and docs claimed 14 skills after 4 were added | manual count drifted | `tests/skills-test.sh` checks that every skill folder is listed in the README | `bad0677` |
| 12-13 | three reference files were never linked from a skill | no reachability check | `tests/skills-test.sh` fails on an unlinked reference | `bad0677` |
| 12-13 | benchmark environment arm read zero skills | the prompt never named a skill and the task had a spec | benchmark prompt names `tdd` and `verify`; the environment trace now reads both | `this commit` |
| 12-13 | benchmark had one run and no internal tests | acceptance only checked HTTP and one root page | `npm test` and a Playwright browser flow are acceptance checks | `this commit` |
| 12-13 | pre-commit and CI were absent | `verify.sh` was manual | `.git/hooks/pre-commit` installed; `.github/workflows/verify.yml` added | `this commit` |
