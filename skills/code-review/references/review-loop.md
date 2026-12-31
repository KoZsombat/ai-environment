# Review loop

A bounded re-review loop after findings are fixed. Use it with the review panel in [../SKILL.md](../SKILL.md); the panel supplies the reviewer families and cost reporting, this file supplies the round budget and stop rules.

## Budget

- Default: 2 rounds total (round 1 is the full review, round 2 checks the fixes).
- Extend to 3 only for security, auth, permissions, data loss or concurrency while a blocker or `should` stays open with evidence, or when the user asks.
- One reviewer per family, same panel rules. Never let a reviewer start subagents or reviewers.
- Stop early when a round has only nits, or when your changes are only docs, comments, formatting or deleting redundant tests.

## Round 1

Send each reviewer the fixed point, base diff command, spec intent, out-of-scope, the checks already run and the PR-size gate result (`pr_size.py`: changed lines against 1,000 with docs, migrations, lockfiles, generated files and binaries excluded, split options or documented `size:exception`). Ask for findings in this shape:

```text
VERDICT: APPROVE or CHANGES
S1 [blocker|should|nit] <file>:<line> <issue>. Fix: <suggestion>
```

- `blocker`: the intended behavior is wrong.
- `should`: a real bug callers will hit inside the intent.
- `nit`: everything else; name it only if it hides a bug.
- Skip style unless it hides a bug. Ask for a test only when you name the realistic regression and why existing checks miss it.
- Over 1,000 changed lines without a documented `size:exception` reason blocks approval; report 2–3 concrete split options (path slices, commit slices or stacked PRs).

## Answer findings

Verify every finding and its severity against the code; another path, a rare case, a small cost or a bare "add a test" ask is a nit whatever label came with it.

- **Agree:** make the smallest fix, preferring deletion or narrowing over new helpers, caches or options; prove the fix. Keep a permanent test only when it clears the repo's testing bar; delete throwaway repro tests after proof.
- **Disagree:** reply with concrete evidence (`file:line`, test output or a repro).
- **Nit or out of scope:** decline in one line and list it as a follow-up.
- Re-run checks and re-run the PR-size gate. If review changes push the diff over 1,000 changed lines without a documented `size:exception` reason, stop and ask the user; report 2–3 concrete split options instead of approving.

## Round 2+

Start another round only if a blocker or `should` remains open, behavior code changed after the last review, or the approval does not cover the current diff. Send a fresh briefing with the original scope, a ledger (`fixed:`, `disagree:`, `declined:` with evidence), the same base diff and the diff since the last round. Ask reviewers to check open findings and changed code only; mark each old id `resolved` or `still open: <reason>`.

## Finish

- **Approved:** no blocker or `should` open on the current diff, the diff is at or under 1,000 changed lines or carries a documented `size:exception` reason, and the reviewers approve.
- **Stuck or out of rounds:** summarize both sides in two or three lines each and let the user decide. Hitting the round limit is not approval.
- Do not push during a round; push only after approval if asked. If the PR is open, add the review result above the attribution line, never as a separate comment.

```text
## Review loop  rounds N, model/family per logic
| Round | Reviewer | Findings | Accepted | Declined | Checks |
| --- | --- | --- | --- | --- | --- |
## PR size      N changed lines (limit 1000), split options or size:exception
## Verdict      approved / stuck / out of rounds
```
