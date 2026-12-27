# Accessibility audit checklist

Whole-repo accessibility audit of the UI surface. Stack-neutral: inspect the rendered markup, styles and interaction behavior the project ships. Each finding carries failure path, severity, `file:line` and proving check.

## Semantics and structure
- Landmarks, headings and list structure match the content hierarchy.
- Interactive controls are real controls, not clickable containers with no role or label.
- Form inputs have programmatic labels, hints and error text tied to the field.

## Keyboard and focus
- Every interactive path works from the keyboard; no keyboard trap.
- Focus order follows reading order; focus is visible and moves logically on route or dialog changes.
- Custom widgets implement the expected key behavior and state.

## Perception
- Text and control contrast meets the chosen target; color is never the only signal.
- Images, icons and media carry text alternatives or explicit decorative marking.
- Motion respects reduced-motion preference; content reflows without loss.

## Assistive output and state
- Live regions and status messages announce dynamic changes.
- Dialogs and menus expose name, role, state and focus containment.
- Errors are exposed to assistive technology and point to the field.

## Proving checks
- Run the repo's accessibility engine or linter; record command, exit code and rule ID.
- A finding names `file:line`, severity, the user path and the cheapest check (engine rule, DOM assertion or manual keyboard step).
- Anything unproven is listed with the user path and check that would prove it.
