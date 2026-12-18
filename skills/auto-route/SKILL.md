---
name: auto-route
description: Use at the start of every request: match the prompt against the installed skills, select every match, confirm the unnamed skills unless the user named every selected skill, then apply them.
---

# auto-route

Pick the installed skills that fit the prompt, confirm the selection, then follow them. This runs before the work starts and does not change the work itself.

> Original to this repo.

Related: `router` (fallback: answer "which skill applies?" with one skill name from the installed catalog and stop)

## 1. Read the installed catalog

Get the list of installed skills and their descriptions from the host's skill catalog. That catalog is the source of truth: do not route from this repo's README and do not invent a name.

If the host exposes no skill catalog, say "no skill catalog is available", continue the request without a skill and stop routing.

Criterion: you have the installed skill names and descriptions in hand, or you reported that none are available.

## 2. Select every match

Compare the request and the deliverable it asks for against each installed skill's description. Select every skill whose job matches; do not stop at one when two apply and do not select a tangential one. Also include any installed skill the user named, even if its description looks only partly relevant.

If none match and none were named, say "no skill fits" and select nothing.

Show the selection:

```text
## Skills   comma-separated installed skill names, or none
## Why      one line per selected skill tying the request to its job
## Start    after your yes for unnamed skills, or immediately when you named every selected skill
```

Criterion: every selected skill is installed and has a one-line reason; no invented or uninstalled name appears.

## 3. Confirm before starting

If nothing is selected, skip to step 4: continue the request without a skill.
If the user named every selected skill in the prompt, skip to step 4.
Otherwise show the selection and wait for an explicit yes before starting. A skill the user did not name is unconfirmed until that yes; silence, a new topic or a detail is not a yes, and a change reopens step 2. If the user says no, drop or fix the selection and show it again.

Criterion: nothing is selected, every selected skill came from the user's prompt, or the user answered yes.

## 4. Apply the skills

Load each selected skill's `SKILL.md` through the host's skill mechanism and follow its procedure in order. If two selected skills conflict on a decision, stop and ask which one wins before acting. If none were selected, or no catalog was available, continue the request directly without a skill.

Criterion: every selected skill is loaded and followed, or the request continues with none, and a conflict was surfaced first.

## Output

```text
## Skills   <names, or none>
## Why      <one line per skill, or none fits>
## Start    <waiting for your yes for unnamed skills, or applied>
```

## Rules

- Route only from the installed skill catalog; never invent or assume a skill name.
- Never apply an unconfirmed skill the user did not name.
- Select only skills whose job matches the request; surface conflicts before acting.
- When nothing is selected or no catalog is available, continue directly without a skill.
