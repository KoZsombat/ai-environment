# Cross-model review and cost policy
Status: ready
Tracker: issue #1, child TBD

## Change brief

`models.md` gains a review panel: `reviewer-a` = `review/claude` (Anthropic), `reviewer-b` = `plan/gemini` (Google), a Family column, effort per role, and a default panel size of 2.

`code-review` and `interrogate` run one reviewer per family, in parallel when subagents exist and serially otherwise. Each prints `reviewer -> model (family)`. When only one family resolves, the reviewers still run and the output says the cross-family panel was not met.

Both skills work on any diff without a spec: `code-review` reports `no spec available` and reviews against the stated intent; `interrogate` takes intent from the request, commits and diff.

Each reviewer reports input/output tokens and wall time; the skill prints a panel total. `loop` appends the `## Review panel` block to `docs/specs/<slug>.log.md` and writes no log when no spec exists.

What could break: a runtime that hides its model or family must print `unknown` and disclose it; a config change can put both roles in one family, so the panel must detect that before claiming two; model ids age, so the Family column and the fallback are the durable parts.

## Problem

One model family shares its blind spots across a review, and review cost is invisible, so a two-family panel cannot be enforced or tuned.

## Outcome

- `models.md` maps `reviewer-a` to `review/claude` (Anthropic), `reviewer-b` to `plan/gemini` (Google), with Family, effort and default panel size 2.
- `code-review` and `interrogate` dispatch both families by default, print `reviewer -> model (family)`, and disclose a one-family fallback.
- Both skills review a diff with no spec: `code-review`'s Spec axis reports `no spec available`; `interrogate` derives intent from the request and commits.
- Per-reviewer tokens and wall time, plus the panel total, are printed; when a spec exists, `loop` appends the panel block to its log.

## Decided

- reviewer-a is the `review` role (Claude/Anthropic); reviewer-b is the `plan` role (Gemini/Google). Both run at high effort, one slot each; default panel size 2.
- Panel size counts reviewers. At size 2, `code-review` gives reviewer-a the Standards axis and reviewer-b the Spec axis, each in a fresh context; a larger even panel puts both families on both axes. `interrogate` runs 2 adversaries, one per family.
- Family is read from the Family column in `models.md`, never guessed from a model id. `unknown` is not a family: it is disclosed and never counted as a second family.
- With one family, both reviewers still run and the output states `panel 2 reviewers, 1 family`. A missing reviewer role shrinks the panel and the output states the final size.
- Tokens are printed when the runtime exposes them; otherwise `tokens: unavailable`. Never estimate tokens or wall time.
- Review skills print the `## Review panel` block and write no docs state. `loop` owns the spec log and appends the block unchanged.
- A reviewer failure is reported, never silently replaced by a same-family reviewer.

## Non-goals

- No automatic model selection beyond the two configured reviewer roles.
- No pricing lookup, budget enforcement or live cost estimates.
- No change to the review axes, the smell baseline, or interrogate's run-proof rule.
- No new dependency, hook or runtime-specific model flag.

## Constraints

- Skill bodies stay at 150 lines or fewer, descriptions at 35 words or fewer, with no runtime names.
- `models.md` remains a dated policy snapshot; the Family column is explicit and model ids are perishable.
- Deterministic checks live in `verify.sh`; model evals run on demand.
- `sh verify.sh` and `sh tests/skills-test.sh` stay green.
- `docs/specs/<slug>.log.md` is the only log path; no log is written without a spec.

## Tasks

- [ ] Add the failing T4 cases to `eval/cases.jsonl`: `t4-panel` (two reviewers, `->` list) and `t4-fallback` (one family disclosed), with `models.md` and `models-single-family.md` fixtures. Add `tests/review-panel-test.sh` with the checks in Verify and wire it into `verify.sh`; it fails before the rest.
- [ ] `models.md`: add a Review panel table with Role, Model, Family, Effort, Slots; reviewer-a = `review/claude` (Anthropic, high, 1), reviewer-b = `plan/gemini` (Google, high, 1); state default panel size 2.
- [ ] `code-review`: add the panel step; reviewer-a runs Standards and reviewer-b runs Spec in separate fresh contexts at the default size; print `reviewer -> model (family)` and the panel line; disclose `panel 2 reviewers, 1 family` when only one family resolves; keep working with no spec.
- [ ] `interrogate`: assign the two adversaries to the two families, one per reviewer; print the same reviewer and fallback lines; derive intent from the request, commits and diff with no spec.
- [ ] Metrics: each reviewer reports input/output tokens (or `unavailable`) and wall time; the skill prints the panel total; `loop` appends the `## Review panel` block to the spec log and writes nothing without a spec.

## Verify

ACCEPT: sh tests/review-panel-test.sh && sh tests/skills-test.sh

`tests/review-panel-test.sh` proves:

- `models.md` has one `reviewer-a` row with `review/claude` and one `reviewer-b` row with `plan/gemini`, a `Family` column, an effort per reviewer, and a default panel size of 2; the two families differ.
- `eval/cases.jsonl` contains `t4-panel` and `t4-fallback`; the latter uses the one-family fixture.
- `code-review` and `interrogate` each name both reviewer roles, the `reviewer -> model (family)` line, the one-family and unknown-family disclosures, the no-spec path, and per-reviewer tokens and wall time.
- `loop` names the `## Review panel` block in the step that appends the spec log.
- `verify.sh` runs `tests/review-panel-test.sh`.
- The check fails against a mutated copy with the fallback sentence removed or both families set to the same value.

Also: `sh verify.sh`; and on demand `AGENT_CMD=... sh eval/run.sh --case t4-panel --case t4-fallback`.

## Open questions

- (none)
