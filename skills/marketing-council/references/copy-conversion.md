# Copy, page and conversion playbooks

> Compressed from [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills/tree/52e78c716af775e50b80f72025413872aa0b09b5), MIT, (c) 2025 Corey Haines. Shortened summaries, not upstream copies.

## copywriting

- Diagnose first: **A** blank or generic slop (build the argument from the brief and context; no invented facts), **B** real voice present (keep their argument and vocabulary, fix buried lead and AI tells), **C** point edit (change only what was asked). State the diagnosis in one line with evidence.
- Read taste from the input: their words are voice, where they spent words is priority, what they left out is scope. A writing sample overrides the default voice.
- Principles: clarity over cleverness, benefits over features, specificity over vague claims, customer language over company language, one idea per section, a clear action. Every claim must be supportable; a declined claim names the evidence that would unlock it.
- Structure: above-the-fold promise and CTA, proof near the claim, objections answered, one primary conversion action, clear eyebrow and headline. Page guidance differs for homepage, landing, pricing, feature and about pages.
- No AI tells: no "it's not X, it's Y" reveals, no "no X, no Y, no Z" lists, no fake "Re:" lines, no filler transitions, no em dashes stacked for drama. Cut adverbs standing in for facts.
- Voice and tone follow `docs/product-marketing.md`; customer-facing copy is finished through the humanizer pass.

## copy-editing

- Pick the mode first: a point edit skips the full sweeps and changes only the asked line, returning the changed lines with a reason. A blank draft or real-voice draft runs the sweeps.
- Seven sweeps: **Clarity** (can a reader understand it?), **Voice and tone** (fits the brand and channel), **So what** (reader-relevant value), **Prove it** (supportable claims and proof), **Specificity** (concrete nouns, numbers, situations), **Heightened emotion** (honest tension, not hype), **Zero risk** (objections and next step). Recheck earlier sweeps after each one.
- Quick checks: cut repetition and filler; prefer plain words; one idea per paragraph; active voice; concrete examples; clear CTA; no unverifiable superlatives or fake urgency.
- Common fixes: wall of features, corporate speak, weak opening, buried CTA, missing proof, generic claims, mixed audiences, AI-sounding prose, feature overload.
- Preserve the core message and the author's voice; every edit needs a reason. Do not add facts the source did not support.

## cro

- Diagnose in impact order: value-proposition clarity within five seconds, headline effectiveness, CTA placement and hierarchy, visual hierarchy and scannability, trust and social proof, objection handling, friction.
- Output: quick wins now, high-impact changes, test ideas, alternative copy, what evidence would settle it.
- Form optimization: ask only what the decision needs, visible labels, inline errors naming the fix, obvious progress, reduce perceived effort, mobile-first.
- Simplification test: can a stranger answer what it is, who it's for, what to do next and why? For a busy screen, compare words, buttons, exits and steps before and after a rewrite.
- Page-specific focus: homepage clarity and path; landing matches traffic promise; pricing answers tier and value questions; feature page ties capability to outcome; blog post has one contextual next step.
- Prefer fewer, stronger changes tied to a hypothesis; hand test design to the ab-testing playbook.

## signup

- Minimize required fields: email and password first; defer company, role, team size, phone and address unless genuinely needed. Progressive profiling beats a long first form.
- Show value before asking for commitment; consider demo, preview or waitlist path. Reduce perceived effort: progress, grouping, smart defaults, social sign-in.
- Remove uncertainty: explain what happens after submit, what the trial includes, whether a card is needed and when billing starts. Clear success state and next step.
- Field-by-field: sensible email keyboard and validation, password rules shown up front, name only when it matters, optional phone, company autocomplete, role questions tied to personalization and skippable.
- Single-step vs multi-step: single for simple consumer signup; multi-step when grouping lowers effort or qualifies intent; show progress and keep steps short.
- Errors, microcopy and mobile: specific error text, no dead ends, 44px targets, autofill.
- Metrics: form completion, drop-off by step, field-level errors, verification completion. Test form design and copy as hypotheses.

## onboarding

- Time-to-value is everything: define the activation ("aha") event and design the Minimum Path to Value; one goal for the first session; do, don't show; make progress visible.
- Default to no product tour. Use a useful empty state, one dismissible in-context prompt for the next useful action, and a short checklist tied to activation. Add a tour only when evidence shows a specific obstacle and a test shows it helps.
- Psychology: endowed progress, peak-end rule, Goldilocks difficulty, Fogg behavior model (motivation x ability x prompt), boosters and blockers.
- Flow: first 30 seconds orient and point to one action; activation checklist; empty states that teach by doing; tooltips sparingly; coordinate email and in-app onboarding so one channel does not duplicate the other.
- Stalled users: detect activation gaps and re-engage with the next useful step, not generic reminders.
- Metrics: activation rate, time to value, step completion, day-1/day-7 retention, stalled cohorts. Run experiments on the biggest drop-off.

## popups

- Timing and respect: show at the moment of need, make value obvious, dismissible, remembered, never trap or trick. Do not ruin the page or cover mobile content.
- Triggers: time on page, scroll depth, exit intent, click, page/session count, behavior. Pick one matching intent; exit intent is poor on mobile.
- Types: email capture, lead magnet, discount, exit intent, announcement banner, slide-in. Match the offer to the page and visitor.
- Design: clear headline, one benefit, single CTA, obvious close button, mobile sizing, accessible focus and labels.
- Copy formulas: headline names the specific gain; subhead removes doubt; CTA states what they get; decline option is plain and respectful.
- Frequency caps, audience targeting and page exclusions. Compliance: consent, privacy, accessibility, no deceptive countdowns.
- Metrics: conversion, dismissal and annoyance signals, impact on page conversion and list quality.

## paywalls

- Values before ask: gates appear after the user has experienced value; show the paid capability; upgrade is a natural next step; make continuing free easy.
- Trigger points: feature gate, usage limit, trial expiration, time-based prompt. Each needs a clear reason, what is unlocked and a path back.
- Screen components: what they hit, what the paid plan adds, a concrete preview, price clarity, CTA, alternative (downgrade, pause, remind later).
- Upgrade flow: minimal steps, clear billing terms, no surprise fees, immediate confirmation and post-upgrade orientation.
- Anti-patterns: dark patterns, hiding cancel, fake urgency, blocking what was free, multiple competing CTAs, confusing units. Respect the no.
- Test price framing, trigger timing and copy; track paywall conversion, upgrade completion, refund and cancellation rate.

## emails

- One email, one job; value before ask; relevance over volume; one clear path forward.
- Sequences: welcome/onboarding (deliver the promised value, quick win, story), lead nurture (education, objection, proof, offer), re-engagement (relevance reminder, useful offer, easy unsubscribe), lifecycle (billing, usage, retention, win-back, campaigns).
- Timing: welcome quickly, then space by value and behavior; don't dump every pitch in week one.
- Subject and preview: specific, honest, no fake "Re:" or "Fwd:", no clickbait mismatch.
- Copy: scannable structure, one CTA or link hierarchy, plain language, short paragraphs, no AI tells, consistent voice from `docs/product-marketing.md`. Personalization must have fallbacks.
- Check list hygiene, segmentation, unsubscribe compliance and deliverability before scaling volume.
- Output: sequence overview with goal and timing, each email's job and copy, metrics plan (open where reliable, click, reply, conversion, unsubscribe).

## social

- Story and audience connection come first; platform mechanics amplify a good story, never replace it. Read the context file's voice and any brand assets before creating visual posts.
- Platform quick reference: LinkedIn (B2B, thought leadership, 3-5x/week, carousels/stories), X (tech, real-time, threads/hot takes, high cadence), Instagram (visual, Reels/carousels/Stories), TikTok (short-form video, younger reach), Facebook (communities, groups/native video).
- Content pillars: 3-5 recurring themes serving the audience; check they fit goals and are sustainable.
- Hooks: curiosity, story, value, contrarian. Every post must be native to the platform, not cross-posted unchanged. Avoid broetry, fake vulnerability and AI tells.
- Repurposing: one pillar piece becomes multiple platform-native pieces; batch weekly; schedule evergreen, post live for timely topics.
- Engagement: reply and participate genuinely before broadcasting. Metrics that matter: qualified reach, saves/shares, comments, profile visits, clicks, followers only as context.
- Output: pillar plan, post or script options, calendar, engagement routine and what to measure.

## content-strategy

- Treat each piece as a product launch and brand surface area. Plan, ship and distribute it; a written-and-forgotten post has almost no reach.
- Searchable content captures existing demand; shareable content creates demand. Prioritize search first. Searchable piece must pass the information-gain gate: write one sentence on what yours adds that the current top results lack, or don't write it.
- Searchable types: how-to, comparison, definition, pricing, templates, data. Shareable types: opinion, original data, teardown, stories, frameworks. Link-earning formats: original research, tools, benchmarks.
- Pillars and topic clusters: pick 3-5 pillars aligned with buyer problems, each a hub with supporting pieces linked back.
- Keyword research by buyer stage: awareness (problem education), consideration (options, comparisons), decision (pricing, proof, migration), implementation (how-to, troubleshooting).
- Ideation sources: keyword data, sales call transcripts, surveys, forums, competitor gaps, support tickets.
- Prioritization score: customer impact 40%, content-market fit 30%, search potential 20%, resource cost 10%.
- Calendar split roughly 60/30/10 across proven, new and experimental content. Create once, distribute twice or more.
