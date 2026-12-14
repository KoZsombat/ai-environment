# PR body

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/pr/SKILL.md), MIT. The PR shape credits Dex Horthy / Humanlayer's `show-me` skill, as noted upstream. Changes: local verify gate, no runtime assumptions.

Run `verify` first. A PR body describes proof, not hope: a reviewer must be able to judge the change without reading the diff, and every claim must point at an artifact.

Compose the body in a temp file outside the repo and pass it with `--body-file`. No untracked body file is left behind.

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

## What

Name the user-visible change, not the implementation. "Settings saves without a reload" beats "refactored the store". One short paragraph; no diff, no file list, no diagram as the answer.

## Why

State the problem and the one fact that makes this approach right. Link the issue as `Issue: #<n>` under Why. Not `Closes #<n>`: this stack stops before merge, so closing belongs to the merge, not the PR.

## Could break

Name the one place this can hurt: auth, data, API, UI, cost, consumers. Say what the rollback is. A change that can hurt nowhere says so in one line.

## ACCEPT

Record the exact spec `ACCEPT` command, its exit code and the real output tail, unchanged. Do not summarize the output and do not re-run a different command. A failed `ACCEPT` blocks the PR; no exception.

## Evidence

The table maps each claim to a file. `Path` is repo-relative under `docs/evidence/<slug>/`; `Shows` is one fact per row, so the reviewer knows why the file exists.

Capture the artifact proof of behavior:

- before and after for anything visible; a screenshot is strongest for a visual change
- test output, console output or a `curl` body for behavior, with the command that produced it
- a short video only when `verify` already produced one

Embed images and the video with the branch's raw URL, never a relative path and never an upload. A fork or private repo can break the raw URL; the table's `Path` still resolves. Files are 2 MB or less each. A larger artifact stays in the body as the command and its output, and evidence from outside `docs/evidence/<slug>/` is not attached.

Capture evidence from seeded or fake data. No secrets, tokens, emails or customer data on screen. Review every file against its `Shows` row before attaching.

## Opening it

Push the branch, then open the PR with the temp file:

```sh
git push -u origin <branch>
gh pr create --title '<one line>' --body-file <temp>
```

Headless, print the exact `git push` and `gh pr create` commands and stop. Approval is required before either. Stop at opening the PR: no CI fixing, no review-comment handling, no merge.

## Rules

- Do not paste the diff as the body; show the change in plain language.
- Do not claim a check passed that did not run.
- Do not include secrets, tokens or personal data.
- One PR, one concern. If the diff mixes concerns, propose a split first.
