# Skill mechanics

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/productivity/writing-for-agents/SKILL-MECHANICS.md), MIT. Changes: runtime-neutral wording; this set makes every skill named-reachable.

The skill-specific branch of [writing-for-agents](SKILL.md): frontmatter, invocation choice, and router skills.

## Invocation

Two choices, trading the two loads:

- **Model-invoked:** the skill keeps a `description`, so the agent can fire it on its own and other skills can reach it. The user can still type its name. The description is always-loaded context in exchange for discovery.
- **Named-only:** the skill has no model-facing description, so only the human can invoke it. Zero context load, but the human must remember it exists.

In this set every skill is named-reachable. Whether the agent can also fire it from its description is the runtime's choice, not a flag in the file. Do not add runtime-specific invocation keys.

Mechanics:

- Keep the description model-facing and front-load the trigger word.
- A description is a context pointer; the pointer-writing rules in `SKILL.md` apply.
- A model-invoked skill whose content is all reference can be the shared home for reference several skills need.

## Splitting by invocation

Split off a model-invoked skill when you have a distinct leading word that should trigger it on its own, or another skill must reach it. You pay context load for the new description, so independent reach must be worth it.

Shared reference that two named-only skills both need cannot live in either. Put it in a plain file outside the skill system, reachable by path.

## Router skills

When named-only skills multiply past what the human can remember, a **router skill** names the others and when to reach for each. One skill to remember instead of many. It can only hint, never fire them.

## This repo's conventions

- `name` matches the directory.
- `description` says when to use it; 35 words or fewer.
- Body 150 lines or fewer.
- One skill, one job. If you cannot write its "does not do" in one line, it is two skills.
- Every step ends on a criterion that can pass or fail.
- Name the evidence: command, exit code, `file:line`, a number, or "not run".
- Prune no-ops. If a line does not change what the agent does, delete it.
