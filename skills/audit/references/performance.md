# Performance audit checklist

Whole-repo performance audit. No runtime load test or paid tool; use the repo's own benchmark and profiler when present, otherwise trace statically. Each finding carries failure path, severity, `file:line` and proving check.

## Hot paths
- Identify entry points, request or event handlers, loops over real data and startup work.
- Flag work repeated per item that could run once (N+1 queries, repeated parsing, re-read files).
- Check algorithmic growth: nested scans over large collections, unbounded caches, quadratic joins.

## Memory and I/O
- Name allocations, copies and buffers on hot paths; stream large data instead of loading it whole.
- Flag synchronous blocking calls in async or request paths.
- Check timeouts, retries and connection pooling; count chatty round trips.

## Runtime shape
- Measure startup, build and test time against a baseline when the repo can measure it.
- Look for pagination, batching and incremental work where data can grow.
- Every changed hot path needs a before-and-after number, not a guess.

## Proving checks
- Run the repo's benchmark or profiler; record command, exit code and before/after number.
- A static finding names `file:line`, severity, the failing workload size and the cheapest benchmark or profile to confirm it.
- Anything unproven is listed with the workload and check that would prove it.
