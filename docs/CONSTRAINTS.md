# Constraints

Last reviewed: 2026-12-13

## Floor

- No new suppression comments: ignore, disable, noqa, type-ignore.
- No unimplemented stubs or empty catch blocks.
- No skipped or deleted tests without a reason in the commit message.
- No secrets in source.
- This file is not weakened to make a change pass.

## Enforced with numbers

| Dimension | Rule | Checked by | Runs at |
| --- | --- | --- | --- |
| Skill count | 24 or fewer | `tests/skills-test.sh` | every edit |
| Description | 35 words or fewer | `tests/skills-test.sh` | every edit |
| Body | 150 lines or fewer | `tests/skills-test.sh` | every edit |
| Rules | 20 lines or fewer | `tests/skills-test.sh` | every edit |
| References | every reference linked from its skill | `tests/skills-test.sh` | every edit |
| Index | every skill listed in the README | `tests/skills-test.sh` | every edit |

## Measured, not yet enforced

| Metric | Today | Direction |
| --- | --- | --- |
| eval pass rate | 5/5 real omp eval cases | must not fall |
| v2 acceptance fixture | 14/14 checks | must not fall |
| benchmark acceptance | vanilla 14/14; environment 14/14 | must not fall |
| benchmark efficiency | environment -70.1% tokens, -41.5% wall time | must not regress |
| first-pass verify rate | not measured separately | must not fall |

## Exceptions

| Rule | Path | Reason | Owner | Expires |
| --- | --- | --- | --- | --- |
