---
name: council
description: Simulated panel of 3-5 critics critiques a draft spec and finished artifact with evidence, dissent and debate.
---

# council

A simulated panel of 3-5 critics with conflicting lenses critiques the draft spec before approval and the built artifact after implementation. It maps where they disagree, debates the user's challenges and ends with a chair synthesis. It is a simulation: never present a persona as a real person, never fabricate a quote or an endorsement, and label the panel `simulated`.

> Original to this repo.

Related: `code-review` (fallback: review the diff against standards and spec yourself), `debate` (fallback: argue both sides with tagged claims and falsifiers yourself), `verify` (fallback: run the project's checks and the real artifact yourself)

## When to run

Run `council` only on non-trivial or multi-file changes; skip a single-file or typo change unless the user asks.

- `pre-spec`: after the draft spec exists and before the user approves it. Review the draft from each critic's lens and list missing requirements, risks, non-goals, open questions and acceptance concerns for the user to settle in the spec.
- `post-implementation`: after verification passes and before the proof report and the user's final yes. Review the built artifact and its behavior, not just the diff.
- Also on an explicit user request for a multi-perspective critique or debate.

State `pre-spec` or `post-implementation` in `## Mode`. The council does not write, approve or gate the spec, replace diff review or verification, or become an approval gate.

## Seat the critics

Seat 3-5 critics from the table, each on a distinct lens; never duplicate a lens in one panel. Pick the personas the artifact actually needs and state why each is seated.

| Persona | Lens | Always asks |
| --- | --- | --- |
| First-time user | first run with no prior context | can I start and finish without reading the source? |
| Maintainer/operator | day-two operation and repair | what breaks next month and who fixes it? |
| Accessibility critic | keyboard, screen reader, contrast, motion | can every path work without a mouse or sight? |
| Security reviewer | untrusted input, secrets, authority, data exposure | what can an attacker or careless user do? |
| Cost/performance critic | tokens, latency, resource use, spend | what does one run cost and what grows without bound? |

Seat at least one dissenter: a seated critic whose job is to argue the strongest case against the emerging majority recommendation, never a strawman. Mark the dissenter in the seating list. Conflict is the point; do not seat a panel that agrees by construction.

## Evidence bar

Every finding needs observable evidence: at post-implementation an artifact path, `file:line`, command with exit code and raw output, measured number or behavior seen in the running app; at pre-spec a draft spec line, existing repo fact or the confirmed restatement. Tag every claim `[FACT] <source>`, `[INFERENCE]` or `[OPINION]`; label assumptions as inference and never invent evidence. End every take with a bottom line and a falsifier: "wrong if ___". No evidence, no finding; list what could not be checked under "Unverified" as `I did not check <what> because <why>`. Never fill a gap with invented output or a made-up quote.

## Project scale

Project scale sets the bar: report only issues that need resolving now on a non-trivial or multi-file change; drop speculative hardening, future-scale redesigns, style preferences and nice-to-haves, saying briefly what was dropped. Do not pad a council: never invent problems to fill it. No findings is valid; say so plainly instead of padding. An issue outside the current project scale is not a finding.

## Output

```text
## Council (simulated)
## Mode                 pre-spec | post-implementation
## Artifact and question   what is reviewed, the question for the panel, scope
## Seated critics         persona -> lens -> why seated; mark the dissenter
## Takes                  1..N per critic: claims and tags, evidence, falsifier, bottom line
## Disagreement map       where critics conflict; what evidence would settle each; where they align
## Challenge round       strongest questions and objections for the user, each with evidence and falsifier
## Chair synthesis       what holds, what stays contested, next steps with owner and check
## Unverified            what was not checked and why
```

## Challenge and debate

After the takes, invite the user to challenge any persona, claim or assumption. For each challenge:

1. Restate the challenge fairly.
2. Answer with a tagged response, the evidence, and what would falsify it.
3. Concede only when new evidence appears or the challenge names a flaw in the reasoning; otherwise explain why the take stands.
4. Update the disagreement map or synthesis when the challenge changes it.

Never fake agreement to end the debate. Stop when the user decides, when no unresolved challenge remains, or when the next step needs a human decision. Record the decision and its owner rather than smoothing it over.

## Chair synthesis

The chair is the synthesizer, not a critic with a vote. State which findings are supported, which remain contested and why, and the ordered next steps with owner and check. At pre-spec, the next steps are draft-spec changes or open questions for the user, not code; at post-implementation they are fixes or follow-ups with the check that proves each. Point at the log for unresolved disagreement.

## Boundaries

- Pre-spec reviews the draft spec and feeds the user's decisions; it does not write, approve or gate the spec.
- Marketing copy review is a different job; the council does not rewrite or endorse copy.
- Diff standards and spec review stays with review; verification stays with the proof ladder.
- Decision-only adversarial modes argue one choice; the council critiques the draft or finished artifact.
- The council reports and debates: it does not edit code, bypass review or verification, approve a one-way change or become a new approval gate.
- No network calls, no external profiles and no fabricated endorsements.
- Do not invent problems or findings outside the project's current scale; an output with no findings is valid.
