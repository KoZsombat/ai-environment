# Context

One or two sentences on what this project is and why it exists.

| term | means | trap |
| --- | --- | --- |
| <term> | <one meaning, one sentence> | <the trap that catches people> |

## Several contexts

When the repo has more than one bounded context, add `docs/CONTEXT-MAP.md` and keep one file per context:

```text
| path | context file | why |
| --- | --- | --- |
| services/api | services/api/CONTEXT.md | the API owns request shapes |
| services/api/billing | services/api/billing/CONTEXT.md | billing uses its own words |
```

The longest matching path wins and the map supersedes this file. Resolve a path with `sh scripts/context-for.sh <path>`.
