# Workplace plan

On entry, read the current project and write one plan, `docs/workplace-plan.md`, before any app or workplace file changes. The plan is the only artifact created before the human approves it.

## Inspect and classify

Read whatever exists, even in an empty directory:

- `git status` and the working tree, including hidden files; an empty directory or repo with no commits is still a valid target.
- Manifests and tool config: `package.json`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `Makefile`, lockfiles, linters and type config.
- `AGENTS.md`, `README.md`, `docs/` (specs, decisions, context, security, constraints, feature map, mistakes, program), `NOTICE.md` and `licenses/`.
- `.github/workflows/`, hooks, `verify.sh`, `scripts/`, `tests/`, `templates/`.

Print the mode with the evidence that chose it:

| Mode | Evidence |
| --- | --- |
| `create` | empty directory, no commits, or only a stub with no app or tests |
| `refactor` | existing app or tests, and `doctor`/base checks/`verify.sh` missing, red or not green on a fresh clone |
| `operate` | already high-trust: audit done, `verify.sh` and base checks pass on a fresh clone, `main` green |

When evidence is mixed, pick the earlier mode and say why. Then write `docs/workplace-plan.md` with exactly these sections in this order:

```markdown
# Workplace plan

## Mode
create | refactor | operate — one sentence of evidence

## Audit
what was inspected; findings, gaps and risks

## Steps
numbered, concrete paths and commands

## Start the loop
the ready-to-paste first prompt
```

Every step is numbered and names exact file paths and commands, not intentions.

## Create track (empty or new project)

1. Copy the starter: `sh templates/init.sh <dir> "<name>"`, or copy `templates/starter/` into the repo.
2. Run `sh verify.sh` and fix until it exits 0.
3. Write `AGENTS.md`: layout, one convention per thing, commands, how to take an issue, how to verify, when to stop and ask, autonomy boundaries (what the agent may do alone and what needs human approval).
4. Write `docs/security.md` (secrets, untrusted input, permissions, dependency policy) and `docs/CONSTRAINTS.md` (budgets: hooks, CI workflows, verify commands, MCP servers, project skills).
5. Add one real failing test for the first feature, then make it pass; add one exemplar feature file in the repo's layout.
6. Keep one verify command (`sh verify.sh`) and wire one CI workflow in `.github/workflows/` that runs lint, types, tests, acceptance and verification.
7. Create `docs/feature-map.md`, `docs/mistakes.md`, `docs/decisions.md`, `docs/CONTEXT.md`; confirm a fresh clone passes `sh verify.sh`.

## Refactor track (existing project)

1. Audit first: dead code, god files, duplicate conventions, lint/type rules off or failing, missing tests, missing verify command. Write the findings into `## Audit` (or a linked `docs/audit.md`) and have a human read it before any rule or threshold is locked.
2. Freeze oracle tests before touching implementation: existing end-to-end and contract tests are read-only; a test change is a spec decision with a cited clause.
3. Make the baseline green: project builds, lint, types and tests pass on `main` under the frozen oracle. Do not start refactoring or lock rules before this gate.
4. Add what the workplace lacks, one step at a time: `AGENTS.md`, `docs/security.md`, `docs/CONSTRAINTS.md`, `verify.sh`, hooks, `.github/workflows/` CI, `docs/feature-map.md`, `docs/mistakes.md`.
5. Refactor in-place in small slices: one component per change, `main` stays green at every commit, old code deleted in the same change as its replacement. Freeze existing end-to-end and contract tests as the oracle; a test change is a spec decision with a cited clause. Preserve behavior until the old implementation and scaffolding are gone, then redesign.
6. Confirm a fresh clone passes `doctor`, base checks and `verify.sh`, and `main` is green.

## Operate track (already high-trust)

1. Confirm the evidence: fresh clone passes `doctor`, base checks and `verify.sh`; `main` is green.
2. List only the remaining gaps against `docs/CONSTRAINTS.md` and the current `docs/feature-map.md`; propose additions only where a check is missing.
3. Keep the plan short: steps that verify and refresh state, not rebuilds.

## Start the loop

End the plan with a `## Start the loop` section containing this prompt, ready to paste:

```text
Grill me about docs/workplace-plan.md. Read that file first and turn it into a spec.
```

Do not start editing, create app files, or lock rules after writing the plan. Stop, show the plan path, the mode and the prompt, and wait for the human to run it. The normal loop turns the plan into a spec and executes the steps; this skill never runs the create, refactor or orchestrate stages itself.

## Boundaries

- Only `docs/workplace-plan.md` is written before approval. No issues, worktrees, hooks, rules or app code.
- Read-only on everything else; never overwrite existing docs or tests.
- If the repo is empty, `create` needs no prior context beyond the target directory name; if the name is missing, ask the one question.
- The plan stays usable as the input to the next stage: `## Start the loop` is the handoff.
