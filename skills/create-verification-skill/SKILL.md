---
name: create-verification-skill
description: Generate a project-local verification skill and a feature map that drive the real app as a user. Use when a repo has no scripted way to prove behavior.
---

# create-verification-skill

Every project needs a scripted way to drive the real app and prove behavior: launch it, exercise a feature the way a user would, capture evidence. This skill generates that as a project-local skill tailored to the repo, plus the feature map the verification step looks for.

Write the output for the next agent, not for a human: it will be read cold, mid-task, by an agent that has never seen the app.

> Adapted from [pstack](https://github.com/cursor/plugins/blob/67f6abcbeaa4b549c30f7fd7074424b3f747dcab/pstack/skills/create-verification-skill/SKILL.md), MIT, (c) Lauren Tan. Changes: runtime-neutral paths, `docs/feature-map.md`, portable driver choices.

Related: `verify` (fallback: work `docs/feature-map.md` as the evidence checklist)

## 1. Interview the repo, not the user

Answer from the codebase; ask only what you cannot observe.

- **Surface:** what a user touches. Web UI, CLI or TUI, desktop app, API, mobile, library. Pick the primary one.
- **Run:** the repo's own dev command, ports, env vars, seed data, auth.
- **Drive:** existing harness first: browser tests, expect scripts, PTY helpers, curl-able endpoints, a debug port. Then a generic recipe: a browser or Chrome DevTools Protocol for web, a PTY or tmux session for CLI/TUI, plain HTTP for a service.
- **Observe:** screenshots, terminal transcripts, response bodies, logs, exit codes, rows written.
- **Isolate:** can two instances run side by side? If not, say so in the generated skill; refusing to double-drive beats corrupting a session.

If the app does not build or start as-is, report that before generating. A skill written against a broken base teaches wrong steps.

## 2. Generate the skill

Write to the project's skills directory as `verify-<app>/SKILL.md`, with `name` and a `description` naming the app, the surface and when to reach for it. Sections, all grounded in what you found:

- **Launch:** the exact command and how to tell it is ready (a log line, a prompt, a route). Usable from an empty data dir, including migrations and seed. Include teardown.
- **Doctor:** one read-only check that answers "is this instance worth driving": process up, right build, port owned by us, auth valid.
- **Drive:** the harness recipe with real selectors, commands and prompts from this repo. Prefer stable handles over coordinates and tab order.
- **Evidence:** what to capture and where. Exercise the real user path, not a test-only setter. Capture the action and the resulting state. Check side effects, not just the screen. Mocks only where production already isolates the external system.
- **Cleanup:** kill what you started, never by process name. Remove instances and scratch state, never the evidence.
- **Helpers:** any shipped script is executable and its invocation is in the body.

Do not leave placeholders. A reader should be able to run the skill without reverse-engineering it.

## 3. Seed the feature map

Write `docs/feature-map.md`: one row per user-facing feature, starting with the top 3 to 5 from routes, commands, menus or docs.

```markdown
# Feature map: <app>

synced-at: <sha>

| Feature | Paths | How a user reaches it | How to drive it | Evidence that proves it |
| --- | --- | --- | --- | --- |
```

Set `synced-at` to the output of `git rev-parse HEAD` when you write the map, before committing it. `Paths` holds comma-separated repo-relative files or directories the feature lives in; `-` means no mapped path. Then copy [references/check-feature-map.sh](references/check-feature-map.sh) to the project's `scripts/check-feature-map.sh`; it reads both and reports drift.

Add a `## Gotchas` note per feature when seed data lacks a precondition. Never weaken a journey to make it pass. The map is the repo's maintained verification source; one convenient entry point is not the whole feature.

## 4. Prove the generated skill

Run its own instructions once end to end: launch, doctor, drive one mapped feature, capture evidence, clean up. After cleanup, confirm the evidence still exists at the named location. Fix what fails and rerun cleanup after every failed attempt.

A generated skill that was never executed is a draft. If you proved it in a stand-in for the real target, list every setup step the stand-in did that the target will not.

## 5. Maintain the map

When the app changes, the map drifts. Run `scripts/check-feature-map.sh`; each `stale:` line names a changed mapped path.

1. Re-drive each stale row through its listed path and evidence. Fix its `Paths` cell and evidence to match the code.
2. Re-run the check until it prints nothing.
3. Set `synced-at` to the current `git rev-parse HEAD`, before committing.

Never delete a row or a path just to silence the warning. A feature removed on purpose is confirmed with the user and recorded in the map's Gotchas. Staleness is a warning, not a failed rung: the verification step reports it and still completes.

## Output

```text
## Skill     path, sections grounded
## Map       path, feature rows
## Proof     launch, drive, evidence, cleanup results
## Gaps      what could not be driven, and why
```

Reference: [references/feature-map-example.md](references/feature-map-example.md).
