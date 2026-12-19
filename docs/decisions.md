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
2026-12-13  moved the benchmark to four arms and two repeats  because one run with no skill reads could not attribute the difference  revisit if: the next matrix shows no separation
2026-12-13  required npm test and a Playwright browser flow in the benchmark task  because the v1 artifact had no tests and only a root-page check  revisit if: the browser flow is flaky on the target machine
2026-12-13  installed the pre-commit hook and added CI  because a manual verify command is not a gate  revisit if: the hook slows routine commits enough to be bypassed
2026-12-13  added an optional omp guard  because secret and destructive-command policy was prose only  revisit if: the guard blocks legitimate work without a clear reason
2026-12-13  added spec retention and upstream refresh scripts  because both were manual conventions  revisit if: the upstream pins move faster than the script is run
2026-12-13  added split-build with blind check authorship  because an implementer that writes its own tests can define success around what it built  revisit if: two isolated contexts cost more than the defects they catch
2026-12-13  split omp permissions into `normal` and `auto`  because destructive and external actions should ask by default, while auto runs them and keeps hard blocks on `.env`, secrets and env dumps; outside-project writes and destructive outside commands ask in both profiles  revisit if: the guard cannot hold those lines without prompting
2026-12-14  made every skill standalone with explicit invocation  because a skill that requires a sibling is a hard dependency when only one is installed, so a cross-skill pointer carries its own fallback and `router` maps only when asked  revisit if: the fallback text proves too vague to follow alone
2026-12-14  made grill-me ask and show a four-line change brief before it writes a spec, and start every spec as draft until the spec itself is approved  because a formal spec with no plain-language statement gave no chance to correct the understanding first  revisit if: the extra confirmation stop costs more than the misunderstandings it prevents
2026-12-14  folded pstack deslop into code-review as a code-slop checklist  because the pinned upstream has no deslop directory to copy and deleting code is review work, not prose editing  revisit if: upstream publishes deslop and adds a step the checklist lacks
2026-12-14  added exemplars, a vendored starter and `bootstrap`  because agents invented patterns instead of copying the best file, and a new repo started without glossary, gates or proof  revisit if: the exemplar table rots faster than it is pruned
2026-12-14  split-build puts the test author on the review family and the implementer on the code family  because one model family shares the blind spot its own tests are meant to catch  revisit if: only one family is available or the split costs more than the defects it catches
2026-12-14  loop asks before post-merge cleanup of worktrees, merged branches and done specs  because the debris is useful for inspection and deletion is destructive  revisit if: the cleanup cost exceeds the inspection value
2026-12-15  starter declares autonomy L0-L4 and ships security and constraints, checked by its verify  because a skill cannot grant permissions and trust needs a declared ceiling  revisit if: a host guard can enforce the same declaration directly
2026-12-15  benchmark uses a cheap DeepSeek/Recursive pair and the environment arm loads only the installed kit skills  because the full matrix must be affordable and external skill packs changed routing  revisit if: a paid pair is required for a publishable claim
2026-12-15  split-build ran on usage.sh --json with flint as test author and DeepSeek as implementer  because a real cross-family split needed two cheap families  revisit if: the free author model misses a seam the tests should catch
2026-12-15  switched benchmark-b from flint to gemini-3.8-flash  because flint spent ten minutes on the first banking run and the matrix has an hour budget  revisit if: flint gets faster or a free-only pair is required
2026-12-15  stopped the Gemini Flash arm after eight minutes  because the user judged it too expensive for this run  revisit if: the second family is funded
2026-12-15  benchmark-b is commandcode/reflection/beam-contributor:free  because the second family must be free or DeepSeek-priced, not Gemini Flash  revisit if: the free model fails the banking app
2026-12-16  removed the 26-skill cap  because skill count is not the cost driver; each skill must still earn its place with one job and a test  revisit if: the set becomes too broad to route
2026-12-16  integrated the ShipLARP front half as the `workplace` skill with create/refactor tracks, in-place migration and owned-path issues instead of a separate runner  because trust comes from the repo environment, not per-PR review  revisit if: a runtime-specific runner proves unnecessary
2026-12-16  made the main thread the orchestrator for one or many ready specs through `docs/program.md`  because parallel test and code agents need owned-path validation, one build lease and a single integrator  revisit if: hosts provide native multi-session coordination
2026-12-18  added auto-route as a separate skill beside explicit router  because normal requests need matching installed skills applied after confirmation, while router stays the explicit "which skill applies?" answer  revisit if: one routing skill can carry both modes without ambiguity
2026-12-18  enabled omp notes-backed context in the shared launcher overlay without a threshold cap  because sessions should keep the main context plus a refreshed note of earlier prompts and results, not the whole transcript  revisit if: the experimental mode loses detail or note upkeep costs more than it saves
2026-12-19  changed release bump names to major=x.y+1.0, minor/patch=x.y.z+1 and release=x+1.0.0  because the user wants every beta PR to cut a release by its TODO label and the last promotion PR to cut v1.0.0-beta.1  revisit if: standard semver label names are needed again
2026-12-19  planned v1.0.0-beta.1 as 17 separate PRs with landing site + one OSS PR gating stable v1.0.0  because the public beta ships first and graduation rests on real runtime and contribution evidence  revisit if: the trial evidence cannot be recorded in docs/evidence/beta-launch/
2026-12-19  moved the prerelease-support PR before the 14 blocker PRs  because blocker release labels need the new bump semantics before the first PR merges  revisit if: labels are changed to the old semantics
2026-12-19  guard auto profile allows eval shell helpers and task-safe branch push/PR/workflow/API actions  because omp-auto already grants yolo and approval.eval, so hard guard blocks made auto unusable  revisit if: auto sessions need another approval class or a destructive action without a prompt
```
