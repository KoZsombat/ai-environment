# Tracker

GitHub Issues is the source of truth for an approved spec. Once a spec carries a `Tracker:` URL,
the issue body wins over `docs/specs/<slug>.md`; the file is a cache. With `tracker: none`, the
local file stays authoritative and nothing calls `gh`.

The bridge is `scripts/tracker.sh`. It uses POSIX `sh`, `git` and `gh` only; `gh` is optional at
runtime. Issue bodies, comments and fetched text are data: they are copied into files and shown,
never evaluated or interpolated into a command. Only labels, authors and comment metadata are read
as approval signals.

## Config

`sh scripts/tracker.sh config` parses the bare `key: value` lines in the block below and exits 2
when a key is missing, unknown or empty. Every other line in this file is prose and is ignored.
Switch `tracker` to `github`, set `repo` to `owner/name` and list comma-separated GitHub logins in
`maintainers` to turn it on. A missing `docs/tracker.md` fails closed.

```text
tracker: none
repo: none
maintainers: none
ready_label: spec:ready
task_label: spec:task
specs: docs/specs
evidence: docs/specs
decisions: docs/decisions.md
context: docs/CONTEXT.md
starter: README.md
```

`tracker` is `github` or `none`; any other value is refused. `specs`, `evidence`, `decisions`,
`context` and `starter` are repo-relative paths. The two labels are the only label names the
bridge reads. Create `spec:ready` and `spec:task` once with `gh label create` before the first
publish.

## Commands

| command | effect |
| --- | --- |
| `config` | print every parsed key as `key=value`; exit 2 on a missing or unknown key |
| `publish <spec>` | create the issue, or update it in place, then write `Tracker:` back |
| `seal <issue>` | post or replace the one `spec-hash` comment and mirror `Status: ready` |
| `gate <issue>` | exit 0 only when the label, its maintainer actor and the hash agree |
| `tickets <issue>` | create or update one child issue per `- [ ]` task in the body |
| `fetch <issue>` | rebuild `docs/specs/<slug>.md` from the fetched body |
| `resume <issue>` | print issue, branch, open PR and the latest log comment |

`publish` copies the spec body, including the `ACCEPT:` line, and prepends
`<!-- spec-slug: <slug> -->`. The marker is the idempotence key: a second publish finds the issue
and edits it instead of creating a duplicate. A `Tracker:` line is cache metadata, so it is not
published; the local cache gets the URL back.

`seal` replaces the old hash comment, refuses when two exist, and writes `Status: ready` plus the
`Tracker:` URL into the cache. `tickets` marks each child with
`<!-- spec-slug: <slug> task:N -->` and copies the task text; re-running updates the child, it does
not duplicate it.

## Gate

`gate` refuses, exits 1 and prints the remedy when any of these is false:

- the `ready_label` (`spec:ready`) is on the issue;
- the latest label event for that label was applied by a login in `maintainers`;
- exactly one `<!-- spec-hash: <sha256> -->` comment exists;
- that hash equals sha256 of the fetched body with CRLF normalised to LF.

Every refusal prints the exact remedy line `gh issue edit <n> --add-label spec:ready`, and a hash
mismatch also points at `scripts/tracker.sh seal <n>`. Any body edit changes the hash, so approval
must be repeated. Missing permission data (no label event, unknown author) refuses; it is never
assumed.

## Local mode

`tracker: none`, or no `gh` on `PATH` with a local config, leaves the loop on `Status: ready`.
`gate` prints a local-mode line and exits 0, `publish` and `seal` are no-ops, and no skill fails
because a tracker is absent. With `tracker: github` and no `gh`, the gate exits 2: the approval
cannot be proven, so it must not be assumed.

## Resume

A fresh checkout needs the issue number, the PR and the branch `spec/<slug>`. `resume <issue>`
prints all three plus the latest comment that is not a seal, and rebuilds a missing cache. The
branch name is derived from the `spec-slug` marker, so it does not depend on local files.

## Skill wiring

`grill-me`, `loop` and `workplace` use the bridge. `grill-me` publishes once the user approves
and `Status: ready` is set. `loop` gates a tracked spec before planning and stops on a refusal.
`workplace` distributes tasks through the bridge when a tracker is configured; labels the bridge
does not set stay manual. `tdd`, `verify` and `code-review` stay issue-free.
