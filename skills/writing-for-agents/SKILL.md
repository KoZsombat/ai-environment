---
name: writing-for-agents
description: Write skill, AGENTS.md and pointer docs that agents follow predictably: context pointers, progressive disclosure, completion criteria and pruning. Use when editing agent docs.
---

# writing-for-agents

Reference for any document an agent consumes: a skill, an `AGENTS.md` or `CLAUDE.md`, or a doc reached by a pointer. The packaging differs; the writing does not. The agent takes the same process every run, not the same output.

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/productivity/writing-for-agents/SKILL.md), MIT. Changes: local conventions, no runtime-specific invocation flags. Skill mechanics live in [SKILL-MECHANICS.md](SKILL-MECHANICS.md).

## Context pointers

A **context pointer** is a reference in the agent's context that names out-of-context material and encodes when to reach it. A skill description is one; a line in `AGENTS.md` naming a doc is the same object. The pointer's wording, not its target, decides whether the agent reaches the material.

A pointer does two jobs: says what the material is, and lists the branches that should trigger it. Every word of an always-loaded pointer costs on every turn.

- Front-load the leading word.
- One trigger per branch. Synonyms for one branch are one branch written twice.
- Cut identity the body already carries.

## The two loads

- **Context load:** always-loaded material spending tokens and attention every turn.
- **Cognitive load:** cost on the human of knowing which document exists and when to reach for it.

Material reached only through a pointer escapes context load at the price of the pointer. Material with no pointer rides entirely on cognitive load.

## Information hierarchy

A document is made of **steps** (ordered actions) and **reference** (definitions and rules consulted on demand). Place each piece:

1. **In-file step:** what the agent does, in order.
2. **In-file reference:** consulted on demand, often a flat peer set.
3. **Disclosed reference:** pushed to a sibling file, reached by a pointer.

Push too little down and the top bloats. Push too much and you hide what the agent needs. **Progressive disclosure** is the move down the ladder so the top stays legible. The test is branching: inline what every branch needs; disclose what only some branches reach.

**Co-location** keeps a concept's definition, rules and caveats under one heading. **Sprawl** is the failure mode: a document too long even when every line is live.

## Steps and completion criteria

Every step ends on a **completion criterion**: the condition that says the step is done. Two properties make it useful:

- **Clarity:** can the agent tell done from not-done? A vague bound invites premature completion.
- **Demand:** how much it requires. "Every modified model accounted for" forces thorough work where "produce a change list" does not.

The strongest criteria are checkable and exhaustive. If a bound is irreducibly fuzzy and you see the rush, split the sequence across a real context boundary (a hand-off or a subagent).

## When to split

- **By sequence:** keep later steps out of view when they tempt the agent to rush the current one. Merging sequences exposes them.
- **By invocation:** see [SKILL-MECHANICS.md](SKILL-MECHANICS.md).

## Leading words

A **leading word** is a compact concept already in the model's pretraining that the agent thinks with: lesson, fog of war, tracer bullet. Repeated as a token, never as a sentence, it anchors a region of behavior in few tokens.

- Collapse a triad spelled out at three sites into one word.
- "fast, deterministic, low-overhead" -> *tight*.
- "a loop you believe in" -> *red*, a binary observable state.

**Negation** is the failure beside this lever: steering by prohibition drags the forbidden behavior into context. Prompt the positive target. Keep a ban only as a hard guardrail, paired with the positive.

## Pruning

- Keep each meaning in a **single source of truth**. Duplication costs maintenance and inflates a meaning's prominence.
- The **environment** is a source too: scripts, config, layout, `--help`. A document that restates it is a cache; cache only what the agent cannot find by looking.
- Check relevance: does the line still bear on what the document does? Shorter documents are easier to keep relevant. The default fate is **sediment**: stale layers that settle because adding feels safe and removing feels risky.
- Hunt **no-ops** sentence by sentence. An instruction the model already obeys pays load to say nothing. Test by running the document, not by debate. If a sentence fails, delete it instead of trimming words.

## Local conventions

- Frontmatter has two keys: `name` and `description`. Nothing else.
- The description says when to use the skill, in the words a request would use. Keep it at 35 words or fewer.
- Body: 150 lines or fewer. Inputs, numbered steps, output contract, hard rules.
- Every copied skill carries a source line naming the repo, commit, license and what changed. See `NOTICE.md`.
- State lives in `docs/` or `learning/`, never in the skill folder.
- No runtime names, model ids, hook names or installed paths.
