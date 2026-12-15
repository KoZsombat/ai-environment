# Recorded benchmark runs

Every number quoted in the README comes from one of these records. A row without an
acceptance result is not a benchmark result.

| Date | Task | Model | Arms | n per arm | Source |
| --- | --- | --- | --- | --- | --- |
| 2026-12-13 | 1 | `deepseek/deepseek-v4.1-flash` | vanilla, environment | 1 | `vanilla/metrics.json`, `environment/metrics.json`, `vanilla/acceptance.json`, `environment/acceptance.json` |
| 2026-12-15 | 1 | `deepseek/deepseek-v4.1-flash` | vanilla, environment | 3 | `v2-task1-deepseek-both/` |
| 2026-12-15 | 2 | `deepseek/deepseek-v4.1-flash` | vanilla, environment | 3 | `v2-task2-deepseek-both/` |

The v2 runs above are the published matrix for one model. The second family is
unmeasured: free Reflection failed acceptance, Gemini Flash was stopped on cost. Do not
add a row here for a run that did not happen.
