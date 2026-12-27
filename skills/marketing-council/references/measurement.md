# Measurement, testing and attribution playbooks

> Compressed from [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT, (c) 2025 Corey Haines. Shortened summaries, not upstream copies.

## analytics

- Track for decisions, not data collection. Start from the questions and actions; skip events nobody will use.
- Name consistently: `object_action` (for example `signup_completed`), snake case, documented in a tracking plan with purpose, trigger, properties, owner and destination.
- Data quality: validate before trusting, deduplicate, check missing events, test in debug mode. Compute, don't eyeball: derive totals and rates from row-level data with a script or spreadsheet.
- Match observation windows and definitions. Rate metrics divide matching closed windows, never full-period spend by partial-period results. Separate observed findings from causal hypotheses.
- Essential events: marketing site (page_view, cta_click, lead_submitted, signup_started, signup_completed; attribution properties), product (activation event, feature use, upgrade_started, purchase, cancel_requested, subscription).
- Implementation: GA4 with event parameters and conversions defined sparingly; Google Tag Manager data layer for consistent pushes; UTMs with lowercase consistent source/medium/campaign/content/term; keep one naming contract.
- Report revenue per visitor by source only where data supports it; debug with Tag Assistant or vendor preview, real-time reports and end-to-end test events.
- Privacy: collect only needed data, respect consent and regional rules, don't send personal data in URLs or event parameters, document retention.
- Output: tracking plan, event dictionary, audit findings (broken, duplicate, misnamed events), open questions and validation steps.

## conversion-tracking

Goal: prove conversions arrive correctly, or find out exactly why they don't.

- First distinction: **lead generation** (form, booking, chat, call) has no reliable backend order record, so success must be read from a confirmed signal in the page, not the submit click. **Ecommerce** has an order record, so the hard part is value correctness, item data, deduplication, pre-purchase events and refunds.
- Three questions: what counts as a conversion (confirmed success, not an attempt or page load), where it must land (GA4, one or more ad platforms, CRM), and what runs the moment (form, checkout or booking tool, site platform, tag manager).
- Look before asking: read the context file, fetch the page, inspect the codebase, check the tag container and ad account. Always ask whether a server-side or native sender already exists, because hidden senders cause double counting.
- Non-negotiables: fire only on confirmed success, verify a test conversion actually arrived before declaring done, diagnose before changing, and say plainly what remains unverified. Deduplicate browser and server events with a shared event ID. Do not recommend changes without knowing what already runs.
- Audit flow: list all senders and destinations, compare expected versus observed events, check value/currency, check duplicates, verify with a test, fix the smallest cause, retest. Server-side is worth considering for accuracy and ad-platform match, not as a default buzzword.
- Boundaries: event plans and UTMs belong to analytics; attribution models belong to attribution. Output findings with how each was observed and what remains unverified.

## ab-testing

- Principles: start with a specific hypothesis (because X, we expect Y to change by Z), test one thing, commit to statistical rigor before launch, measure a primary metric tied to business value plus secondary and guardrail metrics.
- Hypothesis: observation and evidence, proposed change, expected effect and rationale, primary metric, guardrail, sample and duration.
- Design: pick the metric before variants; define success and stop rule; calculate sample size from baseline rate and minimum detectable effect; pick duration covering full business cycles, at least one to two weeks; randomize consistently at the right unit and avoid contamination.
- Variants: change one meaningful element; keep design quality and copy consistent; don't test a broken idea just to fill a backlog. For opt-in elements measure the exposed group.
- Pre-launch: tracking verified, no flicker or redirect bugs, sample split correct, analysis plan written. During: don't peek and stop early; watch guardrails and data quality only.
- Analysis: report effect size with confidence interval, not just "significant"; check guardrails; distinguish statistical from practical significance. Record the decision and learning for future tests even when losing.
- Program: experiment loop (observation, hypothesis, prioritize with ICE, run, analyze, educate), maintain a backlog and velocity; most tests lose, and that is fine.

## attribution

Two pillars: **(A) interpretation** — choose a model, reconcile conflicting tool numbers, explain what attribution can and cannot say; **(B) own your attribution (first-party)** — instrument and stitch when you control the site or app.

- Set expectations: attribution is directional, not truth; every model is an opinion; separate the deduplicated conversion ledger from platform credit. When someone demands one true number, explain why and give a consistent defensible number plus trend.
- Models: first-touch, last-touch and last non-direct (skip direct), linear, position-based, time decay, data-driven; each over-credits the part of the journey it was built to favor. For short cycles start simple; for long cycles compare models and run self-reported "how did you hear about us" surveys.
- Measurement paradigms: platform dashboards (biased by their own windows), MMM (aggregate, slow, directional), incrementality or holdout tests (the closest thing to causal truth), and self-reported attribution. Use more than one; treat the gap as normal and explain it.
- Reconcile sources: pick one source of truth for actual conversions, list what each channel claims, check definitions and dates, and report gaps. Blind spots: dark social, word of mouth, AI assistant referrals, branded search, offline. Name them rather than assigning them to whichever channel looks best.
- Business-type fork: short self-serve cycles can use last non-direct plus self-report; long B2B/sales cycles need multi-touch comparison, CRM opportunity source and self-report; marketplaces and offline need device or location stitching.
- First-party guardrails: only collect what you need, respect consent, never send personal data in URLs, document identity stitching and reporting limits. Output: question, source of truth, what each source says, model comparison, confidence and gaps, recommendation.
