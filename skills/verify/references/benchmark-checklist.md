# Benchmark checklist

> Adapted from [pstack](https://github.com/cursor/plugins/blob/67f6abcbeaa4b549c30f7fd7074424b3f747dcab/pstack/skills/benchmark-checklist/SKILL.md), MIT, (c) Lauren Tan.

Use this when you produce a performance number: a before/after, a regression claim, or a library choice. Answer with evidence from a run, not a guess about the code.

For a quick ballpark the user asked for, one run is enough. Still check questions 4 and 7, and say it was one run. Skip the rest unless that run looks wrong. A choice between options is never a ballpark.

## Before you run

- Write the claim in the words you would ship: "export is 30% faster at p50 on the 60k-row dataset".
- Read the measurement script. Note what it times, counts and ignores.
- Check the load and core count. If the machine is busy, interleave the sides so both see the same noise and say so.

## The questions

1. **Why not double?** Name the limiter. Profile in a run you do not report, because profilers slow the work. Check CPU, I/O wait and syscalls, then map the hot spot to source. Watch the load generator: if it saturates first, you measured the generator.
2. **Was it tuned?** Run each side the way production runs it: release build, production flags, batching, pools, caches, same versions and data. If one side runs on defaults, you compared configurations, not implementations.
3. **Did it break limits?** Do the arithmetic. Removing a piece that takes 10% of the run can make the run at most about 11% faster. A result past a bandwidth or CPU limit measured something else.
4. **Did it error?** Count failures and non-success responses, and check outputs are correct, not just present. Rejections are fast; retries are slow.
5. **Does it reproduce?** Run each side at least 5 times, alternating. Report median and range. A gap smaller than run-to-run variation is no measurable difference.
6. **Does it matter?** Measure the end-to-end path a user waits on. A helper that is 1% of a request can make the request at most 1% faster.
7. **Did it even happen?** Confirm the work ran inside the timed region: the request reached the server, the rows were written, the code used the result. Lazy code and timeouts produce numbers for work that never happened.

## Report

- Lead with the verdict: faster, slower, no measurable difference, or inconclusive.
- Give the number with its unit, run count, range and limiter: "p50 41 -> 33 ms, median of 7 runs per side, range 32-35 ms after, bound by JSON parsing on one core."
- Call it inconclusive when you claim a difference but cannot name the limiter, when a side was untuned, or when you could not check questions 4 and 7.
- Keep a PR body to one primary number. Put runs, range and limiter evidence in a linked artifact.
