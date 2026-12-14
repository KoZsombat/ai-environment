# T0: Eval harness for multi-turn cases and stubbed tools

Status: ready
Tracker: issue #1, child TBD

## Change brief

`eval/run.py` learns to run a case as a sequence, without changing the e1–e4 task text.
- `turns` holds scripted follow-up prompts; each runs another agent invocation in the same repo.
- An optional per-case `fixture` directory overlays `eval/fixture` before the baseline commit.
- `eval/bin/gh` is a logging stub; the runner puts `eval/bin` first on `PATH` and sets `EVAL_TOOL_LOG`.
- Each case writes `eval/.artifacts/<id>.md` with prompts, outputs, tool calls, checks and verdict.
- A turn or case `forbid` command must exit non-zero; it catches writes that happened too early.
- e5 becomes questions-first: answers arrive in a turn, the spec only after confirmation.
- `eval/selftest.sh` proves green and red with the fake agent, including the early-writer regression.

What could break: fixture path resolution, transcript growth, and a stub that hides a missing real tool. No case may require network.

## Problem

`eval/run.py` starts one agent turn and runs one check. It cannot test a skill whose first turn asks questions, cannot stub `gh`, cannot prove that an agent refrained from writing, and keeps no transcript as evidence. e5 currently passes when a spec is written immediately, so it does not test the questions-first grill-me.

## Outcome

An offline `sh eval/selftest.sh` exits 0 only when all of these hold:
- e5 runs two scripted turns; turn 1 forbids the spec file, turn 2 writes it, and the final check passes.
- e5's transcript contains both turns and its per-case fixture marker (`docs/CONTEXT.md`).
- the `gh` stub call log contains the expected call.
- the no-op agent fails e1, and an early-writing agent fails e5 on the turn-1 forbid.

## Decided

- A `turns` entry is a string or a `{prompt, forbid}` object; it runs after the previous output, in the same repo, with the prompt sent verbatim.
- `forbid` commands run after the turn that declares them and again after the case; exit 0 means failure.
- `fixture` is relative to `eval/` and is copied over `eval/fixture` before `git init`; no fixture means base only.
- `eval/bin/gh` appends one shell-quoted argv line per call to `EVAL_TOOL_LOG`, then exits 0 with canned text.
- The transcript is `eval/.artifacts/<id>.md`, ignored by git, and overwritten per run.
- The first section of e5's spec is `## Change brief`; `Status: ready` and `notes.py` edits are forbidden.
- Selftest fake-agent behavior is environment-driven; no model and no network.

## Non-goals

- Real GitHub API calls, issue creation, labels or prompt-injection checks (T2).
- Parallel cases, retries, flake detection, benchmark numbers or routing evals.
- A general-purpose agent simulator or a shell command sandbox.

## Constraints

- Python 3 standard library only; no new dependency.
- e1–e4 keep their task and check text; the existing green and red paths keep working.
- Every child runs on the per-case temp repo with `GIT_*` stripped.
- Offline: no network, no real `gh`, no model call.
- No secrets in transcripts; `eval/.artifacts/` is not committed.
- The whole spec stays at or below 120 lines.

## Tasks

- [ ] Teach `run_case` to run `turns` sequentially in the same repo. The first prompt keeps the skill envelope; follow-ups are verbatim. Evidence: e5 runs two turns and its transcript has `## turn 1`.
- [ ] Add `eval/bin/gh`, prepend it to `PATH`, set `EVAL_TOOL_LOG`, and copy the log into the transcript. Evidence: selftest finds `gh issue list` in the rendered log.
- [ ] Add turn/case `forbid` commands and the `fixture` overlay; a forbidden success fails the case. Evidence: the early-writer e5 fails on the turn-1 forbid.
- [ ] Rework e5 and the fake-agent for questions-first: ask, answer, confirm, then write a draft with `## Change brief` first and one `ACCEPT:` line. Evidence: the two turns and the final check pass.
- [ ] Keep `eval/selftest.sh` as the proof: green e5, red e1, red early-writer e5, plus assertions on the transcript, tool log and fixture marker.

## Verify

ACCEPT: sh eval/selftest.sh
Also: `sh eval/run.sh --list` lists five cases; `git status --short` stays clean because artifacts are ignored.
Manual: read `eval/.artifacts/e5.md` and confirm both turns, the gh call and the verdict.

## Open questions

- (none)
