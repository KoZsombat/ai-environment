# retro enforce mode: a repeated mistake becomes a failing check

Status: ready
Tracker: issue #1, child TBD

## Change brief

`retro` grows an `enforce` mode. On the second occurrence of a mistake (or `retro --enforce`), it groups the class, picks the highest level that works, then authors the check: it detects the repo's linter, writes one rule whose error message names the replacement, and proves the rule by replaying the original bad diff. Existing violations get a committed ratchet baseline, so the rule fails only on new occurrences. Every attempt is recorded in `docs/mistakes.md` as `mistake | enforcer | level | replay proof | status`, and a row without replay proof is rejected. Detection covers JS/TS, Python, Go and Rust; other stacks are named, not configured. After each finished task a short reflect step proposes skill or rule edits and waits for approval. Ablation runs only on request.

What could break: a noisy rule blocks unrelated work, a regenerated baseline hides a new violation, or detection picks the wrong tool. Mitigations: zero false positives before a rule is recorded, baseline regeneration needs a stated reason, detection prints its evidence.

## Problem

`retro` says which level to use but not how to build the gate: nothing detects the repo's linter, authors a rule, proves it fires, or survives a repo that already violates it. T6 wants the learning loop and T11 wants lint authoring; they end in the same artifact, so they share one skill and one ticket.

## Outcome

- `retro --enforce` turns one mistake class into a committed rule that exits non-zero on the original bad diff and zero on the fixed tree.
- On a repo with existing violations the rule fails only on additions; the baseline can shrink, never grow silently.
- `docs/mistakes.md` holds one row per class with a runnable replay proof; the selftest exits 1 on a row missing it.
- After a finished task, retro proposes at most three skill or rule edits and waits for approval.
- No ablation runs without an explicit request.

## Decided

- One skill, one ticket for T6 and T11; extend `retro`, add no skill.
- Ladder: architecture > types > lint/test > docs/prose last, unchanged.
- Detection: JS/TS via eslint or biome config, Python via ruff or flake8, Go via `go vet` or staticcheck, Rust via clippy. Any other stack: name the tool and stop.
- No linter found: propose the cheapest minimal config for the detected stack; write it only after approval.
- Every rule message names the replacement: file, symbol, or command to use instead.
- Proof: `git apply -R` the original diff in a scratch checkout, run the check, require non-zero; then run it on the fixed tree and require zero.
- Ratchet baseline lives in the repo and is committed; the check fails only when the occurrence count exceeds the baseline.
- `docs/mistakes.md` columns are fixed: `mistake | enforcer | level | replay proof | status`.
- Reflect is advisory: proposals only, approval required; deleting a rule needs the same replay proof.
- Ablation only on request, matching the existing `no-prose` policy.
- Eval case written first in `eval/cases.jsonl`; one case with a linter and one in a repo without.

## Non-goals

- Installing a linter without approval, or auto-fixing existing violations.
- Rewriting CI or making the new check required in a pipeline.
- Model evals inside `verify.sh`.
- A syntax-aware code-rewriting engine.

## Constraints

- `skills/retro/SKILL.md` stays within 150 lines; the detection table and templates go to `skills/retro/references/enforce.md`.
- Skill count stays at the current cap; this extends `retro`, it does not add a skill.
- The rule template must be stack-neutral; tool names appear only in the detection table.
- Deterministic checks land in `verify.sh`; no network at install or test time.
- The original diff and baseline are fixtures, never a user's live tree.

## Tasks

- [ ] T6.1 Detection: add eval cases `t6-enforce`, `t6-no-linter` and `t6-reflect` to `eval/cases.jsonl` first; then `retro --enforce` names the detected linter with its config path on the fixture repo; an unknown stack prints the tool name and stops. Verify: `sh tests/retro-test.sh detect` exits 0 and its output names the config file.
- [ ] T6.2 Authoring and replay: on a fixture with one bad commit, the written rule names the replacement and exits non-zero under `git apply -R` replay, zero on HEAD. Verify: `sh tests/retro-test.sh replay`.
- [ ] T6.3 Ratchet: a fixture with two known violations passes, the same fixture plus one new violation fails, and the baseline never gains entries on a passing run. Verify: `sh tests/retro-test.sh ratchet`.
- [ ] T6.4 Record: a `docs/mistakes.md` row with all five columns validates; the selftest exits 1 when the replay proof cell is empty or the file is missing. Verify: `sh tests/retro-test.sh record`.
- [ ] T6.5 Reflect and ablation: after a finished task retro proposes edits and waits, and no ablation text appears without the flag. Verify: `sh tests/retro-test.sh reflect` plus the negative grep in `eval/cases.jsonl` case `t6-reflect`.

## Verify

ACCEPT: sh tests/retro-test.sh && sh tests/skills-test.sh

Also: `sh tests/skills-test.sh`, `sh verify.sh`, and the two eval cases once implemented.

## Open questions

- (none)
