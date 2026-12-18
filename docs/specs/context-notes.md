# Context notes without the whole transcript

Status: done
Tracker: none

## Change brief
- Problem: sessions carry the whole transcript, so earlier prompts and tool results pile up.
- Current behavior: the agent sees the full history.
- Proposed approach: turn on omp's persistent notes-backed context in the launchers (no cap, notes updated after each result).
- What could break: notes mode is experimental and depends on the agent refreshing the note (raw history stays searchable).

## Problem
omp sessions keep earlier prompts and tool results in the model context until compaction, so old turns crowd out current work. The kit should default to the main context plus a short refreshed note of earlier prompts and results, without a hard percentage or token cap.

## Outcome
- Both omp launchers (`omp-normal`, `omp-auto`, and their `.cmd` twins) load `extras/omp/profiles/context.yml`, which sets `compaction.experimentalContextManagement: true` and sets no `thresholdPercent` or `thresholdTokens`.
- `rules/global.md` tells the agent to refresh the host's persistent context note after each result and not carry the whole transcript.
- `extras/README.md` documents the context overlay and what it keeps in context.
- install/uninstall copies and removes `context.yml` with the other profiles.
- `sh tests/context-notes-test.sh` passes; `sh verify.sh` stays green.

## Decided
- Use omp's notes-backed experimental context management rather than a summary-only or portable-only mechanism (user answer).
- No threshold cap: leave the host's default compaction threshold (user correction).
- Ship the overlay in the shared `extras/omp/profiles/` set and pass it from both launchers, so most installs get it without editing global config.
- Keep note upkeep in one portable `rules/global.md` line with no runtime or tool names; the host's experimental tools carry the note itself.
- Exemplar: omp profile -> `extras/omp/profiles/auto.yml`; launchers -> `extras/omp/bin/omp-auto`.

## Non-goals
- No percentage or token threshold cap.
- No change to omp's session journal retention on disk, host internals or a new hook.
- No runtime or tool names in the portable rule.

## Constraints
- Plain Markdown and POSIX sh; no network in tests.
- `rules/global.md` stays at or under 20 lines.
- Existing `auto.yml`, guard policy and install/uninstall behavior stay unchanged.
- `sh verify.sh` remains the gate.

## Vocabulary
- context note - the short session note the agent refreshes with what was asked, what changed and the check result; the host's notes-backed mode carries it in context instead of the whole transcript.

## Tasks
- [x] Add `extras/omp/profiles/context.yml` with `compaction.experimentalContextManagement: true` and no cap keys; pass it via `--config` in both launchers and their `.cmd` files; document it in `extras/README.md`.
- [x] Add the portable note-refresh rule to `rules/global.md` (<=20 lines).
- [x] Add `tests/context-notes-test.sh` and register it in `verify.sh`; extend install checks for `context.yml`.
- [x] Record the term and decision in `docs/CONTEXT.md` and `docs/decisions.md`, then run the ACCEPT and `sh verify.sh`.

## Verify
ACCEPT: sh tests/context-notes-test.sh
Also: sh verify.sh

## Open questions
- (none)
