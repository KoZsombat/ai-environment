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
| Skill count | 26 or fewer | `tests/skills-test.sh` | every edit |
| Description | 35 words or fewer | `tests/skills-test.sh` | every edit |
| Body | 150 lines or fewer | `tests/skills-test.sh` | every edit |
| Rules | 20 lines or fewer | `tests/skills-test.sh` | every edit |
| References | every reference linked from its skill | `tests/skills-test.sh` | every edit |
| Index | every skill listed in the README | `tests/skills-test.sh` | every edit |

## Measured, not yet enforced

| Metric | Today | Direction |
| --- | --- | --- |
| eval pass rate | 27/27 task cases with the fake agent; real-model pass rate not recorded | must not fall |
| adherence suite | 11/11 dry run, labelled unmeasured; real-model pass rate not recorded | must not fall |
| v2 acceptance fixture | 14/14 checks | must not fall |
| benchmark acceptance (v2) | DeepSeek: vanilla 6/6, environment 6/6 across tasks 1 and 2 | must not fall |
| benchmark token ratio (v2) | environment/vanilla 0.80 task 1, 0.65 task 2 | must not rise |
| first-pass verify rate | not measured separately | must not fall |

## Exceptions

| Rule | Path | Reason | Owner | Expires |
| --- | --- | --- | --- | --- |
