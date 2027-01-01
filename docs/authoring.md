# Writing a SKILL.md

Everything here is plain Markdown. No runtime, no frontmatter beyond two keys, no scripts.

## Frontmatter

```markdown
---
name: verify
description: Prove a change works with the project's own checks and the real artifact. Use before saying done.
---
```

- `name` matches the directory: `skills/verify/SKILL.md` is `verify`.
- `description` says when to use it, in the words a request would use. It is the discovery surface, so it decides whether the skill is reached. 35 words or fewer.
- Nothing else. No model, no tools, no flags, no `disable-model-invocation`.

## Source line

Every copied skill starts with one line after the frontmatter:

```markdown
> Adapted from [mattpocock/skills](https://github.com/.../commit/.../skills/...), MIT. Changes: local `docs/` state, no runtime flags.
```

An original skill says `> Original to this repo.` The line names the repo, the pinned commit, the license and the changes. `NOTICE.md` lists every source; `licenses/` holds the full texts.

## Budget

- Description: 35 words or fewer.
- Body: 150 lines or fewer, including the source line.
- Reference material goes in a sibling file and is reached by a pointer. It loads only when needed.
- No fixed skill count cap. Add a skill only for one distinct job that earns its upkeep and has a test.

## Shape

```text
frontmatter   name, description
source        upstream repo, commit, license, changes
body          inputs, numbered steps, output contract, hard rules
```

1. **One job per skill.** The test: can you write its "does not do" in one line? If not, it is two skills.
2. **Every step ends on a criterion** that can pass or fail. "Understand the code" invites premature completion; "the failing test exists and is red" does not.
3. **Lead with the target behavior.** State what to do; a prohibition drags the forbidden action into context. Keep a ban only as a hard guardrail, paired with the target.
4. **Name the evidence.** A skill that reports back says what counts as proof: command, exit code, `file:line`, a number, or "not run".
5. **Prune no-ops.** If a line does not change what the agent does, delete it.

## Portability

- No runtime names, model ids, hook names, MCP server names or installed paths.
- No project-specific stack: no TypeScript, React, Next.js, Tailwind, framework or component-library rules.
- No assumed non-interactive flags. If a command needs them, leave it to the user and say so.
- A skill body never names another skill. A cross-skill pointer is a backticked name on a `Related:` line, as `<skill> (fallback: <what to do when it is absent>)`, comma-separated with no commas inside the text.
- A fallback is a concrete next action ("write the failing test yourself"), never "install it". `loop` alone composes steps and gives each delegation its fallback; `router` alone maps a request to a name. No other skill may treat a sibling as a prerequisite.
- Skills must not depend on a tool that is not in the repo.
- Subagents are optional. Every skill that fans out also has a serial fallback.

## State

Project memory goes under `docs/`; the teaching workspace under `learning/`:

```text
docs/specs/<slug>.md
docs/specs/<slug>.log.md
docs/specs/<slug>.plan.md
docs/CONTEXT.md
docs/CONTEXT-MAP.md
docs/EXEMPLARS.md
docs/decisions.md
docs/mistakes.md
docs/program.md
docs/CONSTRAINTS.md
docs/feature-map.md
docs/research/<slug>.md
docs/security.md
learning/MISSION.md
learning/RESOURCES.md
learning/lessons/
learning/learning-records/
```

Do not write to the repo root or the skill folder unless the user asks.

## Test it

```bash
sh dev/tests/skills-test.sh
```

The test checks the budget, frontmatter, source lines, forbidden runtime and stack tokens, the skill count, the README index, reference reachability and the rules line count. It also fails on a skill named outside a `Related:` line (except in `loop` and `router`, and the source line) and on a `Related:` clause without a `fallback:`, with a self-test that proves both checks catch a violation. Then run the skill on a real task. A step that never changed an outcome is decoration; a description that never got matched means the wording is wrong.
