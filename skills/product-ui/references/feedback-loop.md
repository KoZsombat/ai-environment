# Feedback loop — ledger, snapshots, promotion

For every revision after landing v1. No feedback is applied without a numbered line, a snapshot of what came before, and a verification run.

## 1. `feedback.md` ledger

Keep one file per project next to `STYLE.md`. Number items once, never reuse an ID. One row per comment, request or observed defect:

```markdown
# Feedback ledger — <project>

| ID | Target | Expected change | Class | Status | Resolution |
|---|---|---|---|---|---|
| F1 | hero / .hero-pill | Remove the pill above the h1; keep the kicker as plain text | local | done | landing v2 |
| F2 | hero | Make hero B (editorial, type-led) the main hero | DS | done | DS v2 chosenHero B |
| F3 | pricing / second card | Second card larger and dark; first and third normal | local | open | |
| F4 | all pages / input border | Input border must reach 3:1; promote border token | DS | open | |
| F5 | nav / sign-in | Signed-in state shows profile icon instead of button | local | rejected | out of scope for this site |
```

Rules:
- `Target`: section and selector (`.hero-pill`) or DS part (`--border-strong`, `Button`). A vague target is not actionable.
- `Expected change`: observable outcome, not a mood ("remove X", "second card larger and dark"). One item, one change.
- `Class`: `local` (this page only) or `DS` (shared token, component, rule, or chosen hero/type variant). When unsure, start `local`; promotion catches repetition.
- `Status`: `open`, `done`, `rejected`, `deferred`. Rejected/deferred items keep the reason in `Resolution`; never delete them.
- Resolution names the page and DS versions that closed the item. Feedback IDs are copied into the sheet changelog (`"feedback": ["F2", "F4"]`) and the `STYLE.md` version log.

## 2. Snapshot and revert convention

- Before editing a page, copy its current compiled file to `revisions/<page>-v1.html`; for compiled pages, copy the spec to `revisions/<page>-v1.json` too. Increment for each revision: `v2`, `v3`.
- Design-system snapshots live in `design-system/vN.html` + `design-system/vN.json`; keep every version.
- Comparison: view the previous and current PNG sets (1440 and 390) side by side, or open both HTML snapshots. The ledger says which revision each row changed.
- Revert: restore the snapshot file as the live page (or recompile the snapshot spec to the live path), append `reverted <page> vN to vM: <reason>` to the ledger and a row to the `STYLE.md` version log. Keep the rejected revision files; never rewrite or delete history. If the revert touches DS tokens or components, rebuild and recheck every page built from that version.
- Snapshots are for the team and the agent, not shipped to production; keep them out of the deploy target or link target.

## 3. Resolve a batch

1. Snapshot the current page and DS first; capture `design_lint.py <page> --report baseline.json`.
2. Work in ID order; apply the smallest diff that meets the expected change. Do not combine unrelated rows in one edit.
3. `local`: edit the page's own CSS/HTML (or its JSON spec when compiled). Hand-edit CSS only for a one-off; if it waives a lint rule, add `design-allow: <rule-id> <reason>` on that line. Do not touch tokens or shared components.
4. `DS`: change `design-system.json` (tokens come from `palette.py`, rules/hero/type in the spec), bump the version, compile `design-system/vN.html`, add the changelog row with feedback IDs, add the `STYLE.md` version log row. Then sweep: rebuild/recheck every page built from the previous version and update its DS version in `PAGES.md`.
5. Verify: `design_lint.py <page> --baseline baseline.json` reports 0 new failures; `check.mjs <page> --scheme <mode> --out <dir>` prints ok/ok; view the 1440 and 390 PNGs. Compiled pages can use `scaffold.py page.json --out page.html --verify --verify-out <dir>`; the sheet uses `design_system.py` + `design_lint.py` + `check.mjs`.
6. Mark rows `done` with the version, or record why not. At most one edit pass per batch; if the result is worse, revert to the snapshot instead of stacking patches.

### Open-ended improvement ("make it better", no concrete defect)

A vague request is not a defect. Audit first (`design_lint.py --baseline baseline.json`, claims/facts audit, view the PNGs). If no floor failure and no concrete request remains, stop and report "no change; page holds" — never polish to fill a pass.
- Convert real findings into numbered rows in `feedback.md` with a target and an observable expected change (one change per row). Cap at 2-3 passes; one numbered batch per pass.
- Before applying a row, check `feedback.md`, the `STYLE.md` version log and the DS changelog for the same target already `done`/`rejected`/promoted/reverted. If the new change reverses it, stop, cite the prior row/version, and require an explicit user reason — never loop A-B-A.
- Every accepted pass, even local, appends one line to the `STYLE.md` version log: what changed + why (+ feedback IDs). Snapshot before editing and keep the revert path (§2); keep rejected revisions. If a pass makes it worse, revert rather than stacking patches.

## 4. Local vs global promotion

Promotion is how a page-level fix becomes a system rule. Promote when any of these is true:
- The same local tweak is requested or needed twice (same page again or another page).
- The fix belongs to a shared token or component: colour/contrast, focus, radius, spacing, type, button/input/badge/disclosure state.
- The change selects a hero family or type treatment that future pages must follow (`chosenHero`, `chosenType`).
- A hand-edited CSS pattern appears on two pages, or a `design-allow` waiver becomes routine.

Promotion steps:
1. Add/keep the `DS` row in `feedback.md`; reference the local rows it replaces.
2. Express the change once in `design-system.json`: token values via `main` + `palette.py`, rule text in `rules`/`swaps`/`avoid`, chosen hero/type in the variants block, component state in the sheet. If a token value cannot be expressed through `palette.py`, document the role and contrast pair in `STYLE.md` and the sheet rules; never hand-invent a second accent.
3. Bump DS version (`vN`), compile the sheet, add `feedback` IDs and a note to `changelog`, add the `STYLE.md` version log row (what changed, which feedback IDs, which pages rechecked).
4. Sweep every page using the earlier DS version: recompile/re-author, run `design_lint.py --baseline` and `check.mjs`, view PNGs, update the DS version column in `PAGES.md`. Do not leave a page on the old token set.
5. Remove the local one-off from the page when the promoted token/component covers it; no duplicate rule in page CSS.

A new DS version is not a new template: the token/component/rule changes, page compositions stay bespoke.

## 5. Quick verification checklist

- [ ] Every open row has a target, observable change and class.
- [ ] Snapshot exists for the version being replaced.
- [ ] Local rows touched no DS file; DS rows bumped DS version and have a changelog + version-log row.
- [ ] `design_lint.py <page> --baseline baseline.json`: 0 new failures.
- [ ] `check.mjs` ok/ok at 1440x900 and 390x844; PNGs viewed.
- [ ] Sweep done for DS changes: every affected page rechecked and its DS version recorded.
- [ ] Revert path tested or snapshots confirmed present; rejected items kept with reason.
