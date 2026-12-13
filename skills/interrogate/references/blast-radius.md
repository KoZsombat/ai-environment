# Blast radius

> Adapted from [pstack](https://github.com/cursor/plugins/blob/67f6abcbeaa4b549c30f7fd7074424b3f747dcab/pstack/skills/blast-radius/SKILL.md), MIT, (c) Lauren Tan. Changes: standalone reference, no companion-skill cross-references.

Find what a change breaks somewhere else, before it ships. Use it for a small diff you do not trust yet.

Listing the callers is not the job; a search does that in a second. The job is the breakage a search does not show.

## Do not trust your own writeup

A blast-radius writeup reads as convincing whether or not it is true. Find the one or two facts the safety depends on and prove them by running code.

### How sure are you

For each fact the safety depends on, get it as far down this list as is cheap, and say where it stopped.

1. You said so. Worthless on its own.
2. You pointed at the line: a real `file:line`, or the library's own source.
3. You walked the failure step by step and it does not reach.
4. You ran it: a script or test that calls the real code and fails loud if you are wrong.
5. You reproduced it in the running app.

Step 4 is usually one small script that imports the same library the app ships and calls the exact function you are worried about.

## Steps

1. **Read the change.** The diff, the symbols added, changed and deleted, and what now behaves differently, including the part the diff does not spell out.
2. **Find the one fact.** Most risky-looking changes are safe because of a single fact, such as "this call only drops already-dead cache entries". Spend your time there, not on a list of maybes.
3. **Look where search stops.** Read the library source and its pinned version. Work out when things run: microtasks, teardown, unmount. Follow what a symbol search misses: a wire format, a database column, a config flag, another process reading the same bytes, code three hops downstream.
4. **Be honest per risk.** Name how it breaks, the `file:line`, how likely and how bad. A search that finds nothing is still an answer. Never invent a caller or an API.
5. **Prove the one fact.** Write the script or test, run it, paste what happened.
6. **For a wide change**, run it through several adversaries so different blind spots surface.

## Hand back

```text
## What changed   including the non-obvious part
## Safety fact    stated, with the step it reached and the proof
## Risks          how it breaks, file:line, likelihood, cost, how to check
## Cleared        what you checked and why it is fine
## Before merge   the cheapest test or repro that catches the real bug
```

If you could not prove the safety fact, write `unproven`. That is a valid answer and a better one than a confident paragraph.
