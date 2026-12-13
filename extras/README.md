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
