# Skill-by-skill coverage proof for our 41 skills

Status: ready
Tracker: none

## Change brief
- Problem: only 9 of 41 skills appear in existing eval or benchmark runs, and 21 have no test file named for them, so the kit cannot yet claim that every skill works or earns its place over a plain workflow.
- Current behavior: 51 test scripts cover skill contracts and gates, while `eval/` names 8 skills and the v2 benchmark read only 3; the approved proof plan tests the kit as a whole but not each skill individually.
- Proposed approach: create a separate `docs/specs/skill-coverage.md`, linked from the proof plan; give every skill a deterministic contract/fixture check plus a real-model behavior run with a machine-checkable pass condition; run with-skill and plain arms on every fixture; extend `eval/run.py`; run all 41 on the cheapest qualified model x1 replicate xboth arms, then completing fixtures on the second family x1 replicate xboth arms, then two extra replicates on 12 core skills; shared cap 200M paid tokens/2h total wall with this plan <=150M/75min and up to 20 subagent/swarm workers, 5 min/cell; use offline stubs and record missing prerequisites or failures as blocked, never as passes; add a coverage matrix/check that future skills cannot skip.
- What could break: subjective or interactive skills may not admit clean deterministic pass checks; external-action skills may lack real prerequisites and need stubs; 41 paired fixtures may hit the budget or model limits; a mandatory coverage gate could slow future skill additions.

## Problem
The repo ships 41 skills but has no per-skill evidence that each skill loads, triggers and produces its promised artifact with a verifiable result against a plain run. Existing tests cover contracts and gates, while eval references 8 skills and benchmark runs read 3, leaving 32 with no behavior reference in existing records.

## Outcome
- Every current skill (`skills/*/SKILL.md`, 41 folders) has a row in one coverage matrix with its deterministic check, behavior fixture/prompt, machine-checkable pass condition, plain arm result, skill arm result and final status.
- Every skill has at least one deterministic contract/fixture check and at least one real-model behavior case using the same fixture and prompt for both arms:
  - with-skill arm loads only the target skill (its referenced files allowed);
  - plain arm loads no skills, rules or context files;
  - both arms use the same model, fixture and prompt;
  - a skill-arm run counts only when the trace shows the target skill was applied; an artifact match without skill use is a fail.
- Status per skill is `pass`, `fail` or `blocked` with a concrete reason; failures, timeouts and missing prerequisites never become passes.
- Tiered execution: stage 1 runs all 41 on the cheapest qualified model x1 replicate xboth arms; stage 2 runs every fixture that completed stage 1 on the second qualified family x1 replicate xboth arms; stage 3 adds two more replicates xboth arms xboth families on the 12 predeclared core skills only if projected to fit <=75 minutes and <=150M paid tokens. If only one family qualifies, run that family x3 replicates xboth arms on completing fixtures and mark multi-family unmeasured. Caps are hard stops; any cell stopped by time or paid-token share is recorded as blocked.
- A machine-readable result set and human report exist under `docs/evidence/skill-coverage/`, and an offline coverage gate fails if a skill or required evidence row is missing.
- This plan benchmarks only our own skills; it makes no competitor-skill comparison or competitor benchmark claim.

## Decided
- Separate spec from `proof-worthiness.md`; link the two plans and keep their evidence reports separate.
- Scope: all 41 current skill folders; only our own skills; no competitor kits, skills or comparisons in this benchmark.
- Evidence depth: deterministic contract/fixture check plus at least one real-model behavior run per skill, with a machine-checkable pass condition; no rubric judge.
- Baseline: every skill runs with-skill and plain/no-skill arms on the same fixture and prompt; report both and the delta.
- Harness seam: extend `eval/run.py`, existing JSONL/fixture/test conventions and `tests/skills-test.sh`; no second runner convention.
- Models: implementer -> `commandcode/deepseek/deepseek-v4.1-flash` (DeepSeek); test-author -> `commandcode/recursive/flint-v1.0:free` (Reflection); reviewer-a -> `commandcode/deepseek/deepseek-v4.1-flash` (DeepSeek); reviewer-b -> `commandcode/reflection/beam-contributor:free` (Reflection). Probe before use and disclose any role that cannot run.
- Model policy: reuse the proof-plan qualified free/near-cheap pool (DeepSeek flash anchor plus free candidates; at least two known families; no paid Claude/Gemini fallback). The cheapest qualified model runs stage 1; the second qualified family runs stage 2; both run stage 3 on the core subset.
- Tiered matrix: stage 1 cheapest qualified model x1 replicate xboth arms on all 41; stage 2 second family x1 replicate xboth arms on completing fixtures; stage 3 two extra replicates xboth arms xboth families on the 12 predeclared core skills (`auto-route`, `grill-me`, `in-your-own-words`, `planning-and-task-breakdown`, `tdd`, `split-build`, `verify`, `code-review`, `browser-verify`, `product-ui`, `loop`, `ship`) only while `<=150M` paid tokens and `<=75 minutes` wall remain; keep every failure.
- Shared budget: proof-worthiness + skill-coverage share a hard run-phase cap of 200M paid model tokens and 2h wall; proof-worthiness owns <=50M paid tokens and <=45 minutes, skill-coverage owns <=150M paid tokens and <=75 minutes; free-model tokens do not count toward 200M paid tokens but their wall time does.
- Parallel execution: use up to 20 concurrent subagent/swarm workers with isolated temp dirs and outputs, bounded by provider/machine limits and recorded; if cap pressure threatens completion, drop stage 3 first, then record missing cells as blocked; never skip stage 1 all-41 coverage while within cap.
- Side effects and prerequisites: offline stubs for `gh`/PR/video and other external actions; missing real prerequisites are recorded `blocked` with reason, never faked.
- Coverage gate: every skill folder must map to a deterministic check and a behavior case; a new skill without both fails the offline gate.
- Cleanup: preauthorized (worktrees/branches, spec/log, evidence, scratch)
- Exemplar: per-skill eval cases -> `eval/run.py` and `eval/cases.jsonl`; skill contract gate -> `tests/skills-test.sh`

## Non-goals
- No competitor skill benchmarking, no install or run of pstack, Matt Pocock, Addy/Google, ECC or other kits, and no external comparison claims.
- No replacement or rerun of the main kit-level benchmark and trust controls; `proof-worthiness.md` stays separate.
- No rubric-judge grading, no paid Claude/Gemini runs and no paid model fallback.
- No new runtime, package dependency, skill, or network action; model runs stay manual, `verify.sh` stays offline and deterministic.
- No skill body rewrites to hide a failing test; failures are reported with evidence and become follow-up changes if approved.
- No code, fixture edits or model runs during this plan-only turn.
- No cherry-picked results or omitted skills; `blocked` is not a pass.

## Constraints
- Companion plan: [proof-worthiness.md](proof-worthiness.md); this spec covers only per-skill coverage of our own skills.
- The matrix coverage gate lists all current `skills/*/SKILL.md` folders; adding a skill requires a deterministic check and a behavior case before the gate passes.
- Each behavior case has a prompt (or scripted turns) plus a machine-checkable check or forbid command; interactive skills use scripted user turns, not hidden chat state.
- With-skill runs load only the target skill; plain runs pass `--no-skills --no-rules --no-context-files`; existing eval cases keep their behavior.
- All model runs use the qualified free/near-cheap pool; probe candidates first; if fewer than two families qualify, record the single-family limit and do not claim multi-family coverage.
- Every cell records model id, reported model, family, tokens, cost source, wall time, target-skill use, acceptance/result and status; provider cost unavailable is written unavailable, never `$0`.
- Stage 1 and stage 2 run one replicate per arm per family; stage 3 adds two more replicates per arm per qualified family on the 12 core skills. The 5-minute per-cell timeout, <=150M paid-token share and <=75-minute wall share are hard stops, not targets to average; unfinished cells are blocked, never passed.
- Parallel workers own separate temp dirs and output paths; fan out up to 20 concurrent subagent/swarm workers (provider/machine limited and recorded); if limits threaten completion, drop stage 3 first and record the gap; no worker retries a failed cell into a silent pass.
- External-action fixtures use offline stubs and synthetic test data only; no real PR, push, network request or secret is used.
- `sh verify.sh` and `benchmark/CHECKLIST.md` must not be weakened; the existing skill budgets, source lines and attribution rules stay intact.

## Vocabulary
- `skill arm` - a run loading only the single target skill (`--skill` target path) with the fixture and prompt; its trace must show the target skill was applied.
- `plain arm` - the same fixture, prompt and model with `--no-skills --no-rules --no-context-files`.
- `behavior case` - one skill-specific fixture, prompt or scripted turns, and machine-checkable pass/forbid condition.
- `smoke stage` - the cheapest qualified model, 1 replicate per arm, across all 41 skills to qualify fixtures and surface blockers.
- `two-family stage` - the second qualified family, 1 replicate per arm, across every fixture that completed the smoke stage.
- `replication stage` - two extra replicates per arm per qualified family on the 12 predeclared core skills, launched only while the time/token allocation remains.
- `coverage gate` - the offline check that every current skill has a deterministic check, behavior case and evidence row.

## Tasks
- [ ] **Define the 41-skill coverage registry, deterministic checks and behavior fixtures.** Map each skill to a contract/fixture check and a behavior case (prompt or scripted turns, fixture, machine-checkable pass/forbid condition) using existing `tests/` and `eval/` conventions; add only missing checks/fixtures and the offline coverage gate test; no model calls.
- [ ] **Extend `eval/run.py` for paired arms, stages, caps and parallel isolation.** Add target-skill vs plain arm execution with the same model/fixture/prompt, skill-use trace check, model/family/cost/token fields, smoke/two-family/replication stage labels, <=150M paid-token and <=75-minute wall accounting, 5-minute per-cell timeout, up to 20 concurrent subagent/swarm workers with isolated temp dirs, and dry-run fake-agent tests; keep existing eval cases and offline `verify.sh`.
- [ ] **Run the smoke stage across all 41 skills.** Run each behavior case on the cheapest qualified model x1 replicate xboth arms under offline stubs, 5-minute cell timeout and up to 20 swarm workers; record pass/fail/blocked with raw artifact, metrics and skill-use evidence; every skill is attempted or blocked with a reason; stop before exceeding the cap.
- [ ] **Run the two-family and replication stages across completing fixtures.** Run the second family x1 replicate xboth arms on every fixture that completed smoke, then two extra replicates xboth arms xboth families on the 12 core skills only while <=75 minutes and <=150M paid tokens remain; if only one family qualifies, run that family x3 replicates xboth arms on completers and mark multi-family unmeasured; record all cells including failures, timeouts and budget stops; summarize pass rates, deltas, tokens, cost and wall time per skill.
- [ ] **Publish the coverage report and hard coverage gate.** Write the 41-row matrix and report under `docs/evidence/skill-coverage/`, link it from the proof-plan evidence, add `scripts/skill-coverage-check.sh` (offline check that every skill/evidence row exists and claims match raw results, then runs `sh verify.sh`), and wire the skill coverage test into the gate without weakening existing checks.

## Verify
ACCEPT: sh scripts/skill-coverage-check.sh
Also: `sh verify.sh`; `docs/evidence/skill-coverage/report.md` shows all 41 skill rows, deterministic checks, behavior case commands, plain/skill arm results per qualified family and replicate stage, tokens/cost/wall, target-skill use, status and blocked reasons.

## Open questions

- (none)