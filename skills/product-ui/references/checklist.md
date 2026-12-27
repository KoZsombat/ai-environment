# product-ui checklist

Run the tools first (`scripts/design_lint.py`, `scripts/check.mjs`, `scripts/palette.py`), then confirm against the rendered page at 1440 and 390. A skipped check is a failure, not a pass.

- [ ] `STYLE.md` records the gate answers, Stack, Retention stance, Decisions log, Open decisions and Terms; `python3 scripts/plan_check.py STYLE.md --new` exits 0.
- [ ] Stack route read (`references/stacks.md`); existing projects edit the owning files and use the project's checks plus `check.mjs --url`; no generated output is hand-edited.
- [ ] Style lock respected: one token file, no off-scale spacing, at most four radii, three weights, no raw colours in components; `--tonal` recorded when keeping an existing brand hue; theme bridge generated with `palette.py --tailwind` for the verified multi-file fixture.
- [ ] `python3 scripts/palette.py --main "#hex"` reports `0 low`; light and dark both work; text 4.5:1, UI boundaries 3:1; meaning never colour-only.
- [ ] Hierarchy: remove the most prominent element and the screen loses its main thing; one primary action per region.
- [ ] Own-world gate passed: subject nameable with the logo removed; one signature move; not the category default.
- [ ] Composition: six-line layout plan recorded; at least three distinct section layouts on a landing; no repeated three-card grid; differs from the previous site.
- [ ] Open direction ran the design board after the gate: `python3 scripts/design_board.py init brief.json --out design/`; reviewed five examples + property questions, resolved conflicts with `apply`, and recorded the chosen direction in `STYLE.md`; candidates were not shipped as templates.
- [ ] Optional art backdrop follows `references/art-backdrops.md`: brief-earned, local asset or deterministic scene, `data-art`/`data-layout`/`data-focal`/`data-contrast`, `aria-hidden`/`alt`/`role`; no remote images.
- [ ] Affordance audit: grouping, selected, disabled, clickable and pressed states read without instructions.
- [ ] Every state built: default, hover, press, focus, disabled, loading, empty, error, success; every control acknowledges within 100ms.
- [ ] Cross-screen continuity: core flow walked as a user; repeated states use one pattern with real counts/dates.
- [ ] Design theater closed: every promise has visible evidence; every action says what happened, offers undo where safe, and names the next step.
- [ ] Artifacts hold fixed/reserved height across state swaps; FAQs/disclosures animate open and close; reduced motion is instant.
- [ ] Loading skeleton shaped like the content; load error names cause + retry; offline banner states local-only scope; blocked actions explain why.
- [ ] Keyboard works end to end; focus visible; modals trap and restore focus; `prefers-reduced-motion` handled; only opacity/transform animated.
- [ ] Responsive at 320, 390, 768, 1440 with no horizontal overflow; 44px/48dp touch targets; safe areas respected.
- [ ] Production floor passes (`references/production.md`): long and empty content, URL state, forms, locale, images sized.
- [ ] Copy: specific, sentence case, headline 3-7 words, sourced numbers, no banned phrases, no leaked build; claims audit matches every stat/review/logo/availability claim to a source or `data-pending`.
- [ ] Polish checklist (`references/details.md`) and premium tests (`references/premium.md`) pass.
- [ ] Money screens: locale-formatted figures, review step before irreversible actions, pending/failed states.
- [ ] Slop audit passes including `references/premium.md` §9, no streak guilt/random rewards/unsourced community counts/manual paragraph breaks; rendered screenshots were actually viewed.
- [ ] Pre-build record: new apps/flows ran the clickable prototype step; existing sites ran the design critique checklist and recorded the triage verdict.
- [ ] Retention stance honored: `none` adds no points/streaks/leaderboards/notifications/community; enabled stances record the loop, anchor/cadence, natural return moment, payoff moment and peak-end ending (`plan_check.py` checks habit/social/combined lines).
- [ ] Natural return moment and peak-end payoff screen named; return screen shows history/saved/totals; day-one import and one-tap export/delete in ≤2 taps.
- [ ] Geometry: one base radius across rounded surfaces; nested inner = outer − padding; no double divider lines; sticky elements below the sticky header; selects have right gap + positioned chevron.
- [ ] App home is the populated used-weekly showcase, not a skeleton or generic list.
- [ ] Copy and finish: progress/reward/reminder copy names real counts/actions; no loss/guilt or generic re-engagement copy; category trust conventions recorded; tonal mode recorded when hue kept.
- [ ] Hidden states verified (`--states` or documented manual probe); click-through flows verified (`--flows` fixture or documented manual probe); measure 65-75ch with no manual `<br>` in paragraphs.
- [ ] Runtime proof recorded: `design_lint.py` exit 0; `check.mjs` exits 0 with 1440×900 and 390×844 PNGs kept under `docs/evidence/<slug>/`; accessibility/contrast evidence names the node/ratio or browser failure.
