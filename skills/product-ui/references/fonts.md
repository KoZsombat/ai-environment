# Fonts: search, pick, license and self-host

Typography is a look decision with a technical contract. Choose families for a reason in `DESIGN.md`; never default to Inter/Roboto/Geist/DM Sans or this year's trendy geometric font by reflex (2026 slop studies: default typeface 57%, one font everywhere 33%).

## Search workflow

1. Ask/intake the look words and use case (editorial, technical, warm, quiet, bold, display vs body, language coverage) plus any existing brand font.
2. Start with the curated shortlist: `python3 scripts/fonts.py --look "quiet editorial warm serif"` or `--look "technical data dashboard" --pair`. It ranks open families, prints stack fallbacks, license, source and live search links.
3. Use runtime `web_search` for fresh options and current licensing: query e.g. `"quiet editorial serif" font pairing site:fonts.google.com OR site:fontshare.com`, or type foundry/Open Foundry/Google Fonts/Fontshare; verify release date, variable axes, weights, language coverage, license (SIL OFL, Apache, Fontshare ITF terms, commercial), and whether self-hosting is allowed.
4. Pick a pairing: usually one display/body family (or one family + mono for data/code); at most two families plus monospace. Compare 2–3 pairs against the user's references and record why the chosen pair fits.
5. For Google Fonts families, self-host with `python3 scripts/fonts.py --download Fraunces --out assets/fonts --weights 400,500,600` (network optional; writes woff2 + `fonts.css` + license info). For Fontshare/commercial fonts, download from the source and keep its license file.
6. Wire the chosen stack into tokens: `python3 scripts/tokens.py --main "#hex" --font-display "Fraunces", Georgia, serif --font-sans "Public Sans", system-ui, sans-serif --font-mono "IBM Plex Mono", ui-monospace, monospace --font-reason "editorial warmth for a student finance story"`. Link `assets/fonts/fonts.css` before `tokens.css`; use `font-display: swap`; preload only the used weight(s); ensure fallback metrics are close so layout does not jump.

## Useful sources

- Google Fonts — https://fonts.google.com/ and specimen/license pages (OFL families can be self-hosted).
- Fontshare — https://www.fontshare.com/ (free commercial-use fonts; check ITF terms per family).
- Open Foundry — https://open-foundry.com/ (curated open type).
- Type Wolf — https://www.typewolf.com/ (pairing inspiration; verify licenses before using).
- Practical Typography — https://practicaltypography.com/ (line length, hierarchy, spacing).
- Font pairing/type guides on NN/g — https://www.nngroup.com/articles/ (readability, line height, measure).

## Rules that matter

- 1 family, or 2 (display + body); add mono for code/data only. 5–6 text sizes, 2–3 weights, body 16px reading / 14px dense / mobile inputs 16px; line-height ~1.5 body, 1.1–1.25 headings; prose 45–75ch; tabular numbers in tables.
- Use `font-weight` axes/weights you downloaded; don't synthesize fake bold/italic; subset to used languages/characters if files are large; keep total font bytes low and preload above-fold display only.
- Brand wordmarks: `art.py` wordmark/logo uses a `font` name; choose from the font search, include fallback, and verify the actual render in screenshots (system fallback differs if the font isn't loaded).
- Commercial licenses may restrict web use, impressions, embedding or resale; never bundle a commercial font file without the user's license. Record the license and source path in the project.
- Never use a font file without checking it exists locally; if the user has no licensed font, use `fonts.py` open families or system stack.

## Commands

```sh
python3 skills/product-ui/scripts/fonts.py --look "warm editorial quiet" --pair
python3 skills/product-ui/scripts/fonts.py --look "technical developer dashboard"
python3 skills/product-ui/scripts/fonts.py --list
python3 skills/product-ui/scripts/fonts.py --download Fraunces --out assets/fonts --weights 400,500,600
```
