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

## Preview
preview command or URL: <exact command or URL> | none — <reason no preview exists>
CI preview job: <CI job that deploys the preview> | none — <reason>
preview evidence: docs/evidence/<slug>/ — screenshots and logs captured against the preview URL

## Steps
numbered, concrete paths and commands

## Start the loop
the ready-to-paste first prompt
```

Every step is numbered and names exact file paths and commands, not intentions.

## Create track (empty or new project)

Write the plan for the product; do not scaffold or initialise the repo here.

1. **Product surface.** Name the product, its users, its primary surface, the key routes and flows, and the first vertical slice.
2. **Chosen stack.** Record the recommended stack and why (one option with the tradeoff), with the exact commands the repo will use for `run`, `build`, `test`, `lint`, `format` and type check. Leave the stack as a decision for the loop; do not write framework files or an init step.
3. **Preview contract.** Name the preview command or URL, the CI preview job and the evidence path `docs/evidence/<slug>/` for preview screenshots and logs; record `none` with the reason when the project has no preview. Keep it host-neutral: no provider-specific commands or adapters.
4. **Trust environment.** List the exact files and steps to reach trust: `AGENTS.md` (layout, commands, autonomy, stop rules), `docs/security.md`, `docs/CONSTRAINTS.md`, `docs/CONTEXT.md`, `docs/decisions.md`, `docs/EXEMPLARS.md`, `docs/specs/README.md`, `docs/feature-map.md`, `docs/mistakes.md`, `docs/program.md`, the one `verify.sh` gate and one `.github/workflows/` CI job running lint, types, tests and acceptance.
5. **Evidence plan.** Map each user flow to its risk tier and runtime proof: browser screenshots at 1440 and 390, short interaction video, console/network logs, accessibility and Core Web Vitals evidence, and the `check-evidence.sh` tier gate. No feature is done without its artifact.
6. **Loop handoff.** State the first seed spec, its first vertical slice and `ACCEPT:` command; the spec may carry `## Deferred` entries for task-scoped re-grill. Hand off with the `grill-me` prompt below. The loop creates the files after the human approves the spec; 0-to-prod scaffolding stays out of scope.

## Refactor track (existing project)

1. Audit first: dead code, god files, duplicate conventions, lint/type rules off or failing, missing tests, missing verify command. Write the findings into `## Audit` (or a linked `docs/audit.md`) and have a human read it before any rule or threshold is locked.
2. Freeze oracle tests before touching implementation: existing end-to-end and contract tests are read-only; a test change is a spec decision with a cited clause.
3. Make the baseline green: project builds, lint, types and tests pass on `main` under the frozen oracle. Do not start refactoring or lock rules before this gate.
4. Add what the workplace lacks, one step at a time: `AGENTS.md`, `docs/security.md`, `docs/CONSTRAINTS.md`, `verify.sh`, hooks, `.github/workflows/` CI, the preview contract (preview command or URL, CI preview job, `docs/evidence/<slug>/`, or `none` with the reason), `docs/feature-map.md`, `docs/mistakes.md`.
5. Refactor in-place in small slices: one component per change, `main` stays green at every commit, old code deleted in the same change as its replacement. Freeze existing end-to-end and contract tests as the oracle; a test change is a spec decision with a cited clause. Preserve behavior until the old implementation and scaffolding are gone, then redesign.
6. Confirm a fresh clone passes `doctor`, base checks and `verify.sh`, and `main` is green.

## Operate track (already high-trust)

1. Confirm the evidence: fresh clone passes `doctor`, base checks and `verify.sh`; `main` is green.
2. List only the remaining gaps against `docs/CONSTRAINTS.md`, the preview contract and the current `docs/feature-map.md`; propose additions only where a check is missing.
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
