# Extras

Optional runtime-specific files. The portable skills do not depend on them.

## Guard

One policy, `guard/policy.js`, drives two thin adapters:

- `omp/hooks/pre/guard.js` for omp.
- `claude-code/hooks/pre/guard.js` for Claude Code `PreToolUse`.

`decide(event)` returns `allow`, `ask` or `deny`. Both adapters translate that
result into their runtime's hook protocol; neither owns a rule. When the runtime
cannot prompt, an `ask` degrades to a `deny` that prints the exact command.

Always denied, in every profile:

- secret paths: `.env*` (the only exception is the `.env.example` basename; every other `.env*` name stays denied), `*.pem`, `*.key`, `id_rsa*`, `.npmrc`, `.netrc`, `credentials*`
- shell access to `.env*` except the `.env.example` basename

In the `normal` profile, ask first (deny when headless):

- every `git push`, `eval` shell helpers and every approval-class command
- `gh pr create`/`gh pr edit`/`gh pr merge`/`gh release`, `gh workflow run`, `gh api` writes
- `npm publish`, `docker push`
- `terraform apply|destroy`, `kubectl apply|delete`
- migrations: `prisma migrate`, `alembic upgrade`, `flyway migrate`, `db-migrate up`
- `rm -rf` with an absolute path
- writes outside the project

In the `auto` profile (`OMP_GUARD_PROFILE=auto`, `--yolo`, `--auto-approve` or
`--approval-mode yolo`), allow without a prompt:

- `eval` shell helpers (still scanned for secrets and the blocks below)
- an explicit non-default branch `git push`, including `--force-with-lease`
- `gh pr create`, `gh pr edit`, `gh pr merge`, `gh workflow run`, `gh api` writes

Still denied in `auto`: pushes to `main`/`master`, plain `--force`, branch delete,
tag push, and pushes without an explicit branch. Other approval-class commands and
writes/destructive commands outside the project ask when a UI exists and block
headless. `git reset --hard` and other local destructive commands inside the
project are denied in `normal` and allowed in `auto`.

The tests for both adapters are driven by `guard/fixtures/cases.jsonl`; add a
JSON line there to lock in a new pattern, then run
`node --test extras/omp/hooks/pre/guard.test.mjs extras/claude-code/hooks/pre/guard.test.mjs`.
It is a guard, not a sandbox: an approved program still runs with your shell's access.

Install both guards, their policy and the launchers with the main installer:

```bash
sh install.sh ~/.omp/agent/skills
```

The omp guard lands at `~/.omp/agent/hooks/pre/guard.js` with the policy at
`~/.omp/guard/policy.js`. The Claude Code guard lands at
`~/.claude/agent/hooks/pre/guard.js` with the policy at `~/.claude/guard/policy.js`;
the installer prints the `PreToolUse` snippet for `~/.claude/settings.json` and
never edits settings. Install only the extras, with no skills target, for either
runtime:

```bash
sh install.sh --no-skills             # both guards and launchers
sh install.sh --no-skills --no-claude # omp only
sh install.sh --no-skills --no-omp    # Claude Code only
```

Remove the installed files to disable a guard.

## omp approval profiles

The two approval profiles change permissions only; the shared `context.yml` overlay changes context handling in both launchers; skills, rules, models and MCP stay shared.

- `context` is loaded by both launchers and the same `compaction.experimentalContextManagement: true` is set in the global config (`~/.omp/agent/config.yml`), so plain `omp` also keeps a persistent context note and recent tool units instead of the whole transcript, with no threshold cap. The agent refreshes a few-line note after each result per `rules/global.md`.
- `normal` is the global config plus the context overlay: `yolo` plus the existing `bash.patterns` and `restrictedFolders`. It asks before destructive and external commands, `eval`, and writes outside the project root.
- `auto` sets `approvalMode: yolo`, empties `bash.patterns` except four env-dump denies, and empties `restrictedFolders`; it allows `eval` and subagents. It runs commits, deletes, installs, branch pushes and PR operations without asking. It loads on top of the context overlay. The guard blocks `.env*` (only `.env.example` is allowed) and key material, default-branch/history-rewrite pushes; writes outside the project root, destructive commands aimed outside and the remaining approval actions ask when a UI exists and block otherwise.

Arrays replace rather than append, so `auto.yml` replaces the global patterns and folder list instead of extending them.

Install the profiles and launchers with the main installer, or copy them by hand:

```bash
sh install.sh ~/.omp/agent/skills

# manual equivalent
mkdir -p ~/.omp/profiles ~/.local/bin
cp extras/omp/profiles/*.yml ~/.omp/profiles/
cp extras/omp/bin/omp-normal* extras/omp/bin/omp-auto* ~/.local/bin/
chmod +x ~/.local/bin/omp-normal ~/.local/bin/omp-auto
cp extras/omp/hooks/pre/guard.js ~/.omp/agent/hooks/pre/guard.js

# skip the omp extras
sh install.sh ~/.omp/agent/skills --no-omp
```

Launch `omp-normal` for ask-first and `omp-auto` for no prompts. A plain `omp` uses the global config, which also enables the notes-backed context; the launchers pass `--config` only for the kit's overlays, so they keep the installed skills and config instead of isolating a named profile.

`omp-auto` exports `OMP_GUARD_PROFILE=auto`. The profile denies env dumps with four `bash.patterns`; the guard blocks `.env*` reads except `.env.example`, key material, default-branch/history-rewrite pushes and allows the task-safe actions above. In auto, writes outside the project root, destructive commands outside it and the remaining approval actions ask when a UI exists; without one they are blocked.
