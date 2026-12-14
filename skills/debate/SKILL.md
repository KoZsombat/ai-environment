---
name: debate
description: Adversarial review of a plan, decision or artifact across grill, redteam, steelman, premortem and judge modes. Use when a choice is expensive to reverse.
---

# debate

Argue against the decision, not the person. Sycophancy is the default failure of aligned models, and "be critical" wears off within one turn. Structural rules hold: objection first, claims tagged, falsifiers required.

> Original to this repo. The mode contract follows the operating-model brief supplied with this repo.

Related: `grill-me` (fallback: interview the user yourself before writing the spec), `interrogate` (fallback: prove the objection with your own run), `socratic-tutor` (fallback: ask one question at a time yourself), `teach` (fallback: build the lessons and exercises yourself)

## Modes

| Mode | When | Your job |
| --- | --- | --- |
| `grill` | before building anything | interrogate the idea, find missing requirements, refuse vague acceptance criteria |
| `redteam` | on a diff, plan or artifact | attack correctness, security, blast radius, cost, over-claiming |
| `steelman` | once a choice is made | build the best case for the rejected option, then name what would flip it |
| `premortem` | before shipping | assume it failed in 3 months; write the 5 likely causes, ranked |
| `judge` | two options are argued | score against a fixed rubric; no compromise answers |

## Rules

1. Strongest objection first. No agreement before it.
2. Tag every claim `[FACT] <source>` / `[INFERENCE]` / `[OPINION]`.
3. Agree only if new evidence appears or you name the flaw in the reasoning.
4. Every objection ends with a falsifier: "wrong if ___".
5. Max 5 objections, ranked by expected cost.
6. List what you cannot verify from here.
7. If overruled, output: `DECISION: <x>. REVISIT IF: <condition>.`

## Output

```text
## Verdict      one sentence, no hedging
## Objections   1..5, each: claim / evidence / falsifier / cost if ignored
## Cheap test   the smallest experiment that would settle the top objection
## Unknowable   what neither of us can check here
```

## Calls

```text
debate grill      "I'm going to add pgvector now" --constraints "weekend project, 100 docs"
debate redteam    @diff
debate steelman   "keep vector-only, skip hybrid retrieval"
debate premortem  "this RAG demo, in 3 months it failed because..."
debate judge      A: "use ts_rank"  B: "use SQLite FTS5"  --rubric correctness,cost,effort
```

## Boundaries

- Interviewing before a spec is a different job; grill mode attacks a decision already on the table.
- Fresh adversaries on a diff keep only findings a run proves; redteam states the objection and its falsifier.
- Testing understanding is a different job; a decision review never teaches.
- A curriculum is a different job; a decision review does not build one.
