---
name: interrogate
description: Attack a change with fresh-context adversaries and keep only findings a run proves. Use for adversarial review, stress-testing a diff, or finding blind spots.
---

# interrogate

Adversaries try to break a change or a design. A finding survives only when a run proves it. Report the findings; do not apply fixes.

Review checks that the change follows the standards and the spec. This skill assumes both hold and attacks the result. If review or verification has not run, do that first or say what is missing.

> Adapted from [pstack](https://github.com/cursor/plugins/blob/67f6abcbeaa4b549c30f7fd7074424b3f747dcab/pstack/skills/interrogate/SKILL.md), MIT, (c) Lauren Tan. Changes: no arena or model-routing dependency, serial fallback, local state.

Related: `code-review` (fallback: check the standards and the spec yourself), `verify` (fallback: run the project's checks and the artifact yourself)

## Frame

The scope is what the user names. Otherwise it is the diff from its merge base plus the working tree. State the intent in one paragraph, from the user's message, the commits, the diff and the spec. With no spec (`no spec available`), the request and the commits are the intent; never stop for a spec. If the intent is still unclear, ask; an adversary pointed at the wrong intent proves the wrong thing.

## Panel

Roles: `reviewer-a`, `reviewer-b`.

Read the reviewer roles from `models.md`'s Review panel table: `reviewer-a` and `reviewer-b`, one per family, default panel size 2. Family comes from the Family column, never from a model id. The budget row sets the panel size: low 1, standard 2, high 4; standard is the default. Resolution, fallback and disclosure follow `docs/dispatch.md` (beside the installed loop skill in a target repo; at the root here). Print one line per reviewer: `reviewer -> model (family)`.

A hidden model or family prints `unknown` and says so; `unknown` is not a family and never counts as a second one. At the default size each adversary gets a different family; with one family both still run and the output says `panel 2 reviewers, 1 family`. A missing role shrinks the panel; print the final size. A failed reviewer is reported, never replaced by a same-family one.

Each adversary reports input tokens, output tokens and wall time; print them per reviewer and a `panel total`. No tokens exposed: `tokens: unavailable`; never estimate tokens or wall time.

## Fan out

Spawn 2 to 4 adversaries, each with a fresh context window, all in one message when the runtime supports subagents. With no subagents, run the same brief serially and say it was serial.

Each brief stands alone:

> Break this change. Prove each finding with a run against the real code: a failing test, a repro script, or command output that shows the wrong behavior. For a design, run a prototype or probe the current tree. Keep repros in your own scratch area. Report each finding with a title, the exact command, the output it printed, and the output the intent requires. Leave out anything you did not run, including style, naming, structure, and risks that need a future change to matter. No findings is a valid result.

## Verify

Rerun each finding's command yourself. Keep a finding only when the output shows the failure and the failure breaks the intent. Drop the rest. Merge findings that share a root cause.

Do not rerank by adversary. They find different failures, so keep every verified finding.

## Blast radius

When the change is small and risky, also run [references/blast-radius.md](references/blast-radius.md). It finds the one fact the change is safe because of and proves it by running code, instead of writing a convincing paragraph.

## Output

```text
## Panel      reviewer -> model (family) per reviewer, panel total
## Intent     one paragraph
## Findings   1..N: command, output, how it breaks the intent, which adversary
## Dropped    per adversary: count and why
## Blast      the safety fact, proven or unproven
```

"No verified findings" is a normal result. Say it plainly; do not pad with unproven risks.
