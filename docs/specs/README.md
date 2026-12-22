# Specs

One file per feature: `<slug>.md` plus `<slug>.log.md`.

The template is in `skills/grill-me/SKILL.md`. A spec is ready only when:

- `Status: ready`
- `## Open questions` is empty
- one `ACCEPT:` command exits 0 when the outcome is true

Optional tracker line:

```text
Tracker: none
```

or a GitHub issue URL. With an issue URL the issue body is the source of truth and the local file is
a cache: `sh scripts/tracker.sh fetch <n>` rebuilds it. `tracker: none` in `docs/tracker.md`, or no
`gh`, keeps the file authoritative. See `docs/tracker.md`.

## Retention

During an active loop the spec, log and scratch are local-only untracked workflow docs. Show the full `## Evidence` block before every commit; commits hold code and tests, plus `docs/evidence/<slug>/` as the committed PR-proof exception so raw URLs resolve in the PR. After the user says `good`, compose the PR body from the spec while it still exists, then delete the local spec, log and scratch (`sh scripts/prune-specs.sh --delete` or `rm -f`) before the final commit and push; if the PR body still needs spec content, keep the local spec until after PR creation, then delete it. The PR body carries the cleanup consent and the resume after cleanup. After the PR merges and with that recorded consent, the post-merge cleanup commit removes `docs/evidence/<slug>/` and any remaining tracked spec/log; `sh scripts/prune-specs.sh` lists done specs and `--delete` removes each spec and log. Existing tracked specs keep this post-merge path. Keep the decision in `docs/decisions.md` if it changes policy.
