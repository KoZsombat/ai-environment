---
name: ship
description: Watch an open PR through CI and review, fix real findings, merge only when the user explicitly granted landing.
---

# ship

Take one verified PR from opening to ready for the human, or to merged only when the user explicitly asked to merge or ship it. The skill grants no permissions: the normal profile asks before pushing or opening a PR, an auto/yolo profile allows task-safe branch pushes and PR actions, and a merge always needs the user's explicit request.

> Original to this repo. Built from the post-PR gaps in tstack (MIT); see `NOTICE.md`.

Related: `loop` (fallback: follow the spec and log yourself), `verify` (fallback: run the project's checks and the real artifact), `code-review` (fallback: run the review pass yourself)

## Modes

- **ready** (default): fix real findings, keep the branch current, then stop with the PR open, unmerged and gated. Never enable auto-merge or merge in this mode.
- **merge**: only when the user explicitly says "merge", "full send" or names a merge. Use the merge gate below; never use `--admin`, bypass branch protection or enable auto-merge.

## Procedure

1. **Snapshot the PR.** Record number, URL, author, head SHA, base branch, title/body, checks, review decision, mergeability and the last pushed time. Record the plan's preview contract (preview command or URL, CI preview job, `docs/evidence/<slug>/`, or `none` with the reason). Put the PR link, head SHA and mode in the spec log's `## Resume` block when the spec exists.
2. **Watch one state at a time.** Use the status helper from this skill's directory:

   ```sh
   python3 scripts/pr_state.py <pr>
   python3 scripts/pr_state.py --since <last-push-ISO> <pr>
   python3 scripts/pr_state.py --wait 600 --interval 15 <pr>
   ```

   Never write a `sleep` loop or busy-poll; one watcher per PR. Exit 0 means the gate is ready, 3 means pending (wait or rerun after the timer), 2 means a hold: inspect the printed blockers. If `gh` GraphQL is rate-limited, read the PR with `gh api repos/<owner>/<repo>/pulls/<n>` and checks with `gh api repos/<owner>/<repo>/commits/<sha>/check-runs`.
3. **Act only on current findings.** Ignore stale comments or review threads from before the current head (use `--since` with the last-push time). Verify every bot finding against the code before changing anything; CodeRabbit is advisory, so fix real bugs it catches but never wait for it or hold a merge on it. If the repo has `.macroscope/check-run-agents/*.md`, read those rules before answering a Macroscope finding. Separate real failures from infrastructure flakes: rerun a suspected flake once, record both results, and stop if the same failure repeats.
4. **Keep the change small.** Fix one real finding at a time on the same branch. Run the smallest check first, then the spec's `ACCEPT` command and the project's verification. Add a permanent test only when it clears the repo's testing bar; prefer deleting or narrowing code over adding helpers, guards or extra compatibility. Decline nits, style-only bot asks and unneeded tests with a written reason. If review fixes start growing the PR meaningfully, stop immediately and check with the user.
5. **Push and re-check.** Commit the fix, verify, push the branch, then rerun the state helper. Use `--force-with-lease` against the recorded remote head only on this task's branch after a rebase; never force-push a shared or default branch. After a behavior-changing fix, rerun the review loop from the code-review review-loop reference before merging.
6. **Handle base drift.** Run `git fetch` and compare the PR's base and merge-base. Rebase onto the fetched base when the state is `BEHIND`/`DIRTY` or when new base commits touch the same files; resolve only mechanical conflicts. If a conflict reveals a product or architecture disagreement, stop and ask. Re-verify and push with `--force-with-lease` tied to the pre-rebase head SHA.
7. **Keep comments honest.** When replying on the PR, use the attribution and secret-preview rules from this repo's PR/contribution guidance. Lead with the conclusion, cite the commit SHA and the check result, and reply once per finding. Resolve a review thread only after the fix is pushed and green; never post a "fixed" comment before the commit exists.
8. **Check the PR preview.** When the plan configures a preview, deploy or confirm the PR preview through its CI preview job on the latest head, then capture screenshots and logs against the preview URL and keep them under `docs/evidence/<slug>/`. Deploying is an externally visible action: ask first in the normal profile. When the plan records `none`, say no preview is configured and do not pretend it was checked. Ready mode still stops here; never merge.
9. **Stop or merge.** In `ready` mode report the gate and stop; if the user pushes back or asks for changes, mark the PR draft with a `WIP:` title, confirm auto-merge is off, and keep it that way until resolved and green. In `merge` mode, merge only when every merge-gate item is true on the latest head; otherwise report the blocker.

## Merge gate

All of these must be true on the latest commit:

- Proof covers every change in the diff; the spec `ACCEPT` and project checks are green.
- Preview: when the plan configures a preview, the PR preview is deployed or confirmed on the latest head, screenshots and logs were captured against the preview URL, and the evidence path under `docs/evidence/<slug>/` is attached; when the plan records `none`, state that no preview was checked and never claim it was.
- Required checks pass; review bots finished and every real finding is fixed or dismissed with a reason; ignore bot "needs human review" stamps only when the proof is current.
- No human review still requests changes; required human approvals are present.
- The PR is open, not draft, not `WIP:`, mergeable, up to date with the base branch, and not waiting on a merge queue/hook you did not check.
- The change is still inside the approved spec; no `one-way` product decision was added silently.

Merge with the repository's normal method (check allowed methods and recent merged PRs), never `--admin`. If a merge queue is configured, wait until GitHub reports the PR merged.

## Stop conditions and output

Stop and ask the user when the goal is ambiguous, the change cannot be proved, a merge gate item cannot pass, the PR looks obsolete, or the next step leaves the task (data deletion, production changes, closing/replacing a PR). Do not post filler "still waiting" messages: end the turn silently while a watch runs, and report only on a state change or blocker.

```text
## PR        #<n>, <open/draft/open mode ready|merge>
## Head      <sha> base <branch>
## Checks    <state helper exit>, failing/pending/current findings
## Findings  fixed <n>, declined <n> (reasons), open <n>
## Gate      ready / pending / hold, blockers
## Preview   <preview URL and evidence path> | none — not configured, not checked
## Facts     proof run or unverified items; checks not run
## Next      report ready, wait, or the one question blocking merge
```

## Boundaries

- Never merge without the user's explicit request; ready mode never merges.
- Never pass `--admin`, bypass branch protection, force-push shared history or push the default branch.
- Never ignore a required failing check or claim a check passed that did not run.
- Never post secrets, private data or customer data in a comment, PR body or attachment.
- Never expand the PR for bot nits, extra tests or refactors that the spec did not ask for.
