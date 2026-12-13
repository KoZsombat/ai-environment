# Learning record format

> Adapted from [mattpocock/skills](https://github.com/mattpocock/skills/blob/7dd7987c1ed67ba8703b93955830fc755546ec21/skills/productivity/teach/LEARNING-RECORD-FORMAT.md), MIT.

Learning records live in `learning-records/` as `0001-slug.md`, `0002-slug.md`. Create the directory lazily, when the first record is written.

They are the teaching equivalent of ADRs: non-obvious lessons, key insights, and stated prior knowledge that steer future sessions. They calculate the zone of proximal development.

```md
# {short title}

{1-3 sentences: what was learned, or what prior knowledge was established, and why it matters for future sessions.}
```

That is the whole format. A record can be a single paragraph. The value is recording that this is now known and why it changes what to teach next.

## Optional sections

Only when they add value:

- **Status** (`active | superseded by LR-NNNN`) when an earlier understanding is replaced.
- **Evidence:** how I demonstrated understanding.
- **Implications:** what this unlocks or rules out.

## Numbering

Scan for the highest existing number and increment.

## When to write

1. I demonstrated genuine understanding of something non-trivial.
2. I disclosed prior knowledge, including the claimed depth.
3. A misconception was corrected.
4. The mission shifted because of what I learned. Cross-link `MISSION.md`.

## What does not qualify

- Material that was merely covered. Coverage is not learning.
- A session-by-session journal.

## Supersession

When a later record contradicts an earlier one, mark the old one `Status: superseded by LR-NNNN` instead of deleting it. The history is signal.
