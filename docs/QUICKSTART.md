# Quickstart

Five minutes, three runs: install the skills, use one skill alone, then use the
loop. No network, no dependencies, and nothing to configure.

## Start with your use case

- **New web product:** use `workplace` to write the plan-only `docs/workplace-plan.md` (surface, chosen stack, trust steps, evidence plan), then `grill-me` and `loop`. Prove UI changes with `browser-verify` and the UI risk-tier evidence gate.
- **Existing project or open-source PR:** run `contribute`; it reads the repo's own conventions, runs the baseline first, keeps the diff scoped and uses the repo's PR format. `doctor` checks baseline, frozen oracle and owned paths.
- **Hosts:** `sh scripts/host-install.sh omp <dest>`, `claude-code <dest>` or `plain <dest>` installs one host package. omp is verified; Claude Code install + guard smoke are verified, role routing unverified; other Markdown hosts are plain-path.

## 1. Install

From the repository root:

```bash
sh install.sh ~/.omp/agent/skills
```

That copies every skill, the attribution files, the omp extras and the Claude
Code guard. Add `--rules ~/.omp/agent/RULES.md` if you also want the short
rules file. Start a new agent session so it discovers the skills; in that
session, "list your skills" should show `tdd`, `code-review` and `loop`.

Check what landed, and remove it again:

```bash
sh install.sh --list          # skill count, names and registered hooks
sh install.sh --uninstall ~/.omp/agent/skills
```

`--list` ends with the hooks: the omp pre-tool guard, the Claude Code
`PreToolUse` guard and the repo's git pre-commit gate. Installing needs no
network and no package manager.

## 2. One skill alone on a toy repo

The skills are standalone. Prove it with `tdd` in a throwaway repository:

```bash
mkdir -p /tmp/slug-toy && cd /tmp/slug-toy
git init -q
cat > slug.py <<'PY'
def slug(text):
    return text
PY
cat > test_slug.py <<'PY'
import unittest

from slug import slug


class SlugTest(unittest.TestCase):
    def test_lowercases_and_joins(self):
        self.assertEqual(slug("Hello World"), "hello-world")


if __name__ == "__main__":
    unittest.main()
PY
python3 -m unittest -q      # fails: 1 test, 1 failure
```

In an agent session opened in `/tmp/slug-toy`, say:

> Use the `tdd` skill. Make `python3 -m unittest -q` pass for
> `slug("Hello World") == "hello-world"`, with the smallest change.

Success: `python3 -m unittest -q` exits 0, `slug.py` is implemented, and
`test_slug.py` is unchanged. The skill asked for the seam before writing code
and did not rewrite the test to fit the implementation. No other skill was
needed.

## 3. The loop on a toy task

Same repository. Ask for the next behavior:

> Grill me about rejecting a slug longer than 40 characters. Write the spec,
> then show it to me.

The interview ends with `docs/specs/slug-limit.md`, whose `ACCEPT:` line is one
command and whose `Status:` is `draft`. Read it, then reply:

> Approved. Set `Status: ready` and use the `loop`.

The loop plans, builds test-first, reviews the diff, runs the `ACCEPT` command,
and marks the spec `done` only when that command exits 0. Success:

```bash
python3 -m unittest -q                      # exits 0
grep -E '^(Status:|ACCEPT:)' docs/specs/slug-limit.md
```

The spec and its log stay in the toy repo, so the result is inspectable without
re-reading the session.

## If something is missing

- A skill is absent from a session: start a new session in that directory; the
  skills directory is read at session start.
- `install.sh` reports `exists`: it never overwrites a changed folder without
  `--force`.
- Uninstall leaves a file behind: it was edited after install, so it is kept on
  purpose. Delete it yourself when you no longer want it.
