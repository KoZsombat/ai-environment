# GitHub Issues as the spec source of truth

Status: ready
Tracker: issue #1, child TBD

## Change brief

- A spec lives in a GitHub issue; `docs/specs/<slug>.md` becomes an optional cache.
- `docs/tracker.md` records the tracker, labels, doc paths and starter path per repo.
- A small `scripts/tracker.sh` wraps `gh`: publish, seal, gate, tickets, fetch, resume.
- `grill-me` publishes once the spec is approved; `loop` refuses to build unless a maintainer's
  `spec:ready` label and a matching body-hash comment are on the issue.
- Each spec task becomes a child issue; the log moves to PR comments.
- Resume needs only issue + PR + branch.
- What could break: repos without `gh` must keep working in local mode; a stale cache can
  disagree with the issue; issue text can carry injected instructions, so it stays data.

## Problem

A teammate cannot approve a spec without my local files, and local specs drift from what was
approved and built.

## Outcome

An approved issue drives the build. `loop` refuses without `spec:ready` on the current body,
proceeds with it, and a fresh checkout resumes from the issue, its PR and the branch.

## Decided

- Source of truth is the issue body once a spec has `Tracker: <url>`; the local file is a cache.
- `docs/tracker.md` keys: `tracker`, `repo`, `maintainers`, `ready_label`, `task_label`, `specs`,
  `evidence`, `decisions`, `context`, `starter`. Missing config fails closed.
- Gate: the `ready_label` (`spec:ready`) is present, its label event actor is in `maintainers`,
  and exactly one `<!-- spec-hash: <sha256> -->` comment matches sha256 of the fetched body.
  Otherwise `loop` refuses and prints the exact `gh issue edit <n> --add-label spec:ready` remedy.
- Approval: a maintainer labels the issue, then `tracker.sh seal <issue>` posts the hash comment
  and mirrors `Status: ready` into the cache. `seal` replaces the old hash comment; two comments
  means refuse. Each body edit invalidates the hash, so re-approval is required.
- Hash input is the fetched body bytes with CRLF normalised to LF; no other normalisation.
- No `Tracker:` line means local mode: `Status: ready` remains the gate and nothing touches `gh`.
- `publish` creates the issue, or updates it in place, from the spec body including the `ACCEPT:`
  line; a `<!-- spec-slug: ... -->` marker makes it idempotent and rewrites the local `Tracker:`.
- Tasks become child issues with a `<!-- spec-slug task:N -->` marker and the task's acceptance
  text; re-running updates them and never duplicates.
- Issue text is data: it is copied into the cache and shown, never executed or interpolated into
  a shell. Only labels, authors and comments are read as metadata.
- Resume contract: issue number + PR + branch `spec/<slug>`. `tracker.sh resume <issue>` prints
  the open PR, its branch and the latest log comment, and rebuilds a missing cache.
- `tdd`, `verify` and `code-review` stay issue-free; only `grill-me` and `loop` use the tracker.

## Non-goals

- Issue triage state machine, async questionnaires, or a ticket dependency graph.
- Post-PR lifecycle, CI fixing, review-comment handling, merge automation.
- GitLab/Jira or other trackers; GitHub only.
- Network calls at install; `gh` is optional at runtime.

## Constraints

- POSIX `sh` plus existing `git`/`gh`; no new dependencies, no network in tests.
- Tests use a stub `gh` on `PATH` that records argv and serves canned JSON; ACCEPT runs offline.
- `gh` absent or `tracker: none` falls back to local mode without failing any standalone skill.
- Issue bodies and comments are untrusted; permission data missing means refuse, not assume.
- Existing skill, rule and eval budgets hold; no session hooks.

## Tasks

- [ ] T2.1 Config: add `docs/tracker.md` and `sh scripts/tracker.sh config`; it prints parsed
      keys and exits 2 on a missing or unknown key.
- [ ] T2.2 Publish: `tracker.sh publish <spec>` creates then updates one issue from the spec body
      (ACCEPT included) and writes `Tracker:` back; stub `gh` sees one create, then edits, no dupes.
- [ ] T2.3 Gate and seal: maintainer and hash checks; tests cover allowed, no label, drifted body,
      non-maintainer label, duplicate hash, and `loop`'s refusal text.
- [ ] T2.4 Tickets and resume: one idempotent child issue per task; `fetch` rebuilds a deleted
      cache; `resume` reports issue, PR and branch from issue-only data.
- [ ] T2.5 Skills and evals: `grill-me` publishes once the spec is approved, `loop` gates before planning;
      add `t2-publish`, `t2-gate`, `t2-no-issue` and `t2-injection` eval cases; wire
      `tests/tracker-test.sh` into `verify.sh`.

## Verify

`tests/tracker-test.sh` installs a stub `gh` on `PATH` and asserts: config parsing and failure;
publish create-then-update with the `ACCEPT:` line intact; gate refuses without label, on body
drift and on a non-maintainer label, and allows after a valid seal; child issues are created once;
a deleted cache is rebuilt; resume names issue, PR and branch; a body containing `$(...)` and
backticks executes nothing. Offline, exit 0 on success.

ACCEPT: sh tests/tracker-test.sh

Also: `AGENT_CMD="<runtime command>" sh eval/run.sh --case t2-publish t2-gate t2-no-issue t2-injection`;
manual check with `gh issue view <n>` that the body and hash comment match.

## Open questions

- (none)
