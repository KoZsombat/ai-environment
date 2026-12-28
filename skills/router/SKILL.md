---
name: router
description: Use only when I ask which skill applies. Maps the request to one skill here or none fits. It never governs a turn on its own.
---

# router

Invoke only when the user names it or asks which skill applies. Never route a turn on your own initiative, never read another skill's body first, and never invoke the chosen skill. The answer is one name, one line of why, and the first step.

> Original to this repo. The mapping is this set's own; see `NOTICE.md`.

## Map the request

Name the user's goal, not the tool. Pick the one row whose trigger matches. If two rows look close, pick the one that names the deliverable the user asked for; if none does, answer "no skill fits; say so and stop".

| Request | Skill |
| --- | --- |
| A vague idea, plan or design, or "grill me" | `grill-me` |
| A term is fuzzy or a decision is hard to reverse | `domain-modeling` |
| A ready spec needs ordered tasks | `planning-and-task-breakdown` |
| Build or fix something test-first | `tdd` |
| One agent writes code and a different agent writes the checks | `split-build` |
| Independent slices need parallel workers | `swarm` |
| A branch, PR or WIP needs review | `code-review` |
| A repo or artifact needs an audit at its project scale, or a named security, performance, accessibility or data audit | `audit` |
| A codebase needs a slop audit, locations and deletion estimates before any delete | `slop-audit` |
| An open PR needs watching, fixes, base-drift handling or an explicitly granted merge | `ship` |
| Someone else's PR or branch, or an old thread, needs takeover, modernization or cleanup | `handoff` |
| A finished diff needs fresh adversaries | `interrogate` |
| A decision is expensive to reverse | `debate` |
| A recurring maintenance chore: dead code, fuzzing, shipped experiments, flaky tests, CI speed, bundle size or docs freshness | `routines` |
| A draft spec or finished artifact needs a multi-persona critique and debate with the user | `council` |
| Smallest complete change, or "be lazy", "yagni" or an over-engineering complaint | `ponytail` |
| A failure, flake or surprise | `diagnosing-bugs` |
| Prove a change works before saying done | `verify` |
| A repo has no scripted way to drive the real app | `create-verification-skill` |
| A UI or logic direction is unclear | `prototype` |
| A page or app screen needs design, tokens and rendered proof | `product-ui` |
| A docs or API fact needs primary sources | `research` |
| Learn a topic over sessions | `teach` |
| Be quizzed or drilled to mastery | `socratic-tutor` |
| Prose has AI tells or filler | `unslop` |
| Customer-facing or marketing copy needs a human voice | `humanizer` |
| Marketing plan, positioning, launch or copy needs playbooks or a council critique | `marketing-council` |
| A design or diff decision needs a rule | `principles` |
| A mistake repeats | `retro` |
| Editing a skill, `AGENTS.md` or a pointer doc | `writing-for-agents` |
| A repo needs a hand-built agent loop | `agent-lab` |
| A short shareable launch video with music, motion and copy | `brag` |
| A repo needs a trusted workplace, create or refactor, with owned-path issues | `workplace` |
| A feature needs the full path from request to done | `loop` |
| Anything else | no skill fits; say so and stop |

## Output

```text
## Skill   <name>, or none
## Why     one line tying the request to that skill's job
## First   the first step, not the whole plan
```

Never invoke the chosen skill, never chain two, and never start the work. Answer, then stop.
