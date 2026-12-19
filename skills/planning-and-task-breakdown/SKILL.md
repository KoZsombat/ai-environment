---
name: planning-and-task-breakdown
description: Turn a spec into small, ordered, verifiable tasks with acceptance criteria and dependencies. Use when a task feels too large or work can be parallelized.
---

# planning-and-task-breakdown

Decompose work into small, verifiable tasks with explicit acceptance criteria. Good breakdown is the difference between an agent that finishes reliably and one that produces a tangle. Every task should fit one focused session.

> Adapted from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills/blob/57d90c8b288b6d87787e6451f24af6e095ef4488/skills/planning-and-task-breakdown/SKILL.md), MIT, (c) Addy Osmani. Changes: local `docs/specs/` state, no external tracker or `tasks/` files, references trimmed to this set.

## When to use

- A spec exists and needs implementable units.
- A task feels too large or vague to start.
- Work can be parallelized across agents or sessions.
- The implementation order is not obvious.

Skip it for a single-file change with obvious scope, or when the spec already has well-defined tasks.

## Step 1: Read-only planning

Before writing code:

- Read the spec and the relevant code.
- Identify existing patterns and conventions.
- Map dependencies between components.
- Note risks and unknowns.

Do not write code during planning. The output is planning notes and the design sketch from Step 2.

## Step 2: Design sketch

Before slicing tasks, write `docs/specs/<slug>.plan.md`:

- Public types and signatures: the names and shapes other modules will use.
- Module edges: who imports whom, and the direction of each dependency.
- Data flow: what enters, what is stored, what leaves.
- Failure modes: the realistic failures and the intended response.
- Rollback: how to undo or disable the change without a data migration.

No task list without a sketch; update it in place when the design changes.

## Step 3: Dependency graph

Map what depends on what. Build foundations first.

```text
schema
  |-- types
  |     |-- endpoints
  |     |     `-- client
  |     `-- validation
  `-- seed / migration
```

## Step 4: Slice vertically

Build one complete path at a time, not all of one layer.

Bad: all schema, then all API, then all UI, then connect.

Good: "user can create an account" (schema + endpoint + form), then "user can log in", then the next slice. Each slice is working and testable.

## Step 5: Write each task

```markdown
## Task N: <short title>

**Description:** one paragraph.

**Acceptance criteria:**
- [ ] <specific, testable condition>

**Verification:**
- [ ] <the focused test command>
- [ ] <the build/typecheck command>
- [ ] <manual or runtime check>

**Dependencies:** none, or one `Depends on: task:N` line per edge.

**Re-grill:** task N when a `## Deferred` entry applies, otherwise none.

**Files likely touched:**
- `path`

**Scope:** XS | S | M | L
```

`Depends on: task:N` names another task by its 1-based index in the same spec, and edges point backwards only. The tracker resolves each to `Depends on: #<n>` on the child issue.

Every task needs acceptance criteria and a verification step. A task that says "implement the feature" is not a task. Mark a task `Re-grill: task N` when a `## Deferred` entry applies; resolve it with a task-scoped interview before implementation.

## Step 6: Order and checkpoints

1. Dependencies first.
2. Each task leaves the system working.
3. Checkpoints after every 2 to 3 tasks.
4. High-risk tasks early.

```markdown
## Checkpoint: after tasks 1-3
- [ ] focused tests pass
- [ ] build passes
- [ ] core flow works end to end
- [ ] human review before continuing
```

## Sizing

| Size | Files | Scope |
| --- | --- | --- |
| XS | 1 | one function or config change |
| S | 1-2 | one component or endpoint |
| M | 3-5 | one feature slice |
| L | 5-8 | multi-component feature |
| XL | 8+ | too large; split it |

Split when a task would take more than one focused session, needs more than three acceptance bullets, touches independent subsystems, or has "and" in its title.

## Parallelization

- Safe: independent feature slices, tests for finished work, docs.
- Sequential: migrations, shared state, dependency chains.
- Coordinate: features sharing an API contract; define the contract first.

## Never overwrite an incomplete plan

Before writing `docs/specs/<slug>.plan.md` or replacing `## Tasks`, check for unchecked tasks. Same work: update in place. Different work: stop and ask; another session may be building it.

## Output

```text
## Spec       path
## Tasks      N total, order
## Parallel   which tasks are independent, or none
## Risks      one line each
## Ready      yes, or the open question
```
