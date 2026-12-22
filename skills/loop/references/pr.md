# PR body

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/engineering/pr/SKILL.md), MIT. The PR shape credits Dex Horthy / Humanlayer's `show-me` skill, as noted upstream. Changes: local verify gate, no runtime assumptions.

Run `verify` first. A PR body describes proof, not hope: a reviewer must be able to judge the change without reading the diff, and every claim must point at an artifact. Show the full `## Evidence` block before every commit. Compose the PR body from the spec while it still exists; if the PR body still needs spec content, keep the spec until after PR creation, then delete it.

Compose the body in a temp file outside the repo and pass it with `--body-file`. No untracked body file is left behind.

```markdown
## What
<what a user can now do, or what stopped happening, in plain language>

## Why
<the problem this solves, and the one fact that makes the approach right>

Issue: #<n>

Agent: <model name and harness, or unknown>

Cleanup: preauthorized (worktrees/branches, spec/log, evidence, scratch) | not preauthorized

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

When no permanent test cleared the repo's testing bar, write `Tests kept: none` and show the proof instead.

## What

Name the user-visible change, not the implementation. "Settings saves without a reload" beats "refactored the store". One short paragraph; no diff, no file list, no diagram as the answer.

## Why

State the problem and the one fact that makes this approach right. Link the issue as `Issue: #<n>` under Why. Not `Closes #<n>`: this stack stops before merge, so closing belongs to the merge, not the PR.

## Could break

Name the one place this can hurt: auth, data, API, UI, cost, consumers. Say what the rollback is. A change that can hurt nowhere says so in one line.

## ACCEPT

Record the exact spec `ACCEPT` command, its exit code and the real output tail, unchanged. Do not summarize the output and do not re-run a different command. A failed `ACCEPT` blocks the PR; no exception.

## Evidence

The table maps each claim to a file. `Path` is repo-relative under `docs/evidence/<slug>/`; `Shows` is one fact per row, so the reviewer knows why the file exists. `docs/evidence/<slug>/` is the committed exception to local-only loop docs: keep it on the branch so the raw URLs resolve in this PR, then delete it in the post-merge cleanup commit after the user reports the PR merged and cleanup consent exists.

Capture the artifact proof of behavior:

- before and after for anything visible; a screenshot is strongest for a visual change
- test output, console output or a `curl` body for behavior, with the command that produced it
- a short video only when `verify` already produced one

Embed images and the video with the branch's raw URL, never a relative path and never an upload. A fork or private repo can break the raw URL; the table's `Path` still resolves. Files are 2 MB or less each. A larger artifact stays in the body as the command and its output, and evidence from outside `docs/evidence/<slug>/` is not attached.

Capture evidence from seeded or fake data. No secrets, tokens, emails or customer data on screen. Review every file against its `Shows` row before attaching.

## Title and attribution

Titles usually become commit messages, so follow the repo's recent merged PR titles. Make the title one line that leads with why the change matters (for example `perf(server): cut websocket frame size by 70%`), not an implementation inventory. End the description with the model and harness that made the change: `Agent: <model name> in <harness>.` Use the harness name alone only when the model is not exposed, and write `Agent: unknown` when neither is known; never invent or substitute a model name.

## Opening it

Check for an existing open PR on the branch first: `gh pr list --state open --head <branch> --json number`. If one exists, edit its body from a temp file (`gh pr edit <n> --body-file <temp>`); do not open a duplicate. Preview the title, body, quoted text and attachments for secrets and private details.

Push the branch, then open a real PR with the temp file:

```sh
git push -u origin <branch>
gh pr create --title '<one line>' --body-file <temp>
```

If `gh pr create` fails because the GraphQL rate limit is used up, open it through REST instead: `gh api repos/<owner>/<repo>/pulls -f title=<title> -f head=<branch> -f base=<base> -F body=@<temp>`. Edit through `gh api -X PATCH repos/<owner>/<repo>/pulls/<n> -F body=@<temp>`.

Headless, print the exact `git push` and `gh pr create` commands and stop. The normal profile asks before either; an auto/yolo profile allows the task-safe branch push and PR creation. Stop at opening the PR unless the user asked to land it: post-PR watching/fixes and an explicitly granted merge belong to `ship`.

## Rules

- Do not paste the diff as the body; show the change in plain language.
- Record the cleanup consent line from the spec in the PR body.
- Do not claim a check passed that did not run.
- Do not include secrets, tokens or personal data.
- Check for an existing PR before creating one; never open a duplicate.
- Use `Agent: <model> in <harness>` or `Agent: unknown`; never invent a model name.
- One PR, one concern. If the diff mixes concerns, propose a split first.
