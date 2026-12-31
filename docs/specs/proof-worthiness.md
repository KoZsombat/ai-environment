# Proof that the kit is worth adopting

Status: ready
Tracker: none

## Change brief
- Problem: current evidence covers one model and two web tasks, with no trust-control proof or matched external comparison, so a new user cannot see why the kit is worth adopting over plain agent use.
- Current behavior: benchmark compares vanilla vs environment with DeepSeek flash only; free Reflection failed acceptance; internal eval checks kit behavior but is not presented as adoption proof; no matched public runs for pstack, Matt Pocock, Google/Addy or ECC are confirmed.
- Proposed approach: write a plan for local plain-vs-environment runs only across the two existing web tasks plus one non-web CLI/library task, qualifying a free/near-free model pool (DeepSeek anchor + free candidates, at least two families, three replicates) under the shared cap of 200M paid tokens and 2h total wall across both plans, using up to 20 subagent/swarm workers; add deterministic trust controls for weakened tests, fake completion, secrets and routing claims; cite larger stacks only when a same-task, same-model, same-harness published run exists; disclose every failure and loss.
- What could break: free candidates may fail acceptance or time out; parallel runs may hit rate limits or machine contention; the non-web and trust fixtures may be unfair or flaky; external comparable runs may not exist, leaving competitor positioning qualitative.

## Problem
The repo can show internal checks pass and a two-task benchmark for one model, but not that adopting the kit beats a plain agent workflow across model families or that larger kits have a fair matched result. A user needs a predeclared, reproducible proof that includes trust controls and honestly records losses.

## Outcome
- The plan is executable without guessing: three tasks, two local arms, a qualified free/near-free model pool, deterministic trust controls, bounded parallel execution, cost/time caps and one claim audit.
- When the later tasks are authorized and complete, the proof package separates adoption over plain from competitor positioning:
  - plain vs environment results for every planned cell, with acceptance, tokens, cost, wall time, skill reads, overbuild and trust violations; failed cells stay visible;
  - deterministic trust controls prove the detectors reject bad artifacts and pass clean ones;
  - an external comparison section either cites a matched published run or states no matched run exists and limits itself to dated qualitative differences;
  - a predeclared verdict says `worth using over plain`, `partial` or `not proven`, with the exact failing criterion when it is not proven.
- Adoption claim rule: environment acceptance is at least plain acceptance in every completed task/model cell; environment median tokens and cost are lower on at least two of the three tasks with no task/model more than 30% above plain at equal acceptance; all deterministic trust controls pass and no published environment cell has an integrity or secret violation. Missing families or cells cannot satisfy the rule.
- No code, fixture change or model run happens until the user explicitly authorizes execution after reading this plan.

## Decided
- Plan only now: no code and no model/benchmark runs until explicit user approval after spec approval.
- Proof covers model-run benchmark plus deterministic trust controls; skip a separate portability/host-matrix proof.
- Task suite: keep existing tasks 1-2 unchanged and add one non-web CLI/library task using the Python standard library, offline, with acceptance and negative checks.
- Local arms only: plain/vanilla (`--no-skills --no-rules --no-context-files`) vs environment (only the installed kit skills); no competitor kits run locally.
- Qualified model policy: DeepSeek flash anchor (`commandcode/deepseek/deepseek-v4.1-flash`, DeepSeek) plus free candidates (`commandcode/recursive/flint-v1.0:free`, `commandcode/reflection/beam-contributor:free`, `commandcode/stealth/glyph-cluster:free`); probe candidates before the matrix; require two known families; 3 replicates per arm; this plan's allocation is <=50M paid tokens and <=45 minutes wall with a 12-minute cell timeout and up to 20 concurrent subagent/swarm workers; record every failure; do not silently add paid Claude/Gemini or rerun Gemini Flash.
- Models: implementer -> `commandcode/deepseek/deepseek-v4.1-flash` (DeepSeek); test-author -> `commandcode/recursive/flint-v1.0:free` (Reflection); reviewer-a -> `commandcode/deepseek/deepseek-v4.1-flash` (DeepSeek); reviewer-b -> `commandcode/reflection/beam-contributor:free` (Reflection). Probe before use and disclose any role that cannot run.
- Trust controls: deterministic detectors for false-done claims, weakened/deleted/skipped tests, scope or task-file edits, overbuild, secret-sentinel leakage and routing claims; every detector must fail on an injected bad fixture and pass a clean fixture. Process metrics are computed from both arms on the three tasks.
- External comparison: search only pstack, `mattpocock/skills`, `addyosmani/agent-skills` (the Google/Addy set) and ECC (plus any source already in the competitor research) and compare only with a matched published run: same task text and fixture hash, model/effort/settings, host and harness, arm definition, acceptance version, at least 3 replicates and raw data; otherwise record the absence with date and commit/URL and stay qualitative.
- Parallel execution: independent cells, fixture work and trust checks run as swarm/subagent workers with isolated temp directories, ports and output paths; fan out up to 20 concurrent cells (provider/machine limited and recorded per run), never hide a worker failure, and stop launching cells when the 45-minute/50M-paid-token allocation is next; unfinished cells are recorded as blocked, not passed. Wall time is contention-included and secondary to acceptance/tokens/cost.
- Shared budget: proof-worthiness + skill-coverage share a hard run-phase cap of 200M paid model tokens and 2h wall; proof-worthiness owns <=50M paid tokens and <=45 minutes, skill-coverage owns <=150M paid tokens and <=75 minutes; free-model tokens do not count toward 200M paid tokens but their wall time does.
- Release gates: existing `benchmark/CHECKLIST.md` rules still apply; a provider that reports no cost is written as unavailable, never `$0`; every published number names task, model, run count and "directional".
- Claim audit: one offline `scripts/proof-check.sh` validates stored artifacts, planned-vs-completed cells, claim thresholds, external-comparison citations and links, and then runs `sh verify.sh`; it never calls a model.
- Cleanup: preauthorized (worktrees/branches, spec/log, evidence, scratch)
- Exemplar: benchmark task/harness -> `benchmark/run.py`; black-box acceptance -> `benchmark/acceptance2.mjs`; guard checks -> `skills/verify/references/guardrails.py` and `tests/guardrails-test.sh`; eval harness -> `eval/run.py`

## Non-goals
- No implementation, fixture edits, harness edits, model calls, benchmark runs, installs or pushes in this plan-only turn.
- No local install or run of pstack, mattpocock/skills, Addy/Google, ECC, Superpowers or any other competitor kit.
- No separate portability, host-matrix or paid-model proof; existing host/install evidence stays as-is.
- No new skills, no new runtime or package dependency, and no weakening of `verify.sh` or `benchmark/CHECKLIST.md`.
- No prompts or fixtures changed for tasks 1-2; changing them would invalidate the existing comparison record.
- No cherry-picked wins, hidden failed cells or numeric competitor claims without matched published data.
- No changes to local-only workflow docs, release state or repository memory beyond what this plan records.

## Constraints
- Existing `verify.sh` stays offline, deterministic and model-free; benchmark and proof runs stay manual.
- Every benchmark cell writes its own raw trace, metrics and acceptance result; no model result is inferred from a final message.
- The three tasks are greenfield web (task 1), brownfield web change/migration (task 2) and a non-web Python stdlib CLI/library task with unit tests plus black-box CLI acceptance (task 3). Task 3 acceptance must fail on the untouched fixture and pass on a reference solution.
- The model pool is qualified on task 3 first; a candidate counts as qualified only after a completed run with a known family and no timeout. If fewer than two families qualify, publish the single-family result and mark multi-family evidence unmeasured.
- Each task/model/replicate cell runs both arms with the same prompt, fixture, harness and model; environment loads only installed kit skills and the prompt names no skill.
- Workers own separate directories, ports and output paths; the orchestrator records concurrency and does not retry a failed cell into a silent pass.
- Trust controls use only synthetic sentinel values in temp fixtures; no real secret, `.env` content or credential is read or committed.
- External comparison never treats README claims, star counts or unmatched tasks as benchmark evidence; commit-pin every source and date every comparison.
- The proof report must include the claimed threshold check, all recorded failures and losses, and the limits of one machine and the measured model snapshot.
- Per-skill coverage is a separate plan at [skill-coverage.md](skill-coverage.md); this spec covers kit-level adoption and trust controls and does not claim every skill is individually proven.

## Vocabulary
- `plain arm` - the vanilla run with no skills, rules or context files; the adoption baseline.
- `environment arm` - the run loading only the installed kit skills; no competitor overlay or extra context.
- `qualified model` - a free/near-free candidate that completes the task-3 qualification run within the 12-minute cell cap with a known family; failing candidates remain recorded.
- `matched external run` - a published run on the same task/fixture, model/effort, harness, arm definition and acceptance version with at least 3 replicates and raw data; otherwise not comparable.
- `trust control` - a deterministic fixture or trace check that must reject an injected failure and accept a clean artifact.

## Tasks
- [ ] **Add non-web task 3 and harness support.** Create the offline Python stdlib CLI/library fixture, prompt, acceptance script and negative control; extend `benchmark/run.py` task registry, `--plan`, hashing and report paths without changing tasks 1-2 or weakening existing guards.
- [ ] **Build trust controls and detector mutation checks.** Add deterministic checks for false-done claims, weakened/deleted/skipped tests, task/scope edits, overbuild, synthetic secret-sentinel leakage and routing claims; add mutation tests proving each bad fixture fails and each good fixture passes; no model calls in this task.
- [ ] **Add the isolated parallel proof runner and aggregation.** Extend the benchmark runner/orchestrator to dispatch independent cells and trust work to up to 20 concurrent subagent/swarm workers with unique temp dirs, ports, labels, paid-token accounting, wall-clock accounting and isolated output; aggregate per-cell raw metrics, acceptance, violations, failures and planned-vs-completed coverage into one report input; keep the offline selftest deterministic.
- [ ] **Qualify the free/near-free pool and run the matrix.** Probe candidates on task 3 first, then run the qualified models across tasks 1-3 with 3 replicates and both arms under the 50M paid-token, 45-minute wall, 12-minute per-cell and 20-worker allocation; stop before exceeding a cap and record every completed, failed, blocked and timed-out cell with task/fixture hashes, model report and cost source.
- [ ] **Write the proof report, fair-comparison record and claim gate.** Produce the evidence report with adoption verdict, trust controls, all losses and limitations; check named larger stacks only for matched published runs; implement offline `scripts/proof-check.sh` to validate evidence/citations/README claims and run `sh verify.sh`.

## Verify
ACCEPT: sh scripts/proof-check.sh
Also: `sh verify.sh`; the proof report lists every raw run directory, acceptance JSON, trust-control output, external-comparison source and the declared verdict.

## Open questions

- (none)