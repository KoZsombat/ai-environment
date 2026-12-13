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

or a URL/issue key. The local file stays the source of truth until ShipLARP owns the sync.

## Retention

Delete a done spec after its PR merges. `sh scripts/prune-specs.sh` lists done specs; add `--delete` to remove each spec and its log. Keep the decision in `docs/decisions.md` if it changes policy.
