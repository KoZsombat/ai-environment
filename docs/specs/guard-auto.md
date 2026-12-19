# Guard auto profile follows omp yolo
Status: done
Tracker: none

## Change brief
- Problem: `omp-auto` enables yolo and `eval`, but the guard still denies `eval` shell helpers and asks for pushes and PRs.
- Current behavior: policy always denies eval shell helpers and treats every approval-class command as ask/deny in both profiles.
- Proposed approach: in `auto`, allow eval shell helpers and task-safe git/PR operations; keep secrets, default-branch pushes, history rewrites and destructive/prod actions blocked.
- What could break: an auto session can now push an agent branch, open or merge a PR, and run shell helpers from eval without a guard prompt.

## Problem

`extras/omp/profiles/auto.yml` sets `approvalMode: yolo` and `approval.eval: allow`, and
`omp-auto` exports `OMP_GUARD_PROFILE=auto`. The guard ignores that grant: `policy.js` always
denies eval shell helpers and always asks for every push and PR command. A yolo session
therefore still stops on exactly the commands it was launched to run unattended.

## Outcome

With the auto profile active, a branch push (including `--force-with-lease`), `gh pr
create/edit/merge`, `gh workflow run`, `gh api` write and an eval shell helper run without a
guard prompt. The normal profile still asks and denies headless runs. Secrets, `.env` access,
writes outside the project, pushes to `main`/`master`, plain force-push/history rewrite and
tag/release/publish/deploy/migration/destructive actions stay blocked or prompted in both
profiles.

## Decided

- `auto` resolves the approval class to `allow` only for task-safe external actions: explicit
  non-default branch `git push` (including `--force-with-lease`), `gh pr create/edit/merge`,
  `gh workflow run` and `gh api` writes. Other approval-class commands keep their ask/deny
  behavior in `auto`.
- Hard denies in both profiles: secret paths, `.env` access, writes/destructive commands
  outside the project root, pushes targeting `main`/`master` (including `HEAD:main` and
  branch deletion), plain `--force`/history rewrite, tag pushes, `gh release`, publish
  (`npm`, `docker`), `terraform`, `kubectl`, migrations and `rm -rf` on an absolute path.
- In `auto`, `eval` shell helpers are allowed, but the code is still scanned for secret access
  and hard-denied commands; `normal` keeps the deny.
- The omp adapter selects `auto` when `OMP_GUARD_PROFILE=auto` or the omp CLI carries `--yolo`,
  `--auto-approve` or `--approval-mode yolo`. A config-file-only `approvalMode: yolo` is not
  visible to the hook and stays normal; the launcher env is the supported signal.
- The Claude Code adapter keeps its existing normal/auto fixture behavior; no new runtime
  detection there.
- `docs/decisions.md` records this as the reversal of the 2026-12-13 "no profile downgrades
  the approval list" decision.

## Non-goals

- No sandbox, syscall filtering or network policy.
- No parsing of `~/.omp/agent/config.yml` for `approvalMode`.
- No new dependencies or changes to the fixture format.

## Constraints

- Dependency-free Node ESM, Node 20+.
- `decide(event)` stays the single policy entry; adapters own no rules.
- Existing normal-profile fixtures must keep their results.
- Update `extras/README.md`, `docs/security.md` and `rules/global.md` to match the policy.

## Vocabulary

- `auto` profile: the guard profile selected by `OMP_GUARD_PROFILE=auto` (or omp yolo flags).
- `normal` profile: the ask-first default.

## Tasks

- [ ] Update `extras/guard/policy.js`: parse push refspecs and classify auto-safe vs
      always-blocked approval commands; allow eval shell helpers only in `auto`.
- [ ] Update `extras/omp/hooks/pre/guard.js` to select `auto` from env or CLI yolo flags.
- [ ] Add and update fixtures in `extras/guard/fixtures/cases.jsonl` for auto eval, branch
      push, force-with-lease, PR create/merge, default-branch/force/tag push and publish.
- [ ] Update `extras/README.md`, `docs/security.md`, `rules/global.md` and append the reversal
      decision to `docs/decisions.md`.
- [ ] Run both guard suites and `sh verify.sh`.

## Verify

ACCEPT: node --test extras/omp/hooks/pre/guard.test.mjs extras/claude-code/hooks/pre/guard.test.mjs

Also: `sh verify.sh`; manual check with `omp-auto` that a branch push and eval shell run
without a guard prompt and a `main` push still blocks.

## Open questions

- (none)
