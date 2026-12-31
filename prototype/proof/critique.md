# Visual proxy scorecard (measured proxies, not a taste score)

Deterministic measurements from `check.mjs --json`. These numbers describe structure, density and motion only; they do not judge look, feel or distinctiveness. No taste score is assigned here — the host/user makes the visual judgment from the captures.

## Summary

- Viewports measured: 4 (dark scheme)
- Hard findings: 0 (floor checks; must be 0)
- Report-only findings: 1 (heuristic hints; judgment call)
- Frames captured: 0
- Flows run: 3 (3 ok)
- Lint: not provided (`--lint <lint.json>` optional)

## Viewport proxies

### desktop — 1440x900 (dark)

| Measured proxy | Value |
| --- | --- |
| Primary CTAs in first viewport | 0 |
| Secondary CTAs in first viewport | 2 |
| Sections | 7 |
| Unique type sizes (px) | 11 distinct: 12, 12.6, 14, 14.4, 16, 18, 20, 32, 48, 52, 72 |
| Headings | 20: h1 “Chase the idea. Prove the build.” → h2 “You had the idea. Then you spent the night chec...” → h3 “What the environment adds” → h2 “Forty-one plain Markdown skills. One environmen...” → h3 “tdd” → h3 “code-review” → h3 “loop” → h2 “Five moves. One landing.” → h3 “Grill” → h3 “Approve” → h3 “Build” → h3 “Verify” → h3 “Prove” → h2 “Proof, with its limits.” → h2 “Try one skill. Then the loop.” → h3 “Install” → h3 “Prove one skill” → h3 “Write the spec” → h3 “Let the loop land it” → h2 “Pass the wind on.” |
| First-viewport density proxy | 39 visible elements in the fold |
| Motion count | 13 elements with effective animation/transition |
| Hard findings | 0 |
| Report-only findings | 1 |

Hard findings: none.

Report-only findings (heuristics, not hard failures):
- halo: primary=0 secondary=0 badges=0 chips=0 dots=0 nav=4 scope=hero

### mobile — 390x844 (dark)

| Measured proxy | Value |
| --- | --- |
| Primary CTAs in first viewport | 0 |
| Secondary CTAs in first viewport | 2 |
| Sections | 7 |
| Unique type sizes (px) | 10 distinct: 12, 12.6, 14, 14.4, 15.3, 16, 17, 20, 28, 32 |
| Headings | 20: h1 “Chase the idea. Prove the build.” → h2 “You had the idea. Then you spent the night chec...” → h3 “What the environment adds” → h2 “Forty-one plain Markdown skills. One environmen...” → h3 “tdd” → h3 “code-review” → h3 “loop” → h2 “Five moves. One landing.” → h3 “Grill” → h3 “Approve” → h3 “Build” → h3 “Verify” → h3 “Prove” → h2 “Proof, with its limits.” → h2 “Try one skill. Then the loop.” → h3 “Install” → h3 “Prove one skill” → h3 “Write the spec” → h3 “Let the loop land it” → h2 “Pass the wind on.” |
| First-viewport density proxy | 21 visible elements in the fold |
| Motion count | 9 elements with effective animation/transition |
| Hard findings | 0 |
| Report-only findings | 0 |

Hard findings: none.

Report-only findings: none.

### narrow — 320x568 (dark)

| Measured proxy | Value |
| --- | --- |
| Primary CTAs in first viewport | 0 |
| Secondary CTAs in first viewport | 0 |
| Sections | 7 |
| Unique type sizes (px) | 10 distinct: 12, 12.6, 14, 14.4, 15.3, 16, 17, 20, 28, 32 |
| Headings | 20: h1 “Chase the idea. Prove the build.” → h2 “You had the idea. Then you spent the night chec...” → h3 “What the environment adds” → h2 “Forty-one plain Markdown skills. One environmen...” → h3 “tdd” → h3 “code-review” → h3 “loop” → h2 “Five moves. One landing.” → h3 “Grill” → h3 “Approve” → h3 “Build” → h3 “Verify” → h3 “Prove” → h2 “Proof, with its limits.” → h2 “Try one skill. Then the loop.” → h3 “Install” → h3 “Prove one skill” → h3 “Write the spec” → h3 “Let the loop land it” → h2 “Pass the wind on.” |
| First-viewport density proxy | 18 visible elements in the fold |
| Motion count | 9 elements with effective animation/transition |
| Hard findings | 0 |
| Report-only findings | 0 |

Hard findings: none.

Report-only findings: none.

### zoom-200 — 720x450 (dark)

| Measured proxy | Value |
| --- | --- |
| Primary CTAs in first viewport | 0 |
| Secondary CTAs in first viewport | 0 |
| Sections | 7 |
| Unique type sizes (px) | 11 distinct: 12, 12.6, 14, 14.4, 15.3, 16, 17, 20, 28.8, 32, 38.88 |
| Headings | 20: h1 “Chase the idea. Prove the build.” → h2 “You had the idea. Then you spent the night chec...” → h3 “What the environment adds” → h2 “Forty-one plain Markdown skills. One environmen...” → h3 “tdd” → h3 “code-review” → h3 “loop” → h2 “Five moves. One landing.” → h3 “Grill” → h3 “Approve” → h3 “Build” → h3 “Verify” → h3 “Prove” → h2 “Proof, with its limits.” → h2 “Try one skill. Then the loop.” → h3 “Install” → h3 “Prove one skill” → h3 “Write the spec” → h3 “Let the loop land it” → h2 “Pass the wind on.” |
| First-viewport density proxy | 11 visible elements in the fold |
| Motion count | 9 elements with effective animation/transition |
| Hard findings | 0 |
| Report-only findings | 0 |

Hard findings: none.

Report-only findings: none.

## Judgment

These proxies are not taste. Open the captured 1440/390/320/200% screenshots and motion frames yourself, score the rubric in `references/critique.md`, fix the two worst problems, and record `Critique:` in `DESIGN.md`.
