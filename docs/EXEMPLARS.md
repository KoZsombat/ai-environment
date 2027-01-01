# Exemplars

synced-at: aa20361

The golden file for each pattern. Read the row before writing that pattern and follow the named file's structure, naming and seams. Copying the best existing code beats inventing a second convention.

Format: `pattern | golden file | why | verified-at`. `verified-at` is the commit in which that file's change passed `sh verify.sh` and `code-review`; a row without that sha is rejected by the starter's `scripts/check-exemplars.sh`. `synced-at` is the commit the table was last checked against.

A pattern with no row is one question, not a refusal: ask which existing file the change should follow, then record `Exemplar: <pattern> -> <file>` or `Exemplar: none, asked` in the spec log before writing code.

Promote after the change is proven: verify green, review passed, then add the row with that commit as `verified-at`. Prune when a row rots: `stale: <file>` means the file changed after `synced-at`, so re-read it and either promote the new shape or remove the row. Vanished files are rows to delete. Staleness warns; it never fails a build.

| pattern | golden file | why | verified-at |
| --- | --- | --- | --- |
| skill body | `skills/verify/SKILL.md` | source line, one job, numbered steps ending on a criterion, evidence names | `f391142` |
| original skill | `skills/split-build/SKILL.md` | `> Original to this repo.`, a serial fallback for every fan-out | `40d45b4` |
| install smoke test | `dev/tests/install-test.sh` | a throwaway HOME, one assertion per installed artifact, no network | `40d45b4` |
