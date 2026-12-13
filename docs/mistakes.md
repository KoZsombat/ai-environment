# Mistakes and gates

One row per mistake class. A gate is stronger than a reminder.

| date | what the agent did | why wrong | gate added | commit |
| --- | --- | --- | --- | --- |
| 12-13 | README and docs claimed 14 skills after 4 were added | manual count drifted | `tests/skills-test.sh` checks that every skill folder is listed in the README | `bad0677` |
| 12-13 | three reference files were never linked from a skill | no reachability check | `tests/skills-test.sh` fails on an unlinked reference | `bad0677` |
