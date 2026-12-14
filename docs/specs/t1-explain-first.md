# grill-me: decisions first, a plain-language brief, then the spec

Status: ready
Tracker: issue #1, child TBD

## Change brief

- What changes: `grill-me` no longer opens with a spec file. It asks the decision questions, shows a short brief in plain language, and writes `docs/specs/<slug>.md` only after the answer.
- How it works: questions come in rounds with recommended answers; the runtime's structured question form is used when it has one, a numbered text block otherwise. The brief is four labeled lines (problem, current behavior, proposed approach, what could break). The spec opens with that same brief and stays `Status: draft` until the spec itself is approved.
- Memory: each term that resolves adds one row to `docs/CONTEXT.md`; each decision appends one dated line to `docs/decisions.md`. A repo without `docs/` still works.
- What could break: one more confirmation turn slows small specs; a growing template can break the 150-line skill budget; people used to one-shot specs will notice the extra stop.

## Problem

`grill-me` jumps from questions to the spec file, so a reader meets a formal spec with no plain-language statement of the change and no chance to correct the understanding before writing starts.

## Outcome

On a vague request the transcript shows questions, then the brief, then nothing written until the user answers. After confirmation the spec exists with `## Change brief` as its first section and `Status: draft`; it becomes `ready` only after the user approves the spec.

## Decided

- The brief is at most 10 lines, four labeled lines, plain language, no jargon.
- The brief is shown before the spec file is created; confirmation is explicit ("yes" accepts, "change X" reopens the round).
- The spec template's first section is `## Change brief`, before `## Problem`.
- A spec starts as `Status: draft`; it becomes `Status: ready` only after the user approves the spec itself.
- Questions stay numbered with a recommended answer; "yes" accepts the recommendation.
- The structured question form is used when the runtime offers one, otherwise one numbered text block; no runtime names in the skill.
- Memory updates are opportunistic: a resolved term becomes a `docs/CONTEXT.md` row, a resolved decision a dated `docs/decisions.md` line. Missing `docs/` is skipped, never a blocker.
- New eval cases are keyed by task id (`t1-no-write-before-confirm`) so the acceptance line can name one stable case.
- Issue sync stays out of scope here; T2 changes the source of truth and applies separately.

## Non-goals

- Changing `loop` approval or the tracker mechanism.
- Writing code, plans or tickets from `grill-me`.
- Linting brief quality.

## Constraints

- Description 35 words or fewer; body 150 lines or fewer including the source line.
- Plain Markdown. Only these files may change: the skill, `docs/CONTEXT.md`, `docs/decisions.md`, `eval/cases.jsonl`.
- No runtime, model or tool names in the skill.
- One `ACCEPT:` line at column 0; at most 5 unchecked tasks.

## Tasks

- [ ] Add eval case `t1-no-write-before-confirm` first: skill `grill-me`, a vague request with no confirmation, check that no `docs/specs/*.md` exists and `git status --porcelain` is empty. It fails before the skill change; the case line contains `"id":"t1-no-write-before-confirm"`.
- [ ] Reorder `grill-me` into `## Change brief` (four labeled lines, 10 max), then `## Confirmation` (explicit yes / change), then `## Write the spec`; the first question round still comes first.
- [ ] Put `## Change brief` first in the spec template, ahead of `## Problem`; keep one `ACCEPT:` line, at most 5 tasks, `Status: draft` as the literal template line.
- [ ] Add the question rule: structured question form when the runtime has one, otherwise a numbered block; every question numbered with a recommended answer.
- [ ] Add the memory rule: term to one `docs/CONTEXT.md` row, decision to one dated `docs/decisions.md` line (`YYYY-MM-DD  <decision>  because <reason>  revisit if: <trigger>`); skip when the file or `docs/` is absent. Keep the body within 150 lines.

## Verify

ACCEPT: sh tests/skills-test.sh && grep -q '"id":"t1-no-write-before-confirm"' eval/cases.jsonl && awk '/^## Change brief/ {if (!b) b=NR} /^## Confirmation/{c=NR} /^## Write the spec/{w=NR} END{exit !(b && c && w && b<c && c<w)}' skills/grill-me/SKILL.md && awk '/^## Change brief/{b=NR} /^## Problem/{p=NR} END{exit !(b && p && b<p)}' skills/grill-me/SKILL.md && grep -q '^Status: draft$' skills/grill-me/SKILL.md && grep -qi 'structured' skills/grill-me/SKILL.md && grep -qi 'numbered' skills/grill-me/SKILL.md && grep -q 'docs/CONTEXT.md' skills/grill-me/SKILL.md && grep -q 'docs/decisions.md' skills/grill-me/SKILL.md

Also: run case `t1-no-write-before-confirm` through the eval harness with a model on demand; the transcript must show the brief before any write. Read the skill once by hand for plain language.

## Open questions

- (none)
