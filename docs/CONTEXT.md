# Context

`ai-environment` is a portable operating layer for AI coding agents: rules, skills, memory, gates and a measurement loop.

| term | means | trap |
| --- | --- | --- |
| skill | a `skills/<name>/SKILL.md` folder with a trigger, procedure and output contract | not a slash command; the description is the discovery surface |
| reference | a file under a skill that loads only when the skill points at it | an unlinked reference is dead weight |
| spec | `docs/specs/<slug>.md`, starts `Status: draft`, approved with `Status: ready` and one `ACCEPT:` command | no acceptance check, no build |
| change brief | four plain-language lines shown before a spec is written: problem, current behavior, proposed approach, what could break | "yes" confirms understanding, not implementation; the spec still needs its own approval |
| loop | the interactive path from vague request to verified done | not a shell script; state lives in local workflow docs during the run and the PR body after cleanup |
| gate | a deterministic check that fails on a real mistake | prose is a suggestion, not a gate |
| adapted | copied from an upstream repo, with source line, commit and license | the source line is part of the contract |
| original | written for this repo | still needs evidence and a source line |
| debate | adversarial review of a decision in five modes | not a tutor; it will happily explain and feel like learning |
| socratic-tutor | one-question-at-a-time drilling with a level 0-5 map | not for one-off "explain X" questions |
| eval | a fresh-session task with a machine-checkable pass condition | a green run without a baseline proves nothing |
| exemplar | the golden file a pattern follows, named in `docs/EXEMPLARS.md` | a stale row teaches old code; promote only after verify and review |
| context map | `docs/CONTEXT-MAP.md` rows of path -> context file | the longest match wins and it supersedes `docs/CONTEXT.md` |
| bootstrap | the skill that copies `templates/starter/` into an empty directory | a scaffold with day-zero gates, not a codebase generator |
| workplace | the skill that creates or refactors a high-trust repo and hands off owned-path issues | one job: the repo environment agents can be trusted in, not an app generator |
| program | `docs/program.md`, the table of ready features and their waves | a single feature is a one-row program; same-wave owned paths never overlap |
| auto-route | the skill that matches installed skill descriptions and loads only the needed skill bodies; asks only when the match is ambiguous or routing was requested | not `router`; not an always-on pass over every skill |
| context note | the short session note the agent refreshes after each user prompt and its final result with what was asked, what changed and the check result; omp keeps it plus recent units as active context, compacts at 50%, and preserves the raw transcript searchable on disk | not the session journal; not refreshed per tool result; raw transcript stays on disk |
| DESIGN.md | small per-project product-ui brief with audience, job, conversion goal, look words, references, constraints, chosen direction, tokens/art decisions and open decisions | not a style preset or exemplar gallery; technical token/art generation is optional via product-ui `tokens.py`/`art.py` |
| PR-size gate | code-review check counting changed lines (1,000 max) and listing split options or a documented `size:exception` | not a mandatory CI gate |
| release bump | automatic on green `main`: explicit `release:*` label or `scripts/release-suggest.sh` fallback from commits since the latest tag; `patch`/`minor` bump x.y.z+1, `major` bumps x.y+1.0, `release` bumps x+1.0.0 | not semantic-version order: `release` is the one that bumps the first number; `release:skip` suppresses it |
| seed spec | a ground-up spec that fixes only constraints, outcome and the first vertical slice, with later decisions under `## Deferred` tied to tasks | not a full architecture; `## Open questions` still stays empty before `ready` |
| re-grill | one bounded, task-scoped `grill-me` round before a task marked `Re-grill` | not a second spec and not a re-run of the whole design tree |
| first grill | the first interview round for a new feature/spec; it asks the model roles and records `Models:` and `Cleanup:` in `## Decided` | not a task re-grill; re-grills reuse the recorded models and cleanup consent |
| local workflow docs | spec, log and scratch kept untracked during the loop; compose the PR body, then delete local spec after explicit `good` before push (or after PR creation if the body needs spec content); commits carry code, tests and the evidence exception; the final report shows all evidence inline | not git state after cleanup; the PR body is the resume |
| evidence exception | `docs/evidence/<slug>/` committed with the PR so raw URLs resolve, then removed in the post-merge cleanup commit | not local scratch; it is the one proof artifact kept until merge |

## Boundaries

- `docs/` holds project memory: context, specs, decisions, mistakes, constraints, feature map, program, research.
- `dev/` holds maintainer-only tooling: tests, eval, benchmark, website and prototype.
- `learning/` holds the teaching workspace generated by `teach`.
- `.agents/` is not used.
