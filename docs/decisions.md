# Decisions

Append-only. One line per decision; never rewrite history.

```text
2026-12-13  rebranded to ai-environment and reset history  because the old name and history no longer described the operating kit  revisit if: the set splits into separate repos
2026-12-13  adopted docs/ + learning/ as state  because docs are the handoff and learning is the proof  revisit if: a runtime requires a different root
2026-12-13  kept the interactive loop, not a shell orchestrator  because the loop must ask a question when one is needed  revisit if: a headless runner can ask and resume safely
2026-12-13  added debate beside interrogate  because decision review needs modes, falsifiers and a verdict; run-proven diff attacks stay in interrogate  revisit if: the two overlap in daily use
2026-12-13  added socratic-tutor from Jane Street  because teach builds a curriculum and the tutor drills understanding  revisit if: teach absorbs the one-question protocol cleanly
2026-12-13  added eval/ and hooks/pre-commit  because prose gates do not hold  revisit if: the harness costs more than the defects it catches
2026-12-13  added agent-lab as a generator skill  because the loop should be built once by hand, then adapted  revisit if: a framework demonstrably produces better traces
```
