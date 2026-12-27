---
name: marketing-council
description: App-relevant marketing playbooks, a simulated master advisor council critiquing plans and copy, and a humanizer pass. Use for positioning, launches, pricing or SEO.
---

> Adapted from [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT, Copyright (c) 2025 Corey Haines. Changes: 32 app-relevant skills compressed into grouped references, the 12-advisor master council and protocol shortened into one bench reference, product-marketing context moved to docs/product-marketing.md, humanizer embedded handoff added. Full license in `licenses/coreyhaines31-marketingskills.txt`.

Related: `humanizer` (fallback: apply the humanizer rules yourself), `unslop` (fallback: clean general prose AI tells yourself), `verify` (fallback: run the project's checks and inspect the artifact)

# marketing-council

One skill for the app-relevant marketing playbook: read the product context, draft or assess from the compressed playbooks, critique customer-facing copy with a simulated master council, then finish the copy through the humanizer pass. The council critiques the plan or copy it is given; it does not write copy itself. No automatic publishing, outreach, ad spend, pricing change or other irreversible action without explicit approval.

## Read the context first

Read `docs/product-marketing.md` before advising or writing. It holds the captured product, audience, positioning, customer language, brand voice and proof, with version and changelog.

- If it exists, use it and skip questions it already answers. Flag contradictions instead of guessing.
- If it is missing or stale, create or update it from the repo (README, landing copy, docs, metadata) or the user's answers using the template in that file and the product-marketing notes in [foundation.md](references/foundation.md). Bump the version and add a changelog line on a substantive save.
- Never invent customer quotes, proof points, metrics, endorsements or competitor facts. Record unknowns as unknowns.

## Route the request

Load only the reference matching the task; open [council.md](references/council.md) when the ask is a critique or advice from named marketing thinkers.

| Need | Load |
| --- | --- |
| Positioning, audience research, psychology, offer, pricing, competitors | [foundation.md](references/foundation.md) |
| Copywriting, copy editing, CRO, signup, onboarding, popups, paywalls, emails, social, content strategy | [copy-conversion.md](references/copy-conversion.md) |
| Launch, marketing plan, ideas, referrals, lead magnets, free tools, churn prevention | [launch-growth.md](references/launch-growth.md) |
| SEO audit, AI search, schema, site architecture, programmatic SEO | [seo.md](references/seo.md) |
| Analytics, conversion tracking, A/B testing, attribution | [measurement.md](references/measurement.md) |
| Master advisor council: seating, grounding, disagreement map and chair synthesis | [council.md](references/council.md) |

## Workflow

1. **Context and route.** Read `docs/product-marketing.md`, restate the job, and load the matching playbook reference. Pick the mode from the request: plan, page copy, funnel or single channel, campaign, audit or critique.
2. **Draft or assess from the playbook.** Diagnose first (blank brief, real voice or point edit for copy; question type for strategy). Use the compressed procedure and the context file's customer language. Every claim must be supportable and every decline names the evidence that would unlock it.
3. **Critique with the master council.** For customer-facing copy, always run the master council after the draft: seat 3-5 advisors with at least one designated dissenter, each grounded in that advisor's documented frameworks, with the simulation label at the top, no fabricated quotes and no invented endorsements. The council critiques the draft; it does not author the copy. Return the disagreement map and chair synthesis, then revise the draft where the evidence supports it.
4. **Humanizer pass (customer-facing copy, mandatory).** Run the humanizer pass in embedded mode using the brand voice and customer language from `docs/product-marketing.md` and the words to avoid there. Preserve every fact, name, number, quote, citation and claim. When the humanizer skill is not installed, apply its stated fallback: rewrite in that voice yourself with the AI-tell and claim-preservation checks, and say the fallback was used. Do not skip the pass or the stated fallback.
5. **Close with the evidence.** Report the output, the council disagreement map and chair synthesis, what the humanizer pass changed or which tells survived, and any claim that could not be preserved. For non-copy plans the council critique and a playbook handoff are enough.

## Council rules at a glance

- **Simulation label** once at the top: the takes apply published frameworks, not the real person's review.
- **Seats:** quick take only for one explicitly named advisor; council session of 3-5 is default; full bench of 12 only for major decisions. Always include at least one dissenter.
- **Grounding:** apply each advisor's signature questions and documented frameworks to the user's specifics. No name-flavored generic advice, no quote soup, no strawmen. If the documented position does not cover the question, say so and reason by analogy.
- **No fabrication:** paraphrase unless a quote is verifiable; never imply a person endorsed, reviewed or condemned the user's company or a named competitor; mark living advisors' current views as time-sensitive and use research when needed.
- **Disagreement map:** 2-4 genuine conflicts, the underlying trade-off, and what evidence or test would settle each.
- **Chair synthesis:** recommendation fitted to this user's stage and constraints, 2-4 next steps, the tripwire warning and its signal, and the playbook or humanizer pass to execute next.
- **Anti-patterns:** the agreeing council, generic takes with names attached, council writing the copy, twelve advisors on a headline, invented quotes or endorsements. Details in [council.md](references/council.md).

## Output

- **Council critique:** simulation label, the question, seated advisors with the dissenter named, each take with a one-line bottom line, disagreement map, chair synthesis.
- **Copy path:** council summary, then the final copy after the humanizer pass, the tells that survived, and a line confirming every fact, name, number and claim was preserved (or naming what was not).
- **Playbook answer:** recommendation, trade-offs and alternatives, the steps to execute, what to measure, what remains unknown.

## Boundaries

- Facts, names, numbers, claims and proof are preserved end to end; never add stats, quotes, customers, results, urgency or endorsements that were not in the input or sourced context.
- No dark patterns: no fake scarcity or social proof, confirmshaming, roach-motel cancellation or deceptive countdowns.
- No automatic publishing, outreach, spend, ads or irreversible action. Ask before anything external.
- Scope is the app-relevant subset; omit agency, sales, paid ads, events, PR, ASO, video/image production, cold email and prospecting unless the user adds them.
- General docs and technical AI-tell cleanup is a separate job; the Related fallback names the boundary.
