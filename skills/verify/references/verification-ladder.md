# Verification ladder

A menu, not a checklist. Pick the checks that can fail for the right reason. Run the cheapest one that proves the behavior, then add a deeper rung only when the risk justifies it.

The taxonomy is Cindy Sridharan's, as shown in the slide supplied with this repo. The runtime-verification and feature-map ideas are from Lauren Tan, "All Code Is Slop (Except Mine)", AI Engineer CODE 2026, https://www.youtube.com/watch?v=O_zcc6Xl12g. See `NOTICE.md`.

## Pre-production

| Check | What it proves | Run it when |
| --- | --- | --- |
| Static analysis, lint, format | The code follows the project's rules; no known anti-patterns | Every change |
| Typecheck, compile, build | The change is well-formed and links | Every change |
| Dependency graph | Imports do not cross a forbidden boundary | Architecture or module changes |
| Unit test | One function or module behaves as specified | Pure logic |
| Component test | One UI unit renders and responds | UI component changes |
| Functional test | A feature works through its interface | Feature changes |
| Contract test | Two sides agree on a shape: API, MCP tool, event | API, MCP server or tool, integration boundary |
| Integration test | Real boundaries work together | Cross-module or cross-service changes |
| Acceptance test | The user's requirement is met | Spec acceptance |
| Regression test | A fixed bug stays fixed | Every bug fix |
| Smoke test | The build starts and the critical path works | Before handoff or deploy |
| Property-based test | A rule holds across generated inputs | Parsers, state machines, data transforms |
| Fuzz test | Bad input does not crash or corrupt | Untrusted input |
| Mutation test | Tests catch injected faults | A test suite is suspected of being weak |
| Coverage | Which lines ran, not whether behavior is right | A gap is suspected, never as a goal |
| Benchmark, performance test | The change is faster or not slower | Performance-sensitive changes |
| Formal verification (TLA+, Lean) | A property holds across all modeled states | Concurrency, protocols, hard invariants |
| Threat model | The attack surface and the trust boundaries are named | Auth, data, external input, secrets |
| Penetration test | A real attacker cannot cross a boundary | Security-sensitive releases |
| Usability, UI/UX review | A human can use the flow | User-facing changes |

For a performance number, [benchmark-checklist.md](benchmark-checklist.md) lists the questions to answer before you trust it.

On a performance-sensitive change ask: "Can this be at least 10x faster? If not, prove the ceiling." Record the answer with the measured baseline and the limiting fact: what caps the change at this layer and why it cannot be crossed. The check is optional outside performance-sensitive changes.

## Deploy

| Check | What it proves | Run it when |
| --- | --- | --- |
| Config test | Environment and config are valid | Config or deploy changes |
| Load test | The system meets throughput under expected load | Capacity-sensitive changes |
| Soak test | No leak or degradation over time | Long-running services, jobs, agents |
| Shadowing | New code handles real traffic without side effects | Risky replacement |
| Tap compare | Old and new paths produce the same result | Refactor or migration |

## Release

| Check | What it proves | Run it when |
| --- | --- | --- |
| Canary | A small real population is healthy | Deploying a service |
| Feature flag | The change can be enabled and disabled | Experiments, staged rollout |
| Monitoring, exception tracking | Errors and health are visible | Every production change |
| Traffic shaping | The system degrades gracefully | Capacity or dependency changes |

## Post-release

| Check | What it proves | Run it when |
| --- | --- | --- |
| Profiling | Where time or memory goes | Performance work |
| Logs, events, tracing | The path a request took | Debugging production |
| A/B test | Which variant helps users | Product experiments |
| Chaos test | The system survives a failure | Resilience work |
| Real user monitoring | Actual users are healthy | After release |
| Dynamic exploration | A user-like agent finds rough edges | UI or flow changes |
| Auditing, on-call | The record and the response are sound | Compliance or incident review |

## Selection by change

| Change | Start with | Add when risk is high |
| --- | --- | --- |
| Pure logic | unit, property | fuzz, mutation |
| API or MCP tool | contract, one real client call | integration, load |
| UI component | component, screenshot | e2e, a11y, visual diff |
| User flow | e2e, screenshot or video | feature map, dynamic exploration |
| State machine, concurrency | property, model | formal verification |
| Performance | benchmark, baseline | profiling, load |
| Security-sensitive | threat model | audit, pentest |
| Refactor | tap compare, regression | shadowing |
| Config, deploy | config test, smoke | canary, monitoring |

## What this skill runs by default

- The spec's `ACCEPT:` command.
- Static checks the repo has: lint, typecheck, build, dependency graph.
- The focused tests that cover the change, at the lowest useful layer.
- The artifact itself: CLI or API with a real input; UI in a real browser with a screenshot or video. Drive it through the surface driver contract (`surface-driver.md`); no adapter is `no driver`, missing evidence is `no runtime evidence`, and neither passes silently.
- A deeper rung only when the change is risky.

## What this skill does not own

Deploy, release and post-release gates belong to CI and the production platform. If the repo has no such gate, say so; do not pretend a local run proves production health. The workplace setup skill owns codebase initialization and the high-trust environment.
