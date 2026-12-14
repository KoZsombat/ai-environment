# T3 Guardrails: one policy, two runtimes, prod in the deny list
Status: ready
Tracker: issue #1, child TBD

## Change brief

The guard becomes one policy function, `decide(event)`, in `extras/guard/policy.js`; the
existing omp hook and a new Claude Code PreToolUse hook become thin adapters. Both test
suites loop over `extras/guard/fixtures/cases.jsonl`, so a new pattern is one fixture.

New approval class, denied by default and only an interactive yes may run it: `git push`,
`gh pr create`, `npm publish`, `docker push`, `gh release`, `terraform apply|destroy`,
`kubectl apply|delete`, database migrations, and `rm -rf` with an absolute path. With a UI
the guard asks; without one it blocks and prints the exact command. No profile or
environment variable turns these into allows. Secrets, `.env` access and `git reset --hard`
keep today's behavior.

Either adapter installs on its own: `install.sh --no-skills` copies the guard, its policy
and the launchers without needing a skills target, and prints the Claude Code settings
snippet instead of editing settings. `verify.sh` runs both fixture-driven suites.

What could break: the current omp cases move into fixtures and must keep their results; a
missed pattern is a silent hole, so the fixtures are the review surface; a Claude Code hook
that prints anything but one JSON object breaks the tool call it inspects.

## Problem

The guard blocks secrets and some destructive git commands, but nothing stops an unapproved
`git push`, an opened PR, a publish, a migration or a production deploy. The policy exists
only inside omp's adapter, so Claude Code has no equivalent and the two cannot share cases.

## Outcome

In either runtime, `git push` and `gh pr create` ask first, and headless runs block with the
command printed. Every prod pattern on the list behaves the same. One fixture set proves both
adapters, and `sh verify.sh` fails if either suite regresses.

## Decided

- One `decide(event)` in `extras/guard/policy.js` returns `{ action, rule, reason }` with
  `action` one of `allow`, `ask`, `deny`; adapters own no policy.
- Event shape: `{ tool, input, cwd, ui, profile }`. `tool` is normalized lowercase
  (`read|write|edit|glob|grep|bash`); `ui` says the runtime can prompt; `profile` is
  `normal|auto`.
- `decide` demotes `ask` to `deny` when `ui` is false, so headless blocking is policy, not
  adapter code.
- Approval rules: `git push`, `gh pr create`, `npm publish`, `docker push`, `gh release`,
  `terraform apply`, `terraform destroy`, `kubectl apply`, `kubectl delete`, migrations
  (`prisma migrate`, `alembic upgrade`, `flyway migrate`, `db-migrate up`) and `rm -rf`
  targeting an absolute path.
- The omp profile no longer affects the approval class; it still decides only the local
  destructive and outside-project cases. No environment variable disables or downgrades it.
- Reasons name the rule and the exact command, so a deny is self-explanatory.
- omp adapter: `allow` returns nothing, `deny` returns `{ block, reason }`, `ask` calls
  `ctx.ui.confirm` and blocks on refusal.
- Claude Code adapter: reads the PreToolUse JSON on stdin, writes one JSON object on stdout
  with `permissionDecision` `allow|ask|deny`, exits 0 always, and puts the command in
  `permissionDecisionReason`. A runtime that cannot prompt resolves an `ask` to a deny, which
  still prints the reason.
- Fixtures carry `name`, `tool`, `input`, `cwd`, `ui`, `profile`, `expect.action` and, where
  the command must be shown, `expect.command`.
- Install: `--no-skills` skips skills and attribution and installs only the extras; the
  Claude settings snippet is printed, never written.
- `verify.sh` runs both suites when `node` exists, as it does for the omp suite today.

## Non-goals

- No sandbox, syscall filtering or network allowlist; the guard runs before a tool, not
  around it.
- No secret scanning of file contents or tool output, only paths and commands.
- No post-tool hooks, no editing of runtime settings files, no Windows-specific adapter.

## Constraints

- Dependency-free Node ESM (Node 20+). No new packages, no build step.
- Keep `extras/omp/hooks/pre/guard.js` as the omp entry with its default export; it must keep
  working from `~/.omp/agent/hooks/pre/guard.js`.
- Add `extras/claude-code/hooks/pre/guard.js`; both adapters import
  `../../../guard/policy.js`. Install copies `policy.js` to `<runtime-root>/guard/policy.js`
  so that relative import holds after install.
- `tests/install-test.sh` gains a `--no-skills` case in a throwaway `HOME`.
- Skills, the README skill table and `rules/` stay untouched; `extras/README.md` and
  `docs/security.md` describe the new list.
- Existing omp cases must keep their results; `OMP_GUARD_PROFILE=auto` still allows local
  destructive commands inside the project.

## Tasks

- [ ] Split the existing rules into `decide(event)` in `extras/guard/policy.js`; the omp
      suite still passes the current cases through it.
- [ ] Add the shared fixtures for the current cases, push, PR, `.env`, reset, every prod
      pattern and the allow cases (`git status`, `npm test`, `terraform plan`, `docker build`,
      `rm -rf dist`).
- [ ] Rewire `extras/omp/hooks/pre/guard.js` to call `decide`, map `ask` to
      `ctx.ui.confirm`, and drive `guard.test.mjs` from the fixtures.
- [ ] Add `extras/claude-code/hooks/pre/guard.js` with its fixture-driven test: deny prints
      the command, `ask` is emitted when a prompt is possible.
- [ ] Add `install.sh --no-skills`, the install test case, the Claude settings snippet print,
      and both suites in `verify.sh`.

## Verify

ACCEPT: node --test extras/omp/hooks/pre/guard.test.mjs extras/claude-code/hooks/pre/guard.test.mjs && grep -q 'extras/claude-code' verify.sh

Also: `sh tests/install-test.sh` for the `--no-skills` path; `sh verify.sh`; manual check in a
real Claude Code session that `git push` and `npm publish` are denied or asked with the
command visible.

## Open questions

- (none)
