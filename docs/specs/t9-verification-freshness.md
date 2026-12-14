# Verification freshness

Status: ready
Tracker: issue #1, child #13

## Change brief

`docs/feature-map.md` gets a `synced-at: <sha>` line under the title and a `Paths` column naming the files each feature lives in. The map stops being a silent snapshot.

A POSIX script, shipped as `skills/create-verification-skill/references/check-feature-map.sh` and copied into a project's `scripts/check-feature-map.sh`, reads the marker and the Paths column, runs `git diff --name-only <sha> -- <paths>`, and prints `stale:` plus the changed files. It always exits 0: staleness is a warning.

`verify` runs the project check when the map exists and reports the warning without failing a rung. `create-verification-skill` gets a maintain mode that re-drives each stale row, updates Paths and evidence, and advances `synced-at`.

Could break: a malformed table or a missing or unknown sha must warn, never crash; a map without the script keeps an inline `git diff` fallback in `verify`; the skill budget and reference checks still gate `sh verify.sh`.

## Problem

The feature map drifts from the code it describes, and nothing notices. An agent then trusts a route, selector or evidence path that no longer exists.

## Outcome

After a mapped path changes, running the map check prints one `stale:` line per changed file and exits 0. `verify` reports that line as a warning and still completes. Running `create-verification-skill` in maintain mode refreshes the affected rows and advances `synced-at`, after which the check is silent.

## Decided

- The marker is `synced-at: <sha>` on its own line directly under the map title; the Paths column sits second in the table: `Feature | Paths | How a user reaches it | How to drive it | Evidence that proves it`.
- Paths are comma-separated repo-relative files or directories. `-` means no mapped path and is skipped. A feature keeps at least one real path where one exists.
- The canonical check is `skills/create-verification-skill/references/check-feature-map.sh`. Seeding copies it to the project's `scripts/check-feature-map.sh`; maintain mode calls that copy.
- The script exits 0 in every case. It prints `stale: <path>` for each changed mapped path, `warning: ...` for a missing map marker or unreadable sha, and nothing when fresh or when the map is absent.
- Detection is `git diff --name-only <sha> -- <paths>`, so uncommitted changes count. `synced-at` is `git rev-parse HEAD` at write time, not after the map commit.
- `verify` treats staleness as a warning, never a failed rung. If the map exists but no check script does, it runs the same `git diff` inline and warns.
- Maintain mode never deletes a path or row to silence the warning; a deliberately removed feature is confirmed with the user and recorded in the map's Gotchas.
- The proof is the deterministic `tests/feature-map-test.sh` wired into `verify.sh`. No model eval case is added; model evals run on demand, and this behavior is fully deterministic.

## Non-goals

- Failing `verify` or `sh verify.sh` on a stale map.
- Scheduled, hook-driven or CI-triggered freshness checks.
- Automatically re-driving or rewriting map rows.
- Adding `synced-at` to the other memory files; T12 owns `CONTEXT.md` and `EXEMPLARS.md`.
- Changing the eval harness or `eval/cases.jsonl`.

## Constraints

- POSIX `sh`, no network, no new dependency, offline in a temp repo.
- Skill body stays at or below 150 lines and the description at or below 35 words; no new skill.
- The reference script must be named in `skills/create-verification-skill/SKILL.md`, or the reference-reachability check fails.
- `sh verify.sh` stays green; the new test runs in it.
- Runtime-neutral wording: no runtime names, model ids or installed paths.

## Tasks

- [x] Add the format: `synced-at` and the `Paths` column in `skills/create-verification-skill/SKILL.md` section 3 and in `references/feature-map-example.md`; seeding writes the marker from `git rev-parse HEAD`. Check: both files contain `` `synced-at` `` and `| Paths |`, and the seed step names the marker command.
- [x] Add `skills/create-verification-skill/references/check-feature-map.sh`: read the map (default `docs/feature-map.md`, optional path argument), parse the marker and Paths column, warn on missing/unknown sha, print `stale:` lines, always exit 0. Check: `sh -n` passes and a manual fresh/stale run matches the contract.
- [x] Update `skills/verify/SKILL.md` to run the map check or the inline `git diff` fallback and to warn without failing, and replace section 5 of `create-verification-skill` with maintain mode: copy the script when seeding, re-drive each stale row, fix Paths/evidence, advance `synced-at`, rerun until silent. Check: `sh tests/skills-test.sh` passes and the two sections name the warning behavior.
- [x] Add `tests/feature-map-test.sh` and call it from `verify.sh`: in a temp git repo, prove fresh output is free of `stale`, a change to a mapped path prints `stale: <path>` and exits 0, an unmapped change stays silent, and a missing or unknown sha prints `warning:` and exits 0. Check: `sh tests/feature-map-test.sh` exits 0.
- [x] Update `README.md`: the state line shows the Paths/synced-at shape and the Gates paragraph lists the new test. Check: `grep -q 'synced-at' README.md` and the Gates paragraph names `tests/feature-map-test.sh`.

## Verify

ACCEPT: sh tests/feature-map-test.sh && sh tests/skills-test.sh
Also: `sh verify.sh` exits 0; in a scratch repo with a generated map, change one mapped file and confirm `scripts/check-feature-map.sh` prints `stale:` with exit 0.

## Open questions

- (none)
