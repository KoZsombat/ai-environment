# Mistakes and gates

One row per mistake class. A row needs a guardrail, a level and a runnable replay proof; a row without one fails `sh scripts/check-mistakes.sh`. A repeated mistake becomes the strongest gate that works: architecture, type, lint, test, then docs last.

| mistake | enforcer | level | replay proof | status |
| --- | --- | --- | --- | --- |
