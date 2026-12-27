---
name: council
description: Simulated panel of 3-5 critic personas critiques an artifact with evidence, maps disagreement, debates the user and synthesizes next steps. Use post-verification.
---

# council

A simulated panel of 3-5 critics with conflicting lenses reviews a finished artifact as a whole, maps where they disagree, debates the user's challenges and ends with a chair synthesis. It is a simulation: never present a persona as a real person, never fabricate a quote or an endorsement, and label the panel `simulated`.

> Original to this repo.

Related: `code-review` (fallback: review the diff against standards and spec yourself), `debate` (fallback: argue both sides with tagged claims and falsifiers yourself), `verify` (fallback: run the project's checks and the real artifact yourself)

## When to run

At the end of a build after verification passes, before the proof report and the user's final yes. Also when the user asks for a multi-perspective critique or a debate about an artifact. The council reviews the artifact and its behavior, not just the diff; it does not replace diff review, verification, decision-only adversarial review or marketing copy review.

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

Every finding needs observable artifact evidence: a `file:line`, a command with exit code and raw output, an artifact path, a measured number, or a behavior seen in the running app. Tag each claim `[FACT] <source>`, `[INFERENCE]` or `[OPINION]`. End every take with a bottom line and a falsifier: "wrong if ___". No evidence, no finding; list what could not be checked under "Unverified" as `I did not check <what> because <why>`. Never fill a gap with invented output or a made-up quote.

## Output

```text
## Council (simulated)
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

The chair is the synthesizer, not a critic with a vote. State which findings are supported, which remain contested and why, and the ordered next steps with the check that proves each. Point at the log for unresolved disagreement. The council reports and debates; it does not edit code, bypass review or verification, approve a one-way change or become a new approval gate.

## Boundaries

- Marketing copy review is a different job; the council does not rewrite or endorse copy.
- Diff standards and spec review stays with review; verification stays with the proof ladder.
- Decision-only adversarial modes argue one choice; the council critiques a whole artifact.
- No network calls, no external profiles and no fabricated endorsements.
- An output with no findings is valid; say so plainly instead of padding.
