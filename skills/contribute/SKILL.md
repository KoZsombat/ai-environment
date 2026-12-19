---
name: contribute
description: Contribute a fix or feature to an external repo as a PR that follows its own conventions and post-green gates. Use for open-source pull requests.
---

# contribute

Take one issue in someone else's repo to a PR that uses the repo's own conventions and evidence, without imposing this kit's configs.

> Original to this repo. Built from the external-PR gaps in the beta plan; see `NOTICE.md`.

Related: `loop` (fallback: run the tasks one at a time with checks and evidence), `research` (fallback: read the primary docs and record the URL and date)

## Procedure

1. **Read the repo, not your habits.** Read `CONTRIBUTING`, the PR template, `CODE_OF_CONDUCT`, CI config, and the last 20 commit subjects. Infer the commit/PR style from history; never force local labels or templates.
2. **Pick and confirm one small issue.** The user names the repo and issue; restate the smallest accepted change. Do not expand scope or refactor drive-by code.
3. **Baseline first.** Run the repo's own test/lint/build command on a clean checkout and record its result. A red baseline is reported before any edit.
4. **Minimal change.** Keep the diff inside the issue. Follow the closest existing file and add the tests the maintainers expect. Never add this kit's docs, scripts or configs to their repo.
5. **Prove it.** Run the repo's checks, capture the real artifact and list each command with exit code in the PR body. Link one evidence artifact per claim.
6. **Open in their format.** Check for an existing open PR on the branch first. Push a feature branch (the normal profile asks the human; auto/yolo allows a task-safe branch push and PR), use a one-line why-first title matching their recent merged titles, and the repo's template or a problem-first description, not this kit's PR reference. Include model attribution (`Agent: <model> in <harness>` or `Agent: unknown`) and a verification note (`Tests kept: none` is fine when no permanent test clears their bar). If `gh pr create` hits a GraphQL rate limit, fall back to the REST `gh api repos/<owner>/<repo>/pulls` call.
7. **Respond without scope creep.** Fix CI failures and reviewer comments on the same branch; re-run the checks and report what changed. Prefix every agent-authored PR or review comment with the attribution note (`> [!NOTE]` then `> Agent reply: <model or harness> on behalf of <user login>`), lead with the conclusion, cite the commit SHA and check result, and preview for secrets before posting. Reply once per finding and resolve a thread only after the fix is pushed and green. Do not force-push shared branches or rewrite history.

## Boundaries

- Never write secrets or private data into a PR.
- Never open a PR from an unverified or failing branch.
- Never claim checks passed that did not run; state `not run` with the reason.
- Stop and ask when the maintainer's request is unclear or grows beyond the issue.
