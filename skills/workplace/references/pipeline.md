# Workplace pipeline

One stage at a time. Each stage reads the previous stage's file, writes its own, and has an exit gate. A fresh session computes the current stage from `docs/` and git; no state is held in chat. The human signs decisions; the agent prepares and proves.

## Stage 0: idea (optional)

Run only when there is no clear idea, the user asks for help, or a hackathon. Product mode: find 5+ similar successful products or close substitutes from primary sources. For each record who it serves, what it does, its business model, why it won users and what users complain about. Turn it into a gap table (overbuilt, missing, underserved); ideas come from gaps.

Event mode: capture deadline, tracks, rubric, sponsor prizes and team size. Collect past winners and finalists for the same event or series with track, what they built, stack and demo style. List sponsor tracks and what each prize requires. Public judge information stays public and professional (role, company, talks, posts, public repos); it is inference, never fact, and the user may skip it. A blocked or private page asks the user to paste it. Never invent criteria.

Evidence rules: every claim carries a source URL and read date; unverified items are marked `unverified`; judge preferences are marked inference; copying a past winner is a disqualifier: research feeds the idea, never becomes the idea. Output: `docs/research/<slug>.md` with 3+ ideas per gap or track scored `fit x wow x buildability`, evidence, why it suits the audience or judges, riskiest assumption, cheap test, fallback, 30-second hook, a recommendation, and a human pick in `docs/decisions.md` under the human's name. The pick is not made by the agent.

Exit gate: the human picks one idea; every cited claim has a source.

## Stage 1: interview

Ask the design tree one round at a time: options, one recommended answer per question. Look up facts in the repo, commands or primary sources; put preferences, priorities and tradeoffs to the user. Stop when the frontier is empty. Every human answer is recorded in `docs/decisions.md` under the human's name; a row naming an agent fails validation. An unanswered decision blocks the plan. Pin one meaning per domain term in `docs/CONTEXT.md`. Attack the draft for contradictions and missing cases before writing the spec.

Exit gate: zero unanswered decisions; vocabulary is in `docs/CONTEXT.md`.

## Stage 2: spec

Write `docs/specs/<slug>.md` for an agent that has never seen the conversation: problem, outcome, behavior, users, data, interfaces, non-goals, constraints, vocabulary, risks, acceptance, and `ACCEPT:`. The **Risks** section names the verification layers the plan must use so tokens go where the risk is. Start `Status: draft`; lint for ambiguity; require a cold read by a fresh context that restates the product from the file alone. Empty choices must not fill with agent guesses. Show it to the human; set `Status: ready` only after approval, with `## Open questions` empty.

Exit gate: spec lint passes; cold read passes; human approval; one `ACCEPT:` command at column 0.

## Stage 3: plan

Write `docs/specs/<slug>.plan.md` before the task list: public types and signatures, module edges and import direction, data flow, failure modes and intended responses, rollback. Tasks fit one agent session; larger work becomes a group with child tasks. Each task owns exact paths and interfaces. Same-wave overlapping owned paths is a planning error: name the conflict and stop. Each task has a `verify:` list naming the layers that prove it, each with command and the evidence produced. Related tasks group around a root cause. Tasks touching migrations, auth, payments or data deletion are labeled `one-way`. Dependencies point backwards as `Depends on: task:N`.

Exit gate: no overlapping owned paths in a wave; every task has acceptance and `verify:`; human approves.

## Stage 4: distribute

One issue per task. The body is self-contained: goal, owned paths, interfaces, acceptance command, `verify:` list, dependencies, linked decisions. When a tracker is configured, use the bridge for issue bodies and dependency links; wave, status and `one-way` labels stay manual unless the bridge supports them. Re-running updates issues in place and never duplicates. Local mode: `docs/specs/` is the tracker. One issue = one branch = one worktree, branch `spec/<slug>`. Starting an issue creates the branch and worktree and prints the brief, acceptance and verification steps. Claiming is assigning the issue.

Exit gate: idempotent sync, no duplicates, every issue self-contained.

## Stage 5: environment

See [environment.md](environment.md) for create and refactor tracks and [refactor.md](refactor.md) for the in-place baseline pass. Do not open issues until a fresh clone passes bootstrap, `doctor`, lint, types, tests and the verification CLI, and `main` is green. A human reads the refactor audit before rules are locked.

Exit gate: `doctor` and base checks pass on a fresh clone; `main` is green.

## Stage 6: rules, skills and gates

`AGENTS.md`: layout, commands, conventions, how to take an issue, how to verify, when to stop and ask, which signals to emit. Hooks: three or fewer. One CI workflow is the merge gate: lint, types, tests, acceptance, mutation on changed code and verification. MCP servers: three or fewer by default (tracker, browser/devtools for verification, docs lookup, plus what the template needs). Project skills: at most eight plain `SKILL.md` folders, available in every session and worktree; vendored or sourced with license recorded. Merge policy: auto-merge only when all gates pass and evidence is attached; `one-way` issues require human approval. A periodic report lists merged pull requests for sampling. Human still reviews the stake-dependent subset.

Exit gate: gates run in CI; a deliberately bad pull request is rejected; budgets hold.

## Handoff

Print where the issues are and the one prompt to use: "take the next ready issue". Nothing runs in the background. The user's own agents, cloud agents or teammates execute from here. For multiple features in one session, record the program in `docs/program.md` and follow [orchestration.md](orchestration.md); a single feature uses the same one-row program.
