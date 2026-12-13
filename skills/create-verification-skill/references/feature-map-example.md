# Feature map example

> Adapted from [pstack](https://github.com/cursor/plugins/blob/67f6abcbeaa4b549c30f7fd7074424b3f747dcab/pstack/skills/create-verification-skill/references/feature-map-example/), MIT, (c) Lauren Tan.

One file or one table, from the user's point of view. Keep the map short enough that an agent reads it before driving.

## Index

```md
# Feature map: <app>

| Feature | How a user reaches it | How to drive it | Evidence that proves it |
| --- | --- | --- | --- |
| Settings | sidebar > Settings | click `Settings`, change theme, reload | screenshot, theme persists |
| Export CSV | report page > Export | open a report, click Export, read the file | file rows match the table |
| Create todo | home > input | type a title, submit | row appears, API returns 201 |
```

## Per-feature file

Use one file when the driving steps are longer than a table cell.

```md
# Export CSV

## Sub-features

- Export the current report.
- Export respects the active columns and order.

## How to get to it (user POV)

Report page -> Export button.

## Driving it with <harness>

1. Seed a report with 3 rows.
2. Open `/reports/42`.
3. Click `Export`.
4. Read the downloaded file.

## Evidence

- Screenshot of the report before export.
- The downloaded file, with the 3 rows in table order.
- Network response 200 and a `content-disposition` header.

## Gotchas

- The empty state has no Export button; seed a row first.
- The download path is the browser's download dir, not the repo.
```

## Rules

- Exercise the real user path, not a test-only endpoint or a setter.
- Capture the action and the resulting state, not only the final screen.
- Check a side effect: a row, a file, a message, a log line.
- When a journey fails because a precondition is missing, record the failure and the reason in Gotchas. Do not weaken the journey.
