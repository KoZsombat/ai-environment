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

Delete a done spec after its PR merges. `sh scripts/prune-specs.sh` lists done specs; add `--delete` to remove each spec and its log. Keep the decision in `docs/decisions.md` if it changes policy.
