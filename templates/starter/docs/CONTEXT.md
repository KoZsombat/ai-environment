# Context

One or two sentences on what this project is and why it exists.

| term | means | trap |
| --- | --- | --- |
| <term> | <one meaning, one sentence> | <the trap that catches people> |
| autonomy | the `autonomy: Ln` line in `AGENTS.md`: L0 read-only to L4 deploy, L4 human | a level is a ceiling, not a grant |
| constraint | a rule with a number and the check that enforces it, in `docs/CONSTRAINTS.md` | a check that cannot fail is decoration |

## Several contexts

When the repo has more than one bounded context, add `docs/CONTEXT-MAP.md` and keep one file per context:

```text
| path | context file | why |
| --- | --- | --- |
| services/api | services/api/CONTEXT.md | the API owns request shapes |
| services/api/billing | services/api/billing/CONTEXT.md | billing uses its own words |
```

The longest matching path wins and the map supersedes this file. Resolve a path with `sh scripts/context-for.sh <path>`.
