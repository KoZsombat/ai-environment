# Where this can go

What the set does now, what the three packs still have that this one does not, and what is worth adding. Nothing below is committed to; it is a menu.

## Now

Eighteen skills, two original and sixteen adapted, one of which (`create-verification-skill`) generates a project-local verification skill and feature map on demand. One interactive loop, on-disk state under `.agents/`, a 35-word/150-line context budget, attribution and licenses, a copy-only installer. No shell loop, no runtime config, no project-specific stack skills.

- `grill-me` interviews and writes the spec; `domain-modeling` pins the vocabulary.
- `planning-and-task-breakdown` orders the tasks; `loop` builds with `tdd` and fans out with `swarm` when it can.
- `code-review` checks the diff against the standards and the spec; `interrogate` sends fresh adversaries at the result.
- `verify` proves it; `create-verification-skill` gives a repo the driver and feature map that make runtime proof repeatable.
- `retro` turns a repeated mistake into the strongest gate that prevents it.
- `diagnosing-bugs`, `prototype`, `research`, `teach`, `unslop`, `principles` and `writing-for-agents` cover the rest of the week.
- ShipLARP owns codebase initialization and the high-trust environment. What this set wants from it, and how it works without it, is in the README.

## Gaps, in rough order

1. **Skill evals.** addyosmani ships eval cases per skill. Nothing here measures whether a description or body change helps. Two or three cases for `grill-me` and `loop` would make every edit measurable.
2. **Issue-tracker handoff.** `.agents/specs/` is local. pstack and addyosmani bridge to a tracker; this is the seam to settle with ShipLARP, not to duplicate.
3. **Codebase tour.** pstack's `how`/`why` and the `teach` codebase mode are useful for a new repo. The current `teach` has a codebase mode in prose but no dedicated tour skill.
4. **Subagent portability.** `swarm`, `loop`, `code-review` and `interrogate` all degrade to serial when the runtime has no subagents. A small capability probe would make the fallback explicit instead of a conditional sentence.
5. **State cleanup.** `.agents/specs/` grows. Nothing prunes done specs or stale logs; a one-line retention rule would help.
6. **Generated-skill drift.** `create-verification-skill` writes a project-local skill and feature map; nothing rechecks them when the app changes. A drift check would keep the map honest.
7. **Upstream refresh.** Sixteen skills are pinned to three commits. No script shows what changed upstream, so refreshing is manual. A diff against the pinned commits would make it cheap.

## What to take, by what you want

| If you want | Take | Do not take |
| --- | --- | --- |
| the current daily loop | this set | more lifecycle commands |
| proof a skill edit helps | addyosmani's eval-case shape | its full skill surface |
| a harder review | this set's `interrogate` | pstack's arena, model routing and playbooks |
| project-aware verification | this set's `create-verification-skill` | the generated skill checked into this repo |
| team projects, parallel agents, security | ShipLARP | anything here beyond `grill-me`, `loop` and `verify` |

## What I would build next, one line each

1. Eval cases for `grill-me` and `loop`, run before a prompt change lands.
2. A `.agents/specs/` retention rule: delete a done spec after its PR merges.
3. A capability probe so every fan-out skill states "serial" or "parallel" from a fact, not a guess.
4. A codebase tour skill, or a `teach` mode that walks the tree once and writes the map.
5. A drift check for generated verification skills: launch, doctor, one mapped feature.
6. A refresh diff against the three pinned commits.
