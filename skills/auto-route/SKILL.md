---
name: auto-route
description: Match a request against installed skill descriptions, load only needed skill bodies, and ask only when the match is ambiguous.
---

# auto-route

Pick only the installed skills the task needs from their descriptions; do not preload bodies or ask a blanket confirmation when one skill clearly fits. This changes how skills are chosen, not the work itself.

> Original to this repo.

Related: `router` (fallback: answer "which skill applies?" with one skill name from the installed catalog and stop)

## 1. Read the installed catalog

Get the installed skill names and descriptions from the host catalog. That catalog is the source of truth: do not route from this repo's README and do not invent a name.

If the host exposes no skill catalog, say "no skill catalog is available" and continue without a skill.

Criterion: installed skill names and descriptions are available, or none are reported.

## 2. Select and load only the frontier

Compare the request and deliverable against each installed description. Select only skills whose job matches; include any skill the user named even if partly relevant. If none match, say "no skill fits" and select nothing.

Load only the `SKILL.md` bodies for selected skills; do not read unmatched skills or preload their references. Open a reference only when its skill or a failed check calls for it.

Ask which skill applies only when two or more plausible matches remain, when the user requested routing, or when a skill requires confirmation. Otherwise apply the clear match. If selected skills conflict, stop and ask which one wins before acting.

Criterion: selected skills are installed, minimal, and loaded; no unmatched body or reference was read; ambiguity or conflict was surfaced first.

## Output

```text
## Skills   <names, or none>
## Why      <one line per skill, or none fits>
## Start    <applied, or waiting for your answer>
```

## Rules

- Route only from installed descriptions; never invent or assume a skill name.
- Load only needed skill bodies; never preload every matching skill.
- Ask only for ambiguous matches or requested routing; never apply an unnamed skill when the match is unclear.
- When nothing is selected or no catalog is available, continue directly without a skill.
