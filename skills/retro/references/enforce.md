# retro enforce mode

Turn one repeated mistake class into a committed rule that fails on the
original bad diff and passes on the fixed tree. Read this when section 2 of
`SKILL.md` chooses level 2 (types or a check) and the class has a mechanical
shape: a forbidden call, import, pattern or command.

The deterministic half runs offline:

```sh
python3 skills/retro/references/retro-enforce.py detect .
python3 skills/retro/references/retro-enforce.py author --repo . --slug <slug> \
  --pattern '<regex>' --replacement '<file|symbol|command>' [--message '<text>']
python3 skills/retro/references/retro-enforce.py prove --repo . --check '<command>' [--rev HEAD]
python3 skills/retro/references/retro-enforce.py record --file docs/mistakes.md
python3 skills/retro/references/retro-enforce.py reflect --changed <path>
```

`detect` prints evidence, `author` writes the rule and seeds the baseline,
`prove` replays the diff, `record` validates the table, `reflect` only prints.

## Detection

Detection covers four stacks. For any other stack, `detect` prints the tool
name and `action: stop`: report that tool, configure nothing.

| Stack | Config marker | Linter | No config found |
| --- | --- | --- | --- |
| JS/TS | `eslint.config.*`, `.eslintrc*`, `"eslint"` in `package.json` | eslint | propose eslint |
| JS/TS | `biome.json`, `biome.jsonc` | biome | - |
| Python | `[tool.ruff]` in `pyproject.toml`, `ruff.toml`, `.ruff.toml` | ruff | - |
| Python | `.flake8`, `[flake8]` in `setup.cfg` or `tox.ini` | flake8 | propose ruff |
| Go | `go.mod` | `go vet` | - |
| Go | `.staticcheck.conf` | staticcheck | - |
| Rust | `Cargo.toml` | clippy | - |
| Other | any marker (`Gemfile`, `composer.json`, `pom.xml`, `Package.swift`, ...) | rubocop, phpstan, checkstyle, swiftlint, ... | stop |

If no linter is configured, say `propose` and print the cheapest minimal
config for the detected stack: one new config section, or one added
dependency. Write it only after the user approves. Without approval, stop and
record nothing.

## The rule

One rule per class. The error message names the replacement: the file, symbol
or command to use instead. The template is stack-neutral; only the detection
table names tools.

```text
rule:      <slug>
match:     <the exact pattern, as a regex or lint selector>
message:   "<what happened>. Use <replacement> instead."
severity:  error / deny
baseline:  the known occurrences at authoring time, committed
```

Authoring steps:

1. Write the pattern as narrowly as the class allows. `print\(` is a class;
   `p` is noise. Run it twice on the current tree: every hit must be the same
   mistake. Zero false positives before the rule is recorded.
2. Run `detect`. With a linter, add the rule to its config in the same shape
   above. Without one, use `author`, which writes `scripts/retro/<slug>.sh`,
   a POSIX check with the same message and ratchet.
3. `author` seeds `scripts/retro/<slug>.baseline` from the current tree, so a
   repo that already violates the rule passes on the first run. Commit the
   rule, the baseline and the record together.
4. Prove it (next section). A rule without a passing proof is not recorded.

## Proof: replay the original diff

Never trust the rule by reading it. In a scratch copy:

```sh
git diff --binary HEAD^ HEAD > /tmp/original.diff   # the fix, not the rule
git apply -R /tmp/original.diff                     # reconstruct the bad tree
<the check>                                          # must exit non-zero
<the check>                                          # on the fixed tree: zero
```

The rule and its config must exist in both trees, so keep them out of the
diff you reverse. `retro-enforce.py prove --repo . --check '<command>'` does
exactly this in two temp copies, prints both exit codes, and exits 1 when the
bad tree passes or the fixed tree fails. Paste that output into the record.

## Ratchet

The baseline is committed. The check compares the current occurrence count to
the baseline and:

- fails when the count exceeds the baseline, and leaves the baseline alone;
- passes when the count is equal or lower, and rewrites the baseline down.

A passing run may shrink the baseline, never grow it. A failing run changes
nothing. Regenerating a baseline upward needs a stated reason in the commit
message and a fresh proof; without both, treat the growth as a new violation.

## Record

`docs/mistakes.md` has exactly these columns:

```markdown
| mistake | enforcer | level | replay proof | status | eval |
```

- `mistake`: one class, in one line.
- `enforcer`: the file or config that fails.
- `level`: `architecture`, `types`, `lint`, `test`, `ci` or `docs`.
- `replay proof`: the command that reproduces the proof, inside backticks.
- `status`: `active`, `proposed` or `dropped`.
- `eval`: an existing `eval/cases.jsonl` id, or `no-eval: <reason>` for an active row.

A row with an empty cell is rejected. `record --file docs/mistakes.md` exits 1
on a missing file, a missing header, an empty replay proof cell, or a missing or
unknown `eval` value. Deleting a rule needs the same replay proof as adding it.

## Reflect

After a finished task, run one reflect step and stop:

1. Read the diff, the checks that ran, and any correction the user made.
2. Propose at most three edits: a new gate for an unrecorded class, a rule
   replacing a prose reminder, or a deletion of a rule its class made obsolete.
3. Print each proposal with the file and line. Apply none. Wait for approval.

`reflect --changed <path> --mistake <class>` drafts those proposals from the
mistakes table and the reminder lines in the changed files. It never writes.

## Ablation

Do not run an ablation unless the user asks whether the rule or doc earns its
cost. Without an explicit request, prune by the level ladder and report the
byte change. Ablation needs replicates and a grader; a single run proves
nothing. `reflect` mentions ablation only when called with `--ablate`.
