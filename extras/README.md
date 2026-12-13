# Extras

Optional runtime-specific files. The portable skills do not depend on them.

## omp guard

`omp/hooks/pre/guard.js` blocks secret reads, destructive shell commands, and writes outside the project when there is no UI to ask.

Install it into the omp agent directory:

```bash
mkdir -p ~/.omp/agent/hooks/pre
cp extras/omp/hooks/pre/guard.js ~/.omp/agent/hooks/pre/guard.js
```

Restart omp. Remove the file to disable it. It is a guard, not a sandbox: an approved program still runs with your shell's access.

## omp approval profiles

Two profiles change permissions only; skills, rules, models and MCP stay shared.

- `normal` is the global config: `yolo` plus the existing `bash.patterns` and `restrictedFolders`. It asks before destructive and external commands, `eval`, and writes outside the project root.
- `auto` sets `approvalMode: yolo`, empties `bash.patterns` except four env-dump denies, and empties `restrictedFolders`; it allows `eval` and subagents. It runs commits, deletes, installs and publishes without asking. The guard blocks `.env` and key material; writes outside the project root and destructive commands aimed outside ask when a UI exists and block otherwise.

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

Launch `omp-normal` for ask-first and `omp-auto` for no prompts. A plain `omp` is normal. The launchers pass `--config` only where a profile differs, so they keep the installed skills and config instead of isolating a named profile.

`omp-auto` exports `OMP_GUARD_PROFILE=auto`. The profile denies env dumps with four `bash.patterns`; the guard blocks `.env` reads and key material. Writes outside the project root and destructive commands outside it ask when a UI exists; without one they are blocked.
