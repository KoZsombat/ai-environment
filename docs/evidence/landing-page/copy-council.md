> Simulated council — each take is built from the advisor's published frameworks and positions, not their actual review.

# Landing page copy critique and humanizer pass

Context read: `docs/product-marketing.md` (v2, 2026-12-27), `README.md` facts (2026-12-15 results), `website/index.html` draft, and `skills/marketing-council/references/{foundation,copy-conversion,council}.md`.

## The question before the council

Does the landing page copy make a developer or product team understand what ai-environment is, why the loop is different from another prompt pack, and take one of the two actions (install the kit or read the quickstart) without hype, cards or unsourced claims? The stakes are public positioning: a wrong claim or generic AI-slop tone would weaken the repo's evidence-first brand.

## Seated: April Dunford, Eugene Schwartz, Ann Handley, Rory Sutherland (council session)

Sutherland is the designated dissenter: the draft leans on logic, proof tables and measured claims, so his lens tests whether perception and felt craft are doing enough work. Dunford and Schwartz test positioning and awareness; Handley tests whether the copy sounds written to one person.

### April Dunford — positioning and category
The question is: if ai-environment did not exist, what would this visitor do instead? They would paste another prompt, install a generic skill pack, or keep manually reviewing agent output. The draft says "portable operating kit for coding agents" in the eyebrow and "A kit, not a prompt pack." in the kit section, which is the right category contrast. The unique attributes are real: a portable loop, deterministic gate and evidence in the repo. The proof table and sources support them. The headline "A real loop for coding agents" is clear to someone already using coding agents, but the word "kit" and the loop outcome should appear close enough to the top that a five-second reader does not file this as another agent wrapper. The copy already has the right ingredients; make the five-second job explicit through the mechanism, not more features.
**Bottom line:** keep the category as an operating kit and make the hero lead carry the concrete loop mechanism from the README.

### Eugene Schwartz — awareness and desire
The visitor is problem-aware to solution-aware, not unaware: they already use coding agents and already suspect a glowing "done" message is not proof. The copy cannot create that desire; it channels it. "Grill a vague request into a spec, approve it, and one loop builds, tests, reviews and proves it" names the existing desire better than "Plan, build, review and prove software" because it sounds like the actual work and includes the human approval step. The benchmark numbers with "directional, one model" and the date are a mechanism, not a magic claim. Keep the install command near the point where the mechanism lands; do not bury it behind a feature inventory.
**Bottom line:** replace the abstract four-verb lead with the concrete README loop line and keep proof next to the promise.

### Ann Handley — writing to one reader
The draft writes to a developer, uses plain nouns ("spec", "gate", "evidence", "repo"), avoids the banned hype words and has a useful "so what, because" chain. "A real loop for coding agents" is a little abstract on its own; the lead must do the emotional and practical lift. The phrase "Done is the command exiting 0 plus a passing gate, not a sentence" is the most human line on the page because it names a shared frustration without drama. Keep the short sentences and concrete verbs, remove the em dash in the document title, and make the hero lead one coherent sentence pair rather than a list of capabilities. "A kit, not a prompt pack." earns its place as a section headline; it is a point of view, not filler.
**Bottom line:** make the hero lead concrete and spoken, keep the plain verbs and remove decorative punctuation.

### Rory Sutherland — dissenter: psycho-logic and felt craft
The logical case is already strong: a gate, a benchmark, sourced numbers, an install command. The risk is that the page feels like a README with nicer spacing; a purely logical buyer is rare, and the perception of craft is part of the proof. The vector field, rounded logo with background and restrained palette do real signaling work: they say "designed with care" before the visitor reads a line. Do not let the proof table become the personality. The hero should keep one memorable felt idea ("a real loop" + the check mark) and let the quiet artifact and the single line about the gate do the persuasion. The page should not add a fabricated testimonial or urgency just to manufacture feeling; the craft is the signal.
**Bottom line:** keep the dark rounded field and the checkmark logo as the perceptual anchor; do not add social-proof fiction to compensate for an honest lack of customers.

## Where the council disagrees

1. **Category clarity vs memorable hero** — Dunford wants "operating kit" and the category contrast nearer the hero; Schwartz wants the concrete existing work ("grill a vague request") to carry desire; Sutherland warns that more category explanation makes the hero sound like documentation. The trade-off is clarity in five seconds vs a distinct perceptual idea. What would settle it: a five-second comprehension check with a developer unfamiliar with the repo, plus a follow-up sentence about what they expected.
2. **Proof-led logic vs felt craft** — Hopkins-style measurement is not seated here, but the draft and Sutherland disagree in substance: proof tables and sourced limits build trust for a technical evaluator, while the vector field, logo and quiet rhythm create the premium signal that makes a repository feel worth installing. The trade-off is evidence density vs atmosphere. What would settle it: compare the current hero against a plainer README-style hero on task comprehension and install-link click intent.
3. **Concrete mechanism vs concise promise** — Schwartz and Handley want the README's actual loop sentence in the hero; the current lead is a broader four-verb promise. The trade-off is specificity and rhythm vs brevity. What would settle it: a five-second recall test asking what the page said the product does.

## Chair's synthesis

The page should stay evidence-first and quiet; do not add hype, fictional social proof or more boxed UI. Fix the hero lead so it states the concrete loop in the README's own language, remove the decorative em dash from the title, and leave the vector field, new logo and proof ledger as the perceptual anchors. The install CTA and quickstart remain the only two actions.

- **Do:** (1) rewrite the hero lead to the concrete README loop sentence while keeping the fact that the skills are plain Markdown, the gates are deterministic and evidence stays in the repo; (2) remove the em dash from the document title; (3) keep the "A kit, not a prompt pack." section and the sourced 2026-12-15 proof table with its limits; (4) keep the dark centered vector field and check-mark logo as the atmosphere/craft anchor.
- **Tripwire:** watch for AI-slop or unverifiable claims entering later copy edits; a signal is any added customer count, star rating, "trusted by", guaranteed outcome or urgency phrase. Also watch for the page reading like a README dump if section copy grows longer than the proof it carries.
- **Execute with:** `skills/marketing-council/references/copy-conversion.md` for the final copy pass, followed by the mandatory `humanizer` embedded pass using the brand voice and words to avoid in `docs/product-marketing.md`.

## Humanizer pass (embedded mode)

Inputs: brand voice and customer language from `docs/product-marketing.md` (plain-spoken, evidence-first, restrained, practical; words to avoid: seamless, guaranteed, autonomous, magic, 10x, no AI-slop phrases). Output mode: embedded; only final copy returned to the page.

Changes made:
- Hero lead changed from "Plan, build, review and prove software with any coding agent. Plain Markdown skills, deterministic gates and evidence that stays in your repo." to "Grill a vague request into a spec, approve it, and one loop builds, tests, reviews and proves it. Plain Markdown skills, deterministic gates and evidence in your repo." The README tagline is preserved in substance, and no fact, name, number or claim changed.
- Document title em dash replaced with a colon: "ai-environment: a real loop for coding agents".
- No other customer-facing copy was rewritten; the plain, active voice and short sentences already match the brand voice.

Tells that survived: "A kit, not a prompt pack." is a deliberate positioning contrast, not an AI-tell; "real loop" is kept because it is the user's chosen headline and the page proves the loop immediately below. No em dashes remain in visible page copy; no "not just X, it's Y" construction, no buzzword stack, no invented social proof.

Claim preservation: every fact, name, number and claim from the draft and `docs/product-marketing.md` survived: 41 skills (22 adapted from eight MIT packs, 19 original), 11/11 adherence (DeepSeek `deepseek-v4.1-flash`, 2026-12-15, n=11), 0.80 and 0.65 token ratios, 3/3 both arms, 3 replicates per arm, directional one-model disclosure, install command, offline/no-network install, works with omp, Claude Code or any Markdown skills directory, `sh verify.sh`, 1440/390 evidence, and MIT. No claim could not be preserved.

## Revision 2 (2026-12-28)

User review asked for personality, colour, motion, a less generic logo, sticky header, aligned padding, no duplicate hero logo, and all data kept in the page with no raw Markdown download links. Copy pass:
- Hero framing kept the sourced loop sentence and "real loop" headline, adding only a lime highlight treatment and no new claims.
- Embedded the three-run quickstart copy from `docs/QUICKSTART.md` (install, `--list`/`--uninstall`, `tdd` toy prompt, loop prompt, success commands, use-case routes, hosts and troubleshooting) so no reader is sent to a raw Markdown file.
- Embedded all 41 skill names and concise one-sentence descriptions from each `skills/*/SKILL.md` frontmatter, with live group filters and search; counts match README's 12/13/3/8/5 grouping (41 total).
- Proof ledger, install command and footer facts remain unchanged and sourced; the only external link points at the rendered GitHub repository, not a `.md` file.
- Banned-word check: no `seamless`, `supercharge`, `unleash`, `elevate`, `effortless`, `cutting-edge`, `next-gen`, `game-changing`, `world-class`, `all-in-one`, `AI-powered`, `guaranteed`, `autonomous`, `magic` or `10x` in the page.

## Revisions 3-4 (2026-12-28)

- Revision 3: removed all light-theme language, toggle copy and light proof; removed multi-hue band copy references from STYLE/marketing. Section labels became plain text; quickstart prompts lost accent stripes. No factual claim changed.
- Revision 4: user stated the site goal is **GitHub stars**. Hero eyebrow now says "Open-source operating kit for coding agents"; lead names the star goal ("Open-source kit for coding agents: star it on GitHub…"); hero primary CTA is "Star on GitHub" linking the real repository; secondary quiet CTA is "Install the kit"; install/footer repeat "Star on GitHub". No star count, review or social proof invented. All facts (41 skills, 41-skill catalog, 11/11, 0.80/0.65, 3/3, directional, install command, offline/no-network, quickstart, MIT) preserved.
- Banned-word check rerun on the revised page: clean.
