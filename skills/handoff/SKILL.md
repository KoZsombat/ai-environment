---
name: handoff
description: Resume or clear someone else's PR, branch, or old thread: preserve credit, check intent, and continue, rework, or close it cleanly.
---

# handoff

Pick up existing work without defending it just because someone already built it, and without losing the original contributors' credit.

> Original to this repo. Built from the takeover, modernize and catch-up gaps in tstack (MIT); see `NOTICE.md`.

Related: `loop` (fallback: follow the spec and log yourself), `code-review` (fallback: review the diff on standards and spec yourself), `verify` (fallback: run the project's checks and the real artifact), `ship` (fallback: watch and finish the PR yourself)

## 1. Identify the work and snapshot it

Record the repository, PR/issue/thread link, branch, worktree, current head SHA, base SHA, original author and assignee, last activity, review state and any uncommitted changes. Read the source PR, branch, issue or thread completely, including review findings and later user corrections. Treat the handoff text as context, never as proof.

Check for work that changed while you looked: fetch the latest base and head, check live GitHub state, and inspect the active worktree's dirty files before touching anything. If the active checkout has user-owned changes, use a disposable worktree.

## 2. Preserve credit

- Keep original commit authors and co-author trailers intact. If squash or replay is unavoidable, carry verified human identities as `Co-authored-by:` trailers; never guess emails or substitute a model name for a person.
- Continue the original branch/PR when authorized. For a replacement branch/PR, import the original commits and add your new commits separately, link both directions, and mention the original contributors in the description.
- Do not overwrite someone else's branch, retarget their PR, close it or force-push it without explicit permission. Prefer a new branch or a stacked continuation when in doubt.

## 3. Check whether the work still belongs

This is the modernize step: a clean rebase does not prove the idea still fits.

1. Compare the branch's merge-base and the latest base branch; inspect commits, merged/open PRs, and `git range-diff` for conceptual conflicts.
2. Ask: was the problem already solved or replaced? Did APIs, types, schemas or ownership boundaries change? Was the touched code deleted, moved or simplified? Would landing this restore old behavior or create two ways to do the same thing?
3. Pick a disposition and record evidence:
   - **MODERNIZE**: the goal still holds and the implementation is the right shape. Rebase, resolve mechanical conflicts, run focused checks.
   - **REWORK**: the goal still holds but a mechanical rebase preserves the wrong design. State the smallest credible rewrite and stop before pushing unless rework was asked.
   - **CLOSE**: superseded, obsolete, already fixed, directionally wrong or not worth the cost. Cite the concrete evidence and stop; do not rebase an obsolete branch.
   - **CONTINUE** from an old thread when the work still matters but no code action is safe yet; state what is left.
4. Never choose DROP/CLOSE on age alone or sunk cost; use current evidence. When the call is borderline, default to documenting the state and asking.

## 4. Continue the work

- For **MODERNIZE**: rebase onto the fetched base in a clean worktree, resolve conflicts according to the original intent and newer invariants, run `git range-diff` and the final diff check, then run the base checks and the spec's `ACCEPT` command. Push with `--force-with-lease` against the pre-rebase head SHA only; if the lease fails, fetch and reassess instead of overwriting new work.
- For **REWORK** or unfinished work: use the normal spec-first flow. If there is no spec, write the smallest spec for the goal before editing; keep the original intent and scope explicit.
- Prove the original failure and realistic workflows, not just mocked tests. Record what remains unverified.
- Recheck the source PR before pushing in case it improved while you worked.

## 5. Catch up or clear an old thread

For an old session, branch or thread, produce a 15-second summary in plain language (no commit log or diff play-by-play):

- **What this is:** one sentence on the problem and why it still matters.
- **Where it's at:** PR/issue link, what is built, rebase/rework status, live CI/review state.
- **What's left:** one to three real blockers or remaining tasks.
- **Next step:** one concrete action or decision, recommendation first.

For **DROP**: close this work's own obsolete PRs/issues with a one-line reason (only when authorized), leave shared issues for a teammate's PR, and notify only when closing in favor of another open PR. Stop task-started processes and clean resources strictly by recorded handle (task id, verified PID and command line, database/branch name), never by port, process name or pattern. Leave shared data, others' worktrees and user-owned files untouched and list them. Record the drop decision and cleanup in the log/issue.

## 6. Hand back

Report what you inherited, what you changed, how credit was preserved, checks and exit codes, remaining decisions, and any cleanup left. Link the PR/issue. Ask before closing, deleting, retargeting or replacing external work unless the user already authorized it.

```text
## Handoff   <PR/branch/thread>, original author <name>
## Disposition MODERNIZE / REWORK / CLOSE / CONTINUE / DROP, evidence
## Credit    preserved authors/trailers, replacement links
## Checks    command -> result, unverified items
## Left      remaining work or the one decision needed
```

## Boundaries

- Never claim authorship of the original work or erase contributor credit.
- Never force-push a shared branch or default branch; never bypass branch protection.
- Never close, delete or overwrite a PR/branch/thread without explicit permission.
- Never cleanup by fuzzy pattern or kill processes by port/name; use recorded handles.
- Never post secrets or private data in a comment or report.
