# Component libraries and AI surface components

Read before building any app screen, flow, dashboard, AI chat, agent UI, or component system — and before writing framework code. The rule: **do not hand-build accessible primitives or hard interactions from scratch.** Give the model someone else's taste (a library) and restyle it with this product's tokens.

## Three kinds of library

| Kind | Purpose | Libraries | Use for |
|---|---|---|---|
| Foundations | Behavior, keyboard, focus, accessibility, positioning | Radix UI, Base UI, React Aria, shadcn/ui (code copied into the repo) | Dialog, Popover, Dropdown, Select, Tabs, Tooltip, Accordion, Checkbox, Switch, Combobox |
| Specialists | One hard interaction done properly | Sonner (toasts), Vaul (drawers/sheets), cmdk (command menu), NumberFlow (animated numbers) | Toast stack behavior, drag/flick sheets, Cmd+K menus, price/counter changes |
| Design components | Finished styled pieces to copy in and edit | Beautiful UI (AI interfaces), Magic UI, Rare UI, Aceternity, 21st.dev | AI streaming/approval/diff/agent screens; one animated moment on a landing page; rare hero effects |

Rules:

- **Pick by component, not by allegiance.** One foundations library for primitives + individual specialists for the 3-4 components a hand-rolled version gets wrong. Do not install two libraries for the same job.
- **Native first for simple controls.** A button, input, `<dialog>`, `<details>`, or `<select>` in a single-file HTML build needs no library; use the platform and add the states.
- **Install so the code lives in the repo** (CLI/registry: `npx shadcn@latest add sonner`, Vaul's registry, etc.), never a locked package that the agent cannot read or edit. Then style it with the project tokens.
- **Name the library in the build instruction** ("use Sonner for toasts, cmdk for the command menu") so the agent stops inventing defaults. When a stack has no library, follow `references/stacks.md` when it exists and the token rules here.
- **One standout motion moment per page.** Ten animated components on one page is the next AI look: everything glows, moves, and nothing stands out.

## Default library theme is its own AI look

shadcn/Radix defaults (same radius, same gray, same Inter) are as recognizable as a template. Restyle before shipping:

1. **Radius** to the style lock ladder (control / panel / pill; not the stock 0.5rem everywhere).
2. **Colour** from `palette.py` (`--main`, `--accent`, surfaces, three ink levels); never leave stock zinc/slate.
3. **Type** — the project's family and scale, weights 400/500/600.
4. Surfaces/hairlines from `details.md` §1; then check every state (hover, press, focus, disabled, loading, error, selected) in light and dark.

If the result still looks like the library's demo, the tokens didn't take. Change the three things above before changing components.

## What AI skips when it builds components by hand

| Component | Default AI failure | Required behavior |
|---|---|---|
| Toast | Stacks on top of each other, overlaps CTAs, vanishes before reading | Sonner-style: max 3 visible, newest on top, hover expands/keeps open, pause timer on hover/focus, swipe to dismiss, 4-6s, action/undo inside, `aria-live` |
| Drawer / bottom sheet | Just appears, no drag, no dismiss gesture | Vaul-style: 1:1 drag tracking from handle/anywhere not a control, detents (half/full), velocity flick to close, background dims/zooms slightly out, focus trap + restore, Esc closes |
| Command menu | Mouse-only or broken arrow keys, no fuzzy filter | cmdk-style: opens 120ms, fuzzy filter + highlighted matches, grouped results, arrow/Enter/Esc, shortcut hints, recents, empty state with suggestions |
| Number change | Jumps or re-lays out | NumberFlow-style: animated digit roll/crossfade on action-driven changes only, fixed width/tabular alignment, no count-up on first paint |
| Select / dropdown | Native arrow, no keyboard type-ahead, clipped near edges | Radix/Base UI: collision-aware flip, type-ahead, focus return, selected check, portal layer with shadow token |
| Tooltip / popover | Sticks, no delay, hover-only | 300-500ms first delay, instant adjacent, `aria-describedby`, Esc, never the only path on touch |
| Destructive dialog | Confirm-shaming, vague confirm label | Names the action and object ("Delete project"), danger only on the confirm, cancel is the default focus |

## AI surface components (`surfaces.md` §8)

Most component libraries predate AI products; build these from the product's own tokens using these specs:

- **Streaming response:** tokens render progressively with no layout jump; reserve height or keep the scroll anchored to the bottom until the user scrolls up, then show "Scroll to latest"; Stop generating is always available; Stop leaves the partial text.
- **Approval / permission card:** states the exact action, target, and consequence in one line; Approve (primary) + Deny (secondary) side by side; keyboard operable; destructive or external actions default to focus on Deny; after decision the card collapses to the recorded outcome ("Approved · 14:02").
- **Diff view:** filename, add/remove counts, line numbers, add (green tint + `+`) and remove (red tint + `−`) never color-only; expand/collapse context; Copy raw diff; summary line above ("3 files changed · +42 −7").
- **Agent run screen:** plan list with per-step status (queued / running / done / failed / waiting for approval), current step named, elapsed time, Pause/Stop, logs collapsed by default, result panel with the diff or artifacts; failed step has Retry and the error at the step.
- **Sources / citations:** numbered chips or inline pills linking to the source; tool use summarized as compact collapsible rows ("Searched 3 files", "Ran test") with status, not a raw log wall.
- **Agent session manager:** multiple sessions/threads live as toolbar tabs or a sidebar list with per-session status (waiting for you / running / done / in progress); one open session keeps its context; allow queued messages while running; surface suggestions and next-work prompts; summarize agent changes and require approval before applying.
- **Intent-first review diff:** group changes into logical topics/sections by intent, not alphabetical files; header leads with meaningful changed lines vs total PR size using a distinct cue (not the raw diff number) and labels when the view is a curated subset; the reviewer reads the story of the change first, then drills into files.
- **Named progress:** long work names its current step and position ("Generating 4 of 12 scenes"); never a mute spinner for multi-second tasks.
- **Empty chat:** 3-4 concrete starter prompts for this domain, each a real button that fills/sends; no generic "Ask me anything" chip row.

Use Beautiful UI or a comparable AI-component set as reference when building in React/Tailwind; copy the pattern, restyle with tokens, and keep one consistent icon set.

## Checklist before finishing

- [ ] No hand-built accessible primitive where foundations already solve it (or native `<dialog>`/`<details>` in static HTML)
- [ ] Toast, drawer, command menu, animated number follow the rows above (keyboard, focus restore, reduced motion, aria-live)
- [ ] Library default theme replaced: radius, colour, type, surfaces all from project tokens
- [ ] AI surface uses the component specs above; no fake logs, no sparkle/orb identity
- [ ] Agent sessions show status, queued messages and approval summaries; review diff groups by intent and labels curated subsets
- [ ] Long tasks name their current step/position instead of a mute spinner

- [ ] Library named in the build instruction; installed code is editable in-repo
- [ ] At most one standout animated component per page (signature move from `devices.md`)
