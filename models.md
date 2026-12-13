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
