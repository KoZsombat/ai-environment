# usage --json log

Status: done
Spec: docs/specs/usage-json.md
Families: Recursive (test author) + DeepSeek (implementer)

## Frozen check

d27f3377f63c55d270e24f4752951ef901c728f8  tests/usage-test.sh

The hash was recorded before the implementer started and re-hashed unchanged after it finished.

## Red

Test author: `commandcode/recursive/flint-v1.1:free`
`sh tests/usage-test.sh` -> 8 passed, 4 failed. The failures are the absent `--json` surface:
fixture, stdin, malformed-log stderr and missing-file stderr.

## Green

Implementer: `commandcode/deepseek/deepseek-v4.1-flash`
`sh tests/usage-test.sh` -> 12 passed, 0 failed.
Diff: `scripts/usage.sh` +15/-3, `tests/usage-test.sh` +48/-0.

## Cost

| role | model | tokens | cost | wall |
| --- | --- | --- | --- | --- |
| test-author | `commandcode/recursive/flint-v1.1:free` | 206401 | 0.000000 | 212.159 s |
| implementer | `commandcode/deepseek/deepseek-v4.1-flash` | 83548 | 0.002442 | 20.198 s |

## Resume

Branch: detached worktree at `1b56f72`, result copied to the main tree.
Last green check: `sh tests/usage-test.sh` -> 12 passed, 0 failed.
Next: none; the change is in the working tree.
