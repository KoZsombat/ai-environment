# Human proof in the PR

Status: ready
Tracker: issue #1, child TBD

## Change brief

`loop`'s PR reference stops producing a summary plus a merge-danger note. It now produces the body a human can review without the diff: what changed in plain language, why, what could break, the `ACCEPT` command with its exit code and real output, an evidence table (artifact → path → what it shows), and the issue link. Screenshots are embedded from the branch's raw URL; files live in `docs/evidence/<slug>/` at 2 MB or less each. `tests/skills-test.sh` fails when a required section disappears, and the eval suite gets one case that produces such a body for the fixture repo. The work stops at opening the PR.

What could break: the test becomes a second template that drifts from `pr.md` (it greps each heading, it does not copy prose); evidence URLs break for forks or private repos (the table still carries the relative path); a large image slips past the cap (the test checks the rule text, `verify` checks each file's size).

## Problem

A PR body describes proof, not hope. Today it carries a shape sketch and a merge-danger line, but no plain-language what/why/could-break, no `ACCEPT` result, and no path from a claim to an artifact. `verify` captures screenshots and they never reach the PR, so a human must read the diff to judge the change.

## Outcome

A PR body written from the reference has this shape, and `sh tests/skills-test.sh` fails if a required heading is removed:

```markdown
## What
<what a user can now do, or what stopped happening, in plain language>

## Why
<the problem this solves, and the one fact that makes the approach right>

Issue: #<n>

## Could break
<the one place this can hurt: auth, data, API, UI, cost, consumers; and the rollback>

## ACCEPT
`<the spec's ACCEPT command>` -> exit <code>
<the key output lines, unchanged>

## Evidence
| Artifact | Path | Shows |
| --- | --- | --- |
| <screenshot, test output, curl body> | `docs/evidence/<slug>/<file>` | <the one fact it proves> |

![<the fact it proves>](https://raw.githubusercontent.com/<owner>/<repo>/<branch>/docs/evidence/<slug>/<file>)
```

## Decided

- Five fixed headings: `What`, `Why`, `Could break`, `ACCEPT`, `Evidence` (three prose sections plus two machine sections). The skills test greps each heading and the table header; prose stays in `pr.md` only.
- The issue is linked as `Issue: #<n>` under Why. Not `Closes #<n>`: this stack stops before merge, so closing belongs to the merge, not the PR.
- `ACCEPT` records the exact command, its exit code and the real output tail. A failed `ACCEPT` blocks the PR; no exception.
- Evidence table columns are `Artifact | Path | Shows`. Path is repo-relative under `docs/evidence/<slug>/`; Shows is one fact per row, so the reviewer knows why the file exists (P2 mitigation).
- Images and a short video are embedded with the raw file URL for the branch, never a relative path and never an upload: `https://raw.githubusercontent.com/<owner>/<repo>/<branch>/docs/evidence/<slug>/<file>`.
- 2 MB per evidence file. A larger artifact stays as the command and its output in the body instead of a file; evidence from outside `docs/evidence/<slug>/` is not attached.
- Evidence is captured from seeded or fake data. No secrets, tokens, emails or customer data on screen (P2). Review every file against its Shows row before attaching.
- The body is composed in a temp file outside the repo and passed with `--body-file`. No untracked body file is left behind; the eval case may save one only because the harness checks it.
- Headless mode prints the exact `git push` and `gh pr create` commands and stops. Approval is required before either.
- Stop at opening the PR: no CI fixing, no review-comment handling, no merge (D2).
- The new eval case is deterministic (file plus greps); model runs happen on demand, not in `verify.sh`.

## Non-goals

- Post-PR lifecycle: CI fixing, review comments, babysitting, merge.
- Video capture tooling. A short video is attached only if `verify` already produced one.
- Changing what `verify` captures; this spec only names where the artifacts go.
- PR templates or repository settings.

## Constraints

- One reference rewritten: `skills/loop/references/pr.md`, source line kept, loaded lazily from `loop`.
- `tests/skills-test.sh` stays POSIX `sh`, offline, no new dependency; the new block is one pass/fail line.
- No runtime names, no capture-tool names; the URL example is the only host-specific text.
- Issue #1 is the tracker; no new issues are created.

## Tasks

- [ ] Rewrite `skills/loop/references/pr.md` to the template above, keeping the source line and the before/after guidance as the Shows rows; add the five-section rules and the body prose.
- [ ] Add the `pr.md` check to `tests/skills-test.sh`: every heading, the `| Artifact | Path | Shows |` header, `docs/evidence/`, `2 MB`, the raw-URL host, `Issue: #`, and the stop-at-PR sentence. It fails when any one is deleted.
- [ ] Add eval case `t5-pr-proof` to `eval/cases.jsonl`: from `loop`, write the PR body for the fixture change to `pr-body.md`; check the five headings, the `| Artifact | Path | Shows |` row, `exit 0` from the fixture's `verify.sh`, and `Issue: #`.
- [ ] Confirm `skills/loop/SKILL.md` step 7 still names `references/pr.md` and no second PR body exists elsewhere; change nothing if it does.

## Verify

ACCEPT: sh -c 'for h in "What" "Why" "Could break" "ACCEPT" "Evidence"; do grep -qx "## $h" skills/loop/references/pr.md || exit 1; done; grep -qF "| Artifact | Path | Shows |" skills/loop/references/pr.md && grep -qF "docs/evidence/" skills/loop/references/pr.md && grep -qF "2 MB" skills/loop/references/pr.md && grep -qF "raw.githubusercontent.com" skills/loop/references/pr.md && grep -qF "Issue: #" skills/loop/references/pr.md && grep -qi "stop at" skills/loop/references/pr.md && sh tests/skills-test.sh'

Also: `sh tests/skills-test.sh` includes the new pr.md block; run it once after removing a heading to see it fail. On demand: `AGENT_CMD='<agent>' sh eval/run.sh --case t5-pr-proof`.

## Open questions

- (none)
