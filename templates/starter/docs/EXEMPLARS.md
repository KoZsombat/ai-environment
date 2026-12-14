# Exemplars

synced-at: -

The golden file for each pattern. Read the row before writing that pattern and follow the named file's structure, naming and seams. Copying the best existing code beats inventing a second convention.

Format: `pattern | golden file | why | verified-at`. `verified-at` is the commit in which the golden file's change passed `sh verify.sh` and review; a row without that sha is rejected. `synced-at` is the commit the table was last checked against: set it to `git rev-parse HEAD` when you promote a row.

A pattern with no row is one question, not a refusal: ask which existing file the change should follow, then record `Exemplar: <pattern> -> <file>` or `Exemplar: none, asked` in the spec log before writing code.

Promote after the change is proven: verify green, review passed, then add the row with that commit as `verified-at`.

Prune when a row rots. `stale: <file>` means the golden file changed after `synced-at`: re-read it and either promote the new shape with a new sha or remove the row. A vanished file is a row to delete. Staleness warns; it never fails the build.

| pattern | golden file | why | verified-at |
| --- | --- | --- | --- |
