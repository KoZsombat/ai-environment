# Design-system loop

Use when a product grows past one page, when the approved prototype must stay consistent as screens
are added, or when several people ship on the same system. The system is the output of choices made
for this product, not a named preset. Pair with `systems.md` (type, colour, shape, controls),
`workflow.md` (prototype loop and gates), `surfaces.md` (surface states) and `critique.md` (review).

## Keep one source of truth

- `tokens.py` is the colour/type/space/radius source: `python3 scripts/tokens.py --main "<hex>"`
  emits semantic CSS variables, `--json` emits the same data, `--tailwind` bridges them to Tailwind
  v4 `@theme inline`, and `--tonal` swaps the golden-angle accent for same-hue tones. Edit tokens
  with a reason and a contrast re-check, never with raw hex in markup.
- `DESIGN.md` records the brief, look direction, chosen tokens, rules/feels/swaps/avoid, component
  inventory and open decisions. It is the human-readable half of the system.
- Components use tokens and one radius value; primitives live in the prototype's component sheet
  and `assets/components.css`. If a one-off needs a new value, add a token or a documented exception,
  not a local literal that drifts.
- Directory/reference names are stable; people read `DESIGN.md` first and the rendered sheet second.

## Version and publish the sheet

- Write a compact JSON spec and compile the static, script-free sheet:
  `python3 scripts/design_system.py --schema > design-system.json` then
  `python3 scripts/design_system.py design-system.json --out design-system/v1.html`.
  The sheet renders palette tokens for both themes with a contrast table, type specimens and scale,
  spacing and radii, component states, motion and reduced-motion samples, hero/type variants,
  rules/feels/swaps/avoid, and the version + changelog slot.
- Version the sheet when tokens, type, controls or rules change in a way a screen would notice:
  `v1`, `v2`, ... Update the spec's `version`, `status` (`draft` or `locked`) and `changelog` entry
  in the same change. The sheet must never present a stale token set.
- `locked` means screens may rely on the sheet; changing a locked system is a migration, not a tweak.
- Keep the sheet near the product (or linked from `DESIGN.md`) so new contributors read tokens and
  rules without reconstructing them from screenshots.
- Contrast checks run on every compile; a low pair blocks the run. Never lower a threshold to ship.

## Roll the system across pages

- Start from one real screen the brief defines (the prototype). Extract only what repeats: colour
  roles, type steps, spacing, radius, control states and shared patterns.
- Roll out in order: shell and navigation, list/index, detail or form, then secondary surfaces
  (settings, auth, empty and error pages, emails/notifications as relevant).
- Each new page uses the same tokens and shared state patterns; if a page needs a new pattern, write
  it into the system and sheet before copying it across pages.
- Compare page 1 with the newest page side by side; remove seams in spacing, headings, state copy
  and focus behaviour. A second radius, a second button weight or a stray font family is a defect.
- Keep routes, URLs and accessible names stable while migrating; land changes screen by screen so
  the product stays usable at every step.
- At the end of a rollout, the prototype and the production stack show the same system; hand off the
  approved design to the loop as `workflow.md` describes rather than rebuilding it inside product-ui.

## Feedback ledger and resolve loop

- Keep a small ledger beside the system (in `DESIGN.md` or the changelog): one row per observation,
  with source/screen, what was seen, a proposed decision, owner and status (`open`, `resolved`,
  `wontfix`, `deferred`). Do not track feelings without an action.
- Review sessions and user feedback enter the ledger as observations; route each to a concrete fix:
  token change, component/state change, copy change, or a documented non-change with reason.
- Resolve in the open: link the fix to a sheet version or changelog entry, re-run lint and browser
  proof, and mark the row resolved with evidence. `wontfix` needs a one-line reason a newcomer can
  understand; `deferred` names a trigger.
- Run the loop on each rollout milestone and after any significant new surface; close the loop
  before calling the system locked.
- Feedback that repeats (same confusion on several screens) is a system defect, not a user error:
  fix it once in the system and sheet, then roll it out.
- Never resolve a floor issue as taste: accessibility, semantics, dark patterns, fake content and
  broken states stay open until genuinely fixed.

## Handoff

- Handoff package: approved `prototype/index.html` with its `tokens.css`, component CSS, interactions,
  manifest, `DESIGN.md` (with `style-profile`, intake, assumptions, directions considered and
  critique fields) and the latest `design-system` sheet/version.
- Record what changed from the previous version, what is locked and what remains draft, plus routes
  and interaction contracts the real stack must preserve.
- The loop copies the approved design into the repository stack. The receiving implementers map
  tokens to the stack, keep the semantic names where the stack allows and re-run the same checks
  (`design_lint.py`, `check.mjs`, `assets_check.py`, repo verify).
- Do not ship the design system as a bundle of screenshots; ship tokens, rules and state
  requirements the next person can apply in their own stack.
