# Model routing

Policy, not a shopping list. Names and prices rotate. Measure on your own workload.

| Job | Tier | What to measure |
| --- | --- | --- |
| classify, route, tag, reformat | smallest/fastest available | accuracy on 50 labelled items |
| extract to JSON | mid + strict schema + repair loop | schema-valid rate, field accuracy |
| rewrite, summarise, short copy | mid | blind pairwise preference, 20 pairs |
| code edit in a repo | strongest coder, big context | first-pass verify rate, diff size |
| long-document analysis | long-context + caching | cost/request, needle recall |
| hard reasoning, planning, ambiguous specs | reasoning model, capped budget | accuracy vs tokens spent |
| vision/OCR | multimodal mid | field accuracy on 20 real images |
| embeddings | cheapest adequate model | Recall@5 on your corpus |
| rerank | cross-encoder, top-50 to top-5 | MRR delta vs latency added |
| sensitive data | self-hosted or contractually bound | same bar, plus a DPA |

## Arithmetic

```text
cost  ~= in_tok/1e6 * P_in + cached_in/1e6 * P_in * cache_mult + out_tok/1e6 * P_out
time  ~= TTFT + out_tokens / tokens_per_second
```

`cache_mult` is provider-specific. Verify it, then measure it on your own prefix. Never quote a multiplier you did not observe.

## Measurement card

Fill one card per model you can actually call. Date every row.

| field | how to get it |
| --- | --- |
| context window; $in / $out / $cached per 1M | provider pricing page, dated |
| p50 TTFT, tokens/sec | 5 runs of a 2k-token prompt, timed |
| structured-output reliability | 20 forced-JSON calls, count schema failures |
| tool-calling reliability | 10 two-step tool tasks, count wrong-arg calls |
| verbosity/refusal habits | 5 tasks, note where it pads or hedges |

## Knobs that beat model choice

Output length cap, context size, cacheable prefix, retrieval quality, and whether the task needed a reasoning model at all.

For a 300-token answer at 40 tok/s, output is 7.5 s and TTFT is noise: shorten the output before tuning anything else.

## Measured card: `commandcode/deepseek/deepseek-v4.1-flash`

Measured 2026-12-13 on this machine, from the banking benchmark traces.

| field | measured |
| --- | --- |
| p50 TTFT | 1.16-1.17 s |
| p50 decode | 80-87 tok/s |
| p50 output | 162-171 tokens per assistant message |
| banking run | 2.04-2.83M total tokens; $0.033-0.037; 320-335 s wall |
| banking v2 (2026-12-15) | 1.11-1.92M tokens; $0.030-0.046; 285-367 s wall; both arms 3/3 |
| structured-output reliability | not measured |
| tool-call argument reliability | not audited |
| verbosity/refusal habits | not measured |

## Configured roles on this machine

From `~/.omp/agent/config.yml`; the runtime routes by role, not by a single model.

| Role | Model |
| --- | --- |
| default | `commandcode/deepseek/deepseek-v4.1-flash` |
| code | `commandcode/deepseek/deepseek-v4.1-flash` |
| smol | `commandcode/recursive/flint-v1.0:free` |
| slow | `commandcode/claude-sonnet-5-5:high` |
| plan | `commandcode/google/gemini-4-carbon:high` |
| review | `commandcode/claude-sonnet-5-5:high` |
| vision | `commandcode/google/gemini-3.8-flash` |
| commit | `commandcode/deepseek/deepseek-v4.1-flash-fast` |
| learn | `commandcode/claude-sonnet-5-5:high` |

Host aliases in the same `modelRoles` keep the union: `cheap` and `tiny` -> `commandcode/recursive/flint-v1.0:free`, `judge` -> `commandcode/stealth/glyph-cluster:free`, and `smol` -> `@cheap`. These are configured, not probed: model ids are perishable and callability needs the opt-in probe. The routing policy above is the durable part.

## Review panel

`code-review` and `interrogate` size their panel from this table: one reviewer per family.

| Role | Model | Family | Effort | Slots |
| --- | --- | --- | --- | --- |
| reviewer-a | `review/claude` | Anthropic | high | 1 |
| reviewer-b | `plan/gemini` | Google | high | 1 |

Default panel size: 2 reviewers, one per family.

### Budget

`loop` picks one budget per task from this table: default `low` for a single-file/typo task, `standard` for multi-file, `high` for one-way. Panel size is the reviewer count for a review, and reviewers per axis is how many reviewers take the Standards and Spec briefs.

| Budget | Panel size | Effort | Reviewers per axis |
| --- | --- | --- | --- |
| low | 1 | low | 1 |
| standard | 2 | high | 1 |
| high | 4 | high | 2 |

Family is read from the Family column, never guessed from a model id. A runtime that hides its model or family prints `unknown`; `unknown` is not a family and never counts as a second one. Model ids age: the Family column and the fallback are the durable parts.

## Build panel

`split-build` puts its two roles on different model families. Family is read from this table, never guessed.

| Role | Model | Family | Effort |
| --- | --- | --- | --- |
| test-author | `review/claude` | Anthropic | high |
| implementer | `code/deepseek` | DeepSeek | high |

The orchestrator may be either family. If only one family is available, do not run `split-build`: use `tdd` and disclose that the cross-family split was not met.

### Benchmark pair

The benchmark uses two low-cost models, one family each. They are for benchmark and eval
runs, not the default review or build panel. On 2026-12-15 the free candidate answered in
3 s and failed acceptance; the published matrix is DeepSeek-only until a free model builds
the app.

| Role | Model | Family | Effort |
| --- | --- | --- | --- |
| benchmark-a | `commandcode/deepseek/deepseek-v4.1-flash` | DeepSeek | standard |
| benchmark-b | `commandcode/reflection/beam-contributor:free` | Reflection | low |

## Machine-readable roles

`scripts/models-check.sh` reads this block. It is the dispatch contract: a skill names a role from here, never a model id. The human panels above are the same facts for people. Fallbacks are ordered left to right; resolution only follows the declared chain. See `docs/dispatch.md`.

```models
 role | family | model | effort | fallbacks | diversity_required
 default | DeepSeek | commandcode/deepseek/deepseek-v4.1-flash | standard | code | false
 code | DeepSeek | commandcode/deepseek/deepseek-v4.1-flash | standard | smol | false
 smol | Reflection | commandcode/recursive/flint-v1.0:free | low | - | false
 slow | Anthropic | commandcode/claude-sonnet-5-5:high | high | review | false
 review | Anthropic | commandcode/claude-sonnet-5-5:high | high | learn | false
 learn | Anthropic | commandcode/claude-sonnet-5-5:high | high | - | false
 plan | Google | commandcode/google/gemini-4-carbon:high | high | vision | false
 vision | Google | commandcode/google/gemini-3.8-flash | low | - | false
 commit | DeepSeek | commandcode/deepseek/deepseek-v4.1-flash-fast | low | smol | false
 reviewer-a | Anthropic | commandcode/claude-sonnet-5-5:high | high | review | false
 reviewer-b | Google | commandcode/google/gemini-4-carbon:high | high | plan | false
 test-author | Anthropic | commandcode/claude-sonnet-5-5:high | high | reviewer-a | true
 implementer | DeepSeek | commandcode/deepseek/deepseek-v4.1-flash | high | code | true
 benchmark-a | DeepSeek | commandcode/deepseek/deepseek-v4.1-flash | standard | code | false
 benchmark-b | Reflection | commandcode/reflection/beam-contributor:free | low | - | false
```
