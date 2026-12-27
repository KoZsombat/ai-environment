# Role dispatch

`models.md` owns the role table; this file is the contract every skill follows when it needs a model. A skill names a role. It never names a model id, an effort or a family.

Portability: omp - skills and extras verified, role routing flags verified; Claude Code - extras install verified, skills and role routing unverified; any other host - plain Markdown, role routing unverified.

## Request a role

A skill declares the roles it dispatches on one line:

```text
Roles: `reviewer-a`, `reviewer-b`
```

Every name in backticks must exist in the `models` fenced block in `models.md`. `scripts/models-check.sh` fails when one does not. A role name is lowercase kebab-case.

## Resolve a role

1. Read the role's row: family, model, effort, ordered fallbacks, `diversity_required`.
2. Take the row's model. Effort comes from the row, or from the selected budget when the budget is lower.
3. If the model is unavailable, walk the fallbacks left to right and take the first role that resolves. Follow that role's own declared fallbacks when its model is also unavailable.
4. Stop when the chain ends. Never substitute a model that is not on the chain, and never jump to another family because it looks similar.
5. Print the resolution before the work starts:

```text
<role> -> <model> (<family>)
<role> -> fallback <fallback-role> -> <model> (<family>)
<role> -> unknown (unknown)
```

The second line is mandatory whenever a fallback was used. A host that hides the model or family prints `unknown` and says so. `unknown` is not a family and never counts as a second one.

## Disclose

Every dispatch reports:

- the resolution line for each role, including each fallback hop;
- a family change when a fallback lands in another family;
- the panel size after missing roles or failed reviewers shrank it;
- the budget used, its effort and its reviewer count;
- input tokens, output tokens and wall time per role, then a total. When the host exposes no numbers, print `tokens: not measured` and `wall: not measured`. Never estimate.

A failed reviewer is reported. It is never silently replaced by a same-family role.

## Refuse

Roles with `diversity_required: true` need at least two families across the dispatched set. Count only real families; `unknown` does not count.

When fewer than two families resolve, do not dispatch, do not spawn, and do not fall back to a same-family split. Print one line and stop:

```text
refused: diversity_required, <n> family/families
```

Then name the single-agent fallback: for `split-build`, build test-first with one agent and say the cross-family split was not run. Ask before continuing.

Roles with `diversity_required: false` are panels, not hard splits: run them, report the final panel size, and disclose `panel <n> reviewers, <m> family/families`. That is a disclosure, not a refusal.

## Budget

`loop` picks one budget per task from `models.md` and records it in the spec log. The work reads it before dispatch.

| Budget | Panel size | Effort | Reviewers per axis |
| --- | --- | --- | --- |
| low | 1 | low | 1 |
| standard | 2 | high | 1 |
| high | 4 | high | 2 |

Panel size is the reviewer count. Reviewers per axis is how many take each review brief. The default is standard. After each task, `loop` appends `budget`, `panel`, `tokens` and `wall` to `docs/specs/<slug>.log.md`; the reviewer count is the `panel` size and is recorded even when tokens are hidden; anything the host hides is written as `not measured`.

## Host capability matrix

Verified means checked on this machine or by a test in this repo. Unverified means it may work; say so rather than claiming it.

| Capability | omp | Claude Code | Unknown host |
| --- | --- | --- | --- |
| Skills install | verified by `tests/install-test.sh` | skills copy to a directory you name; default discovery unverified | plain `SKILL.md` folders; no installer assumption |
| Extras and hooks | verified by `tests/install-test.sh` | install verified by `tests/install-test.sh`; loading unverified | none assumed |
| Role routing | flags verified: `--model`, `--smol`, `--slow`, `--plan`; role-to-model resolution not probed | unverified | no role routing; resolve from the table by hand |
| Model and family visible | unverified | unverified | prints `unknown` |
| Token and wall accounting | `--mode json` writes `message_end` events; interactive sessions write `message` with nested `message.role` and `message.usage`; `sh scripts/usage.sh <log>` (or stdin) prints total tokens, cost and wall; parser covered by `tests/usage-test.sh` | unverified | `not measured` |
| Subagents | not verified here | not verified here | assume none; run serially |
| Probe | `--probe` with `MODELS_PROBE_CMD`; opt-in only | same | same |

`scripts/usage.sh` was checked against an `omp --mode json` event log from omp 19.6.1 and an interactive omp session transcript from omp 19.8.14; `tests/usage-test.sh` covers the parser offline. `sh scripts/models-check.sh --probe` calls `MODELS_PROBE_CMD <model>` for every role and fails when a model does not answer. It is never part of `verify.sh` or `install.sh`, and it needs credentials, so run it by hand.

A target repo resolves `models.md` and this contract from the copies installed beside the loop skill. A stale installed copy is not authority: refresh it with `sh install.sh --force <skills-dir>` after pulling and verify the resolved family. Split-build collapsing to one family came from a stale installed loop plus a missing target role table; the installed copies plus this refresh rule fix the cause.

Portability is a claim about the plain `SKILL.md` contract, not about a model. The skills are Markdown plus `docs/` state; role dispatch is the only host-specific part, and every skill names the fallback it uses when dispatch is unavailable.
