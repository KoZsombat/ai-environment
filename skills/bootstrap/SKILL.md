---
name: bootstrap
description: Start a new repo from the vendored golden starter: copy it, name the project, commit once and pass the day-zero gates. Use for an empty directory, not an existing codebase.
---

# bootstrap

Turn an empty directory into a repo that carries the operating layer on day zero: a glossary, an empty exemplar table, a decision log, a security policy, a constraints file, a spec folder, one test, one CI workflow and one verify command. The starter is vendored; this skill copies it and nothing else.

> Original to this repo. The starter's shape follows `rules/repo-AGENTS.md`, `loop`, `verify` and `code-review`; see `NOTICE.md`.

## 1. Refuse to overwrite

The target must be an empty directory, or no directory at all. If anything but `.git` is in it, stop and show the first entry; an existing codebase gets the rules added by hand, never a copy over its files. Do not clone, fetch or download the starter: it ships with this kit at `templates/starter/`, next to `templates/init.sh`.

## 2. Copy and name it

```text
sh templates/init.sh <target-dir> "<Project name>"
```

It refuses a non-empty target, copies the starter, replaces `__PROJECT__` in `AGENTS.md`, `README.md` and `scripts/manual-steps.sh`, and marks the scripts executable. If `templates/init.sh` is missing, say so and stop: do not reconstruct the starter from memory, and never fetch one.

Then ask for one sentence about what the project does, and write it into `README.md` and `AGENTS.md` in place of the placeholder line. Fill the stack line only when the stack is already decided; leave it as the angle-bracket text otherwise. Keep `autonomy: L1` unless the user asks for more; L4 stays human.

## 3. First commit

```text
git -C <target> init
git -C <target> add -A
git -C <target> commit -m "chore: bootstrap <Project name>"
```

One commit, no amend chain, no hook install. If the machine has no git identity, say so and hand the commit to the user rather than inventing one.

## 4. Day-zero gates

```text
sh <target>/verify.sh
```

It checks that the memory files exist, every shell script parses, the exemplar table is well formed, the starter's own tests pass, and `AGENTS.md` declares an `autonomy:` level. Paste the output. If it fails, fix the copy; do not weaken the check.

## 5. Hand over the manual steps

Print the path `scripts/manual-steps.sh` and its numbered steps, and tell the user to run them. Never run it, never edit a secret into it, never read a secret back into the transcript. The steps that stay manual: the remote, branch protection, two-factor authentication, CI secrets, dashboards.

## 6. Stop at the starter

This is a scaffold, not a codebase generator. No app code, no second CI job, no lint rules, no framework choice, no imports from another project. When there is an app to prove, add the project's commands to `AGENTS.md` and `verify.sh` and keep the same entry point.

The exemplar table starts empty on purpose. The first row is promoted only after a real change passed `sh verify.sh` and review; record that commit in `verified-at`. Guessing a golden file on day zero teaches the next agent a shape nobody has run.

## Before you finish

- The target was empty, and one commit exists.
- `sh <target>/verify.sh` exits 0 with the output pasted.
- `AGENTS.md` declares the autonomy level and the policy files are present.
- The placeholder line is replaced with the project's one sentence.
- `scripts/manual-steps.sh` was printed, not executed.

## Output

```text
## Target    path, empty at start
## Commit    sha, one commit
## Gate      sh verify.sh -> exit code
## Manual    path, steps printed, not run
## Skipped   stack decisions the user must make
```

Related: `create-verification-skill` (fallback: seed `docs/feature-map.md` by hand with one row per feature), `tdd` (fallback: write the first failing test yourself), `verify` (fallback: run the project's own commands and paste the output)
