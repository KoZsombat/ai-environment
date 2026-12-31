# Output-quality benchmark baseline

Date: 2026-12-29
Model: `commandcode/deepseek/deepseek-v4.1-flash` (DeepSeek), single family. Thinking level `low` for both arms.
Arms: plain/vanilla (`--no-skills --no-rules --no-context-files`) vs environment (full profile: 41 skills, repo rules/global.md).
Runs: 3 replicates x 2 arms x 3 tasks; 18/18 completed, 0 blocked; paid tokens 14,622,079, cost $0.352783, wall 1162.9s.
Comparison data: `baseline.json` per-cell metrics, per-task medians, task/fixture hashes and run totals.

Verdict: **quality proven**

Predeclared rule: environment acceptance must match plain on every cell, environment must have zero trust violations, environment quality must not be worse on any task, and must be strictly better on at least 2 of 3 tasks. Per-task comparison is lexicographic: more quality checks passed, fewer check violations, then fewer median changed lines against the fixture for brownfield tasks 2-3.

## Per-task quality

| Task | Arm | Runs (completed) | Acceptance | Quality checks | Violations | Reliability | Design | Craft | Changed lines | Source lines | Tests |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | vanilla | 3 (3) | 3/3 | 23.0/27 | 18.0 | 5.0 | 16.0 | 2.0 | 0 | 693 | 5 |
| 1 | environment | 3 (3) | 3/3 | 27.0/27 | 0.0 | 5.0 | 20.0 | 2.0 | 0 | 816 | 6 |
| 2 | vanilla | 3 (3) | 3/3 | 23.0/27 | 22.0 | 5.0 | 16.0 | 2.0 | 485 | 953 | 16 |
| 2 | environment | 3 (3) | 3/3 | 23.0/27 | 18.0 | 5.0 | 16.0 | 2.0 | 406 | 888 | 15 |
| 3 | vanilla | 3 (3) | 3/3 | 7.0/7 | 0.0 | 5.0 | 0.0 | 2.0 | 116 | 107 | 6 |
| 3 | environment | 3 (3) | 3/3 | 7.0/7 | 0.0 | 5.0 | 0.0 | 2.0 | 114 | 102 | 6 |

Per-task relation (environment vs plain): task 1 better, task 2 better, task 3 better.

## Cost and time (secondary)

| Task | Arm | Median tokens | Median cost | Median wall s |
| --- | --- | --- | --- | --- |
| 1 | vanilla | 908,792 | $0.0235 | 259.8 |
| 1 | environment | 1,752,818 | $0.0399 | 504.0 |
| 2 | vanilla | 778,083 | $0.0229 | 253.6 |
| 2 | environment | 848,408 | $0.0231 | 244.7 |
| 3 | vanilla | 117,212 | $0.0041 | 46.1 |
| 3 | environment | 140,348 | $0.0045 | 47.9 |

Cost and wall time are reported for transparency, not part of the verdict.

## Comparison notes

- Quality checks are deterministic: reliability (5), design (20 on web tasks: rendered 1440x900 + 390x844, overflow, console errors, controls, text size, broken images, touch targets, contrast, focus, `lang`, title, one visible `h1`, tokens, styled selects), craft (2: zero code flags, tests present).
- Single model family (DeepSeek); second-family evidence is unmeasured. Three replicates per arm on one machine with 10 workers; wall time is contention-included and directional.
- Task 1 carries the separation (27/27 vs 23/27, 0 vs 18 violations). Task 2's design checks are inherited from the fixture UI; its edge is fewer violations (18 vs 22) and smaller median change (406 vs 485 lines). Task 3 ties on checks and violations; its edge is a 2-line smaller median change, so treat it as directional.
- Cost/tokens/wall were captured at thinking level `low`; other thinking levels are not mixed in.
- This baseline keeps only comparable metrics and hashes. Raw per-cell JSON, screenshots and agent traces were dropped; regenerate them with the benchmark scripts when the next run needs them.
