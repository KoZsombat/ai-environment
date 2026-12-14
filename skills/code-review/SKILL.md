---
name: code-review
description: Review a diff on two axes, standards and spec, with parallel subagents when available. Use for a branch, PR, WIP, or review since a fixed point.
---

# code-review

Two-axis review of the changes since a fixed point:

- **Standards:** does the code follow this repo's documented standards?
- **Spec:** does the code faithfully implement the originating spec?

Run the axes in parallel subagents when the runtime supports them, so one does not pollute the other. Otherwise run them one after the other and keep the reports separate. Start each with a fresh context window.

Code review reads the diff and the evidence. It does not replace `verify`; it checks that the right proof exists. For the quality floor, the five moves that weaken it, and how to rank checks, see [references/quality-bar.md](references/quality-bar.md).

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/code-review/SKILL.md), MIT. Changes: local `docs/specs/` source, no issue tracker or setup skill, serial fallback, verification-evidence gate.

## 1. Pin the fixed point

Use the commit, branch, tag or merge-base the user named. If none, ask. The diff is `git diff --merge-base <point>` plus untracked files (`git ls-files --others --exclude-standard`). List commits with `git log <point>..HEAD --oneline`.

Confirm the ref resolves and the diff is non-empty before spawning anything. A bad ref or empty diff fails here.

## 2. Find the spec

Look in this order:

1. A path the user passed.
2. `docs/specs/<slug>.md` matching the branch or feature.
3. A spec linked from the commit messages.
4. Ask. If there is none, the Spec axis reports "no spec available".

## 3. Find the standards

Search the repo for files that document how code should be written: `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `CODING_STANDARDS.md`, lint configs. The repo standard always wins over the baseline below. Skip anything tooling already enforces.

Also read `docs/EXEMPLARS.md` when it exists, plus the `Exemplar:` lines in the spec or log. For a pattern with a cited golden file, that file is the standard for it.

Always carry this smell baseline (Fowler, *Refactoring*, ch. 3). Each is a judgment call, never a hard violation:

- **Mysterious Name:** the name does not reveal what it does or holds. Rename; if no honest name comes, the design is murky.
- **Duplicated Code:** the same logic shape appears in more than one hunk or file. Extract the shared shape.
- **Feature Envy:** a method reaches into another object's data more than its own. Move it to that data.
- **Data Clumps:** the same fields or params keep travelling together. Bundle them into one type.
- **Primitive Obsession:** a primitive stands in for a domain concept. Give the concept a small type.
- **Repeated Switches:** the same switch or if-cascade on the same type recurs. Use one shared map or polymorphism.
- **Shotgun Surgery:** one logical change forces scattered edits. Gather what changes together.
- **Divergent Change:** one module is edited for unrelated reasons. Split by reason.
- **Speculative Generality:** abstraction or hooks for needs the spec does not have. Delete it.
- **Message Chains:** long `a.b().c().d()` navigation. Hide the walk behind one method.
- **Middle Man:** a class or function that mostly delegates. Cut it and call the target.
- **Refused Bequest:** a subclass ignores most of what it inherits. Use composition.

## 4. Run the axes

**Standards brief:** include both diff commands, the commit list, the standards files, the exemplar table, and the smell baseline. Report per file or hunk: (a) every documented-standard violation, citing the standard; (b) every baseline smell, named, with the hunk quoted; (c) every deviation from the golden file the change cites: name the pattern, the file and what differs. Mark documented breaches as hard; baseline smells and exemplar deviations are judgment calls, never hard failures. A change that cites no exemplar is not a finding. Under 400 words.

**Spec brief:** include both diff commands, the commit list, and the spec contents. Report: (a) requirements missing or partial; (b) behavior not asked for; (c) requirements that look implemented but look wrong; (d) a changed behavior with no check at the right layer. Quote the spec line for each finding. Under 400 words.

## 5. Verification evidence

A diff is not proof. Check the evidence the change carries:

- A changed behavior has a test or runtime check that fails without the change.
- Static checks ran: lint, typecheck, build. A green unit test does not cover a type error or a broken build.
- An API or MCP tool change has a contract test or one real client call.
- A UI change has a screenshot, video or end-to-end check, and a named user path. If `docs/feature-map.md` exists, the path is from it.
- A performance change has a before and after number.
- A security-sensitive change names the threat and the check.
- No check was skipped, weakened or deleted to get green.

A missing check is a finding, not a reason to run the whole suite inside review. Send it back to `verify`.

## 6. Aggregate

Present the two reports under `## Standards` and `## Spec`, then the evidence findings under `## Evidence`. Do not merge or rerank the two axes; the separation is the point. End with one line: total findings per axis and the worst issue within each axis.

## 7. Human review

Agent review is useful, not sufficient. A human reviews a stake-dependent subset: the plan, the design, or the result. Say which part needs human eyes before merge.

## Output

```text
## Fixed point    <ref>, N commits, N files
## Standards      N findings (M exemplar deviations), worst: <one line>
## Spec           N findings, worst: <one line>
## Evidence       N findings, missing checks
## Human review   <what the human must check>
```
