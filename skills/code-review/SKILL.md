---
name: code-review
description: Review a diff on two axes, standards and spec, with parallel subagents and a 1,000-line size gate. Use on a branch, PR, WIP or fixed-point review.
---

# code-review

Two-axis review of the changes since a fixed point:

- **Standards:** does the code follow this repo's documented standards?
- **Spec:** does the code faithfully implement the originating spec?

Run the axes in parallel subagents when the runtime supports them, so one does not pollute the other. Otherwise run them one after the other and keep the reports separate. Start each with a fresh context window.

Code review reads the diff and the evidence. It does not replace verification; it checks that the right proof exists. For the quality floor, the five moves that weaken it, and how to rank checks, see [references/quality-bar.md](references/quality-bar.md).

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/code-review/SKILL.md), MIT. Changes: local `docs/specs/` source, no issue tracker or setup skill, serial fallback, verification-evidence gate.

Related: `verify` (fallback: run the project's checks and the real artifact yourself)

## 1. Pin the fixed point

Use the commit, branch, tag or merge-base the user named. If none, ask. The diff is `git diff --merge-base <point>` plus untracked files (`git ls-files --others --exclude-standard`). List commits with `git log <point>..HEAD --oneline`.

Confirm the ref resolves and the diff is non-empty before spawning anything. A bad ref or empty diff fails here.

## 2. PR size

Run `python3 <skill-dir>/scripts/pr_size.py --base <point>` (`<skill-dir>` is this skill's own directory; if Python is absent, run `git diff --numstat <point>...HEAD` and apply the same rule by hand: insertions + deletions, tests included, excluding lockfiles, generated paths/files, binaries, docs, migrations and `docs/evidence/**`). At or under 1,000 changed lines passes.

Over 1,000 changed lines blocks a clean verdict unless the diff is split or the PR/spec documents a `size:exception: <reason>`. On failure, report the script's breakdown and 2–3 concrete split options (path slices, commit slices or stacked PRs). Pass a documented reason as `--exception "<reason>"` and cite it in the review. No mandatory CI.

## 3. Find the spec

Look in this order:

1. A path the user passed.
2. `docs/specs/<slug>.md` matching the branch or feature.
3. A spec linked from the commit messages.
4. Ask. If there is none, the Spec axis reports "no spec available".

## 4. Find the standards

Search the repo for files that document how code should be written: `AGENTS.md`, `CLAUDE.md`, `CONTRIBUTING.md`, `CODING_STANDARDS.md`, lint configs. The repo standard always wins over the baseline below. Skip anything tooling already enforces.

Also read `docs/EXEMPLARS.md` when it exists, plus the `Exemplar:` lines in the spec or log. For a pattern with a cited golden file, that file is the standard for it.

For comments, apply [references/comments.md](references/comments.md): why not what, no commented-out code, no unowned TODO, doc comments on public contracts.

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

## 5. Panel

Roles: `reviewer-a`, `reviewer-b`.

Read the review roles from `models.md`'s Review panel table (beside the installed loop skill in a target repo; at the root here): `reviewer-a` and `reviewer-b`, one per family, default panel size 2. Family comes from the Family column, never from a model id. The budget row in `models.md` sets the panel size: low 1, standard 2, high 4; standard is the default. Resolution, fallback and disclosure follow `dispatch.md` (installed beside the loop skill in a target repo; this repo's copy is `docs/dispatch.md`): use only the declared fallback chain, print the fallback hop, and never invent a model.

Print one line per reviewer before the briefs start:

```text
reviewer -> model (family)
```

A runtime that hides its model or family prints `unknown` and says so; `unknown` is not a family and never counts as a second one. When only one family resolves, both reviewers still run and the output says `panel 2 reviewers, 1 family`: the cross-family panel was not met. A missing reviewer role shrinks the panel and the output states the final size. A failed reviewer is reported, never silently replaced by a same-family one.

At size 2, reviewer-a takes the Standards brief and reviewer-b takes the Spec brief, each in a fresh context. A larger even panel puts both families on both axes. Run the reviewers in parallel when the runtime supports subagents; otherwise run them serially and say so.

Each reviewer reports input tokens, output tokens and wall time. Print them per reviewer, then a `panel total` with the summed tokens and wall time. When the runtime does not expose tokens, print `tokens: unavailable`; never estimate tokens or wall time.

After accepted findings are fixed, re-run the panel under the bounded budget in [references/review-loop.md](references/review-loop.md): default 2 rounds, stop on approval, and return to the human if review changes grow the PR.

## 6. Blast radius

Listing the callers is not the check. Ask **what could break outside the diff**, and name **the one fact that makes the change safe**. Walk the failure path, then prove that fact at the cheapest level: a `file:line`, a script or test that calls the real code, or a repro in the running app.

The full procedure is [blast-radius.md](../interrogate/references/blast-radius.md). If that file is absent, work inline:

1. Read the diff for the symbols added, changed and deleted, and for what now behaves differently, including the part the diff does not spell out.
2. Name the safety fact and get it as far as cheaply possible: the line, a step-by-step walk past the failure, or a run that fails loud if you are wrong.
3. Look where a symbol search stops: a wire format, a database column, a config flag, a second process reading the same bytes, code three hops downstream.
4. Report each risk with how it breaks, the `file:line`, and how to check it. Write `unproven` when you could not prove the safety fact.

**Finding bar.** Every finding names the concrete failure path (what input or event reaches what breaks), a severity (`critical`, `high`, `medium`, `low`), a `file:line`, and the cheapest proving check (command, test or repro). A finding without a failure path is downgraded to a question or dropped, with the reason stated.

## 7. Run the axes

**Standards brief:** include both diff commands, the commit list, the standards files, the exemplar table, and the smell baseline. Report per file or hunk: (a) every documented-standard violation, citing the standard; (b) every baseline smell, named, with the hunk quoted; (c) every deviation from the golden file the change cites: name the pattern, the file and what differs. Mark documented breaches as hard; baseline smells and exemplar deviations are judgment calls, never hard failures. A change that cites no exemplar is not a finding. Under 400 words.

**Spec brief:** include both diff commands, the commit list, and the spec contents. Report: (a) requirements missing or partial; (b) behavior not asked for; (c) requirements that look implemented but look wrong; (d) a changed behavior with no check at the right layer. Quote the spec line for each finding. Under 400 words.

## 8. Verification evidence

A diff is not proof. Check the evidence the change carries:

- A changed behavior has a test or runtime check that fails without the change.
- Static checks ran: lint, typecheck, build. A green unit test does not cover a type error or a broken build.
- An API or MCP tool change has a contract test or one real client call.
- A UI change has a screenshot, video or end-to-end check, and a named user path. If `docs/feature-map.md` exists, the path is from it.
- A performance-sensitive change has a before and after number and answers the 10x question: "Can this be at least 10x faster? If not, prove the ceiling", recording the measured baseline and the limiting fact. Optional outside performance-sensitive changes.
- A security-sensitive change names the threat and the check.
- No check was skipped, weakened or deleted to get green.

A missing check is a finding, not a reason to run the whole suite inside review. Send it back to the verification step.

## 9. Aggregate

Present the two reports under `## Standards` and `## Spec`, then the evidence findings under `## Evidence`. Do not merge or rerank the two axes; the separation is the point. Every finding carries its failure path, severity, `file:line` and proving check; an unproven finding is marked `unproven`. End with one line: total findings per axis and the worst issue within each axis.

## 10. Human review

Agent review is useful, not sufficient. A human reviews a stake-dependent subset: the plan, the design, or the result. Say which part needs human eyes before merge.

## Output

```text
## Fixed point    <ref>, N commits, N files
## Standards      N findings (M exemplar deviations), worst: <one line>
## Spec           N findings, worst: <one line>
## Evidence       N findings, missing checks
## Blast radius   the safety fact, its proof, risks left unproven
## Size           N changed lines (limit 1000), split options or size:exception
## Human review   <what the human must check>
```
