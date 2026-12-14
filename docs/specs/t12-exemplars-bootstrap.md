# Exemplars and greenfield bootstrap
Status: ready
Tracker: issue #1, child TBD

## Change brief

Agents will read the project's `docs/EXEMPLARS.md` before writing a pattern: `grill-me`, `tdd` and `loop` name the exemplar they follow in the spec or task log, and stop to ask when no analogue exists. `code-review` reports a deviation as a Standards finding, not a hard failure.

A new `bootstrap` skill copies the vendored `templates/starter/` into an empty directory, substitutes the project name, makes the first commit and runs the day-zero gates. Work it cannot do (remote, branch protection, MFA, dashboards, secrets) becomes `scripts/manual-steps.sh` that the user runs; the agent never executes it or sees a secret.

Multi-context repos resolve their glossary through `docs/CONTEXT-MAP.md`; single-context repos keep `docs/CONTEXT.md`.

Risks: a stale exemplar teaches old code, so memory files carry `synced-at` and stale rows warn; a rotting template is caught by instantiating it in the test; the stop could annoy on tiny edits, so the check is scoped to a new or changed pattern, and a repo with no docs gets one question, not a refusal.

## Problem

The agent invents patterns instead of copying the best existing code, and a new repo starts without a glossary, exemplars, gates or a way to prove its first commit.

## Outcome

- In a repo with `docs/EXEMPLARS.md`, a changed pattern is implemented in the named golden file's structure and the spec log records `Exemplar: <pattern> -> <file>`.
- With no analogue, the skill asks one question before inventing anything.
- `code-review` names each deviation from the cited exemplar.
- `bootstrap` produces a repo whose first commit passes its own `sh verify.sh`; manual steps exist as an unrun script.
- A monorepo resolves the nearest context through `docs/CONTEXT-MAP.md`; a stale map or exemplar row warns, never blocks.

## Decided

- `bootstrap` is a new small original skill; `create-verification-skill` stays unchanged.
- The golden starter is vendored in `templates/starter/`; bootstrap copies it, never fetches it, and refuses a non-empty target.
- Starter contents: `AGENTS.md`, `README.md`, `.gitignore`, `docs/CONTEXT.md`, `docs/decisions.md`, `docs/specs/`, `docs/EXEMPLARS.md`, `tests/`, lint config, one CI workflow, `verify.sh`, `scripts/manual-steps.sh`.
- `docs/EXEMPLARS.md` header is `synced-at: <sha>`; the table is `pattern | golden file | why | verified-at`.
- A file is promoted only after its change passed `verify` and `code-review`; the row records that commit. Prune flags a row whose file changed after `synced-at` or vanished (warn, not fail).
- Exemplar lookup is lazy and only for a new or changed pattern; a missing file is one question, not a prerequisite.
- The no-analogue answer is recorded as `Exemplar: none, asked` in the spec log before code is written.
- `docs/CONTEXT-MAP.md` rows are `path | context file | why`; the longest matching path wins and the map supersedes `docs/CONTEXT.md` when present.
- Manual steps are written to the new repo, never executed; the script reads secrets from the user's environment and is safe to commit.
- Staleness warns; it does not fail a build, matching the feature-map rule.

## Non-goals

- Router, auto-routing, session hooks or automatic exemplar lookup.
- The optional architecture health scan; revisit after T12 ships.
- CI generation beyond the starter's one workflow; lint rules and codebase transformation stay with ShipLARP.
- Copying exemplars between repos, or fetching a starter over the network.
- Changing `verify` or `create-verification-skill`.

## Constraints

- Depends on T8: skill cap raised to 26, and the no-prerequisite check in `tests/skills-test.sh`.
- Skill bodies stay at 150 lines, descriptions at 35 words, no new dependency, no network at install or bootstrap.
- `tdd`, `verify` and `code-review` still work alone in a repo with no `docs/` state.
- Bootstrap stays inside D6: it bootstraps from the golden starter and nothing more.
- Extracting the starter and the first exemplars from the user's best project is a manual prerequisite. Until it lands, `templates/starter/` is a minimal scaffold with the same gates and an empty exemplar table.
- Each task starts by adding its deterministic case to `tests/t12-test.sh` or its model case to `eval/cases.jsonl`; only the deterministic set is in the ACCEPT.

## Tasks

- [ ] T12.1 Vendor `templates/starter/` with the listed files and day-zero gates; add the template case to `tests/t12-test.sh`: copy to an empty dir, commit, `sh verify.sh` exits 0, a second copy into a non-empty dir is refused. Check: `sh tests/t12-test.sh --case template`.
- [ ] T12.2 Add `bootstrap` (original, ≤150 lines), its README row and its NOTICE `## Original skills` entry: copy, substitute name, `git init`, one commit, run the gates, print `scripts/manual-steps.sh` and never run it; the test asserts the script is executable, starts `set -eu`, and contains no secret-like assignment. Check: `sh tests/t12-test.sh --case bootstrap`.
- [ ] T12.3 Add `docs/EXEMPLARS.md` format, promotion and prune to the starter; the test builds a fixture row, passes it, changes the golden file and asserts a stale warning, and rejects a row without a verify/review sha. Check: `sh tests/t12-test.sh --case exemplars`.
- [ ] T12.4 Wire lazy reads and the name-or-stop rule into `grill-me`, `tdd` and `loop`, each with a one-line standalone fallback and only a Related mention; add eval cases `t12-exemplar-followed` and `t12-no-analogue`. Check: `AGENT_CMD=<agent> sh eval/run.sh --case t12-exemplar-followed --case t12-no-analogue`.
- [ ] T12.5 Add the `code-review` Standards deviation check and `docs/CONTEXT-MAP.md` resolution (longest path wins) to `grill-me`, `tdd` and `loop`; tests cover map resolution and a diff that deviates from its cited exemplar. Check: `sh tests/t12-test.sh --case context-map` and the `t12-review-deviation` eval.

## Verify

ACCEPT: sh tests/skills-test.sh && sh tests/t12-test.sh

Also: `AGENT_CMD=<agent> sh eval/run.sh --case t12-exemplar-followed --case t12-no-analogue` and `--case t12-review-deviation`, on demand; `sh verify.sh`; install the starter in a throwaway directory and read its first commit.

## Open questions

- (none)
