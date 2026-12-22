#!/usr/bin/env python3
"""product-ui style_variants: five art-directed first-screen directions from one brief.

Usage:
  python3 scripts/style_variants.py brief.json --out variants/
  python3 scripts/style_variants.py --schema

Runs after the question gate: the answers (brand, main colour, copy, style words,
avoid list, references, optional brand font and inline SVG logo, optional real
first-app-screen labels) are the input. Output is static, standalone, lint-clean
HTML: variant-1..5.html plus a chooser index.html. Tokens come from palette.py.
No dependencies beyond the standard library.
"""
import argparse
import html
import json
import re
import sys
from pathlib import Path
from string import Template
from urllib.parse import quote

sys.path.insert(0, str(Path(__file__).resolve().parent))
from palette import build as build_palette, css as palette_css  # noqa: E402
from scaffold import FONT_FAMILIES  # noqa: E402

MAIN_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
MAX_APP_LINES = 6
MAX_APP_FIELDS = 6
MAX_APP_FIELD_CHARS = 40
MAX_APP_LABEL_CHARS = 80
MAX_APP_TEXT_CHARS = 120
MAX_APP_NOTE_CHARS = 200
MAX_REFS = 8
MAX_REF_CHARS = 200
MAX_LOGO_BYTES = 4096
MAX_DIRECTION_CHARS = 160
MAX_FACT_CHARS = 200
MAX_SOURCE_CHARS = 120
MAX_WHERE_CHARS = 120
MAX_FACTS = 12

LOGO_BAD_RE = re.compile(
    r"<\s*script\b|\bon[a-z]+\s*=?|<\s*foreignObject\b|javascript\s*:|url\s*\("
    r"|href\s*=\s*[\"'][^\"']*(?:javascript\s*:|url\s*\()",
    re.I,
)

SCHEMA = {
    "brief": {
        "brand": "Clinicly",
        "main": "#2563EB",
        "font": "Bricolage Grotesque (optional; one of: " + ", ".join(FONT_FAMILIES) + ")",
        "logo": "<svg viewBox=\"0 0 32 32\">...</svg> (optional inline SVG, <=4KB, no script/event/foreignObject/external href; rendered as brand mark)",
        "mode": "system | light | dark",
        "lang": "en | hu (optional, default en)",
        "headline": "3-7 word headline (max 12 words; one h1 per page)",
        "lead": "One sentence on what it is and who it is for.",
        "primary": "Primary action label (verb + object)",
        "secondary": "Secondary action label (optional)",
        "adjectives": ["calm", "rounded", "welcoming"],
        "avoid": ["ai slop", "gradients", "dots", "cards", "fake data"],
        "references": ["style-consumer-soft: warm paper, rounded illustrated stage, floating notes", "fatsecret app: split hero, phone artifact right"],
        "differentiator": "One idea only this subject fits (optional)",
        "fiveSecond": "What a visitor must see or do in 5 seconds (optional; five_second accepted)",
        "facts": [{"fact": "Roasted every Tuesday", "source": "page footer (optional; where accepted and ignored)"}],
        "app": {
            "label": "Create an account",
            "meta": "Start tracking your nutrition (optional)",
            "fields": ["Name", "Email", "Password", "Confirm password"],
            "action": "Create account",
            "altAction": "Continue with Google",
            "note": "Any short helper line (optional)",
            "lines": ["Legacy ruled app rows when fields are absent (max 6)"],
        },
    },
    "output": ["variant-1.html ... variant-5.html", "index.html"],
    "notes": [
        "All five share the brief copy, main hex, font, logo, app artifact and facts; composition, colour field, stage shape, artifact placement, density and motion differ.",
        "Every direction is a composed first screen with a shape/stage system, artifact/facts and art direction; text-only posters are not emitted when adjectives or references describe a visual or product world.",
        "Optional font loads one Google Font family (same list as scaffold.py) and sets the CSS variable; without it the existing system stack is used and no font link is emitted.",
        "Optional logo is rendered as the header brand mark; colours map to palette variables, geometry and viewBox are kept, and unsafe/oversized SVG is rejected.",
        "Raw hex appears only in generated palette token blocks; components use variables. No external images or scripts; optional font link only when font is supplied.",
        "Avoid list is enforced: no gradients, no dot patterns, no bordered card grids, no invented stats, rows or reviews. Without app/facts only real brief copy is shown.",
        "Legacy app.lines rows still render; optional fields become empty labelled rows in the static phone artifact.",
        "References are listed on the chooser under 'References consulted' and signal a staged visual direction.",
        "The chosen variant is stored in STYLE.md as a seed for the direction, never copied as a page template.",
    ],
}

STR = {
    "en": {
        "skip": "Skip to content",
        "dir_of": "Direction {n} of 5",
        "preview_title": "Direction preview",
        "preview_body": "This first screen shows one direction for {brand}. If you choose it, the {primary} action leads into the real flow on the built page, and the remaining pages follow the same direction.",
        "preview_link": "See all five directions",
        "from_words": "In your words",
        "left_out": "Left out",
        "notes": "Brief notes",
        "app_default": "First app screen",
        "nav": "Primary",
        "refs": "References consulted",
        "choose_title": "Choose a direction for {brand}",
        "choose_lead": "Five first screens from one brief and one main colour. Each changes composition, colour field, stage shape, artifact placement, type and motion. Open them at desktop and phone width, then pick the one that feels right.",
        "leans": "Leans on",
        "leaves": "Leaves out",
        "open": "Open direction {n}",
        "workflow": "After you pick: record the chosen variant and its values in STYLE.md. The variant is a seed for the direction, not a page template. Build the real page and the remaining pages bespoke from it.",
        "headline": "Headline",
        "lead": "Lead",
        "actions": "Actions",
        "one_idea": "One idea",
        "five_second": "In 5 seconds",
    },
    "hu": {
        "skip": "Ugrás a tartalomra",
        "dir_of": "{n}. irány az 5-ből",
        "preview_title": "Irány előnézet",
        "preview_body": "Ez az első képernyő egy irány a(z) {brand} számára. Ha ezt választod, a(z) {primary} gomb a valódi folyamatra vezet a kész oldalon, és a többi oldal is ezt az irányt követi.",
        "preview_link": "Mind az öt irány",
        "from_words": "A szavaiddal",
        "left_out": "Kimarad",
        "notes": "Jegyzetek",
        "app_default": "Az app első képernyője",
        "nav": "Fő navigáció",
        "refs": "Figyelembe vett referenciák",
        "choose_title": "Válassz irányt: {brand}",
        "choose_lead": "Öt első képernyő egy briefből és egy főszínből. Mindegyik más kompozíciót, színmezőt, színpadformát, eszköz-elhelyezést, betűtípust és mozgást mutat. Nyisd meg desktopon és telefonon, majd válaszd azt, amelyik a legjobban illik.",
        "leans": "Erre épít",
        "leaves": "Kimarad",
        "open": "{n}. irány megnyitása",
        "workflow": "Választás után írd be a kiválasztott variánst és értékeit a STYLE.md fájlba. A variáns a magja az iránynak, nem oldalsablon. A kész oldal és a többi oldal is egyedileg készül belőle.",
        "headline": "Címsor",
        "lead": "Beköszöntő",
        "actions": "Gombok",
        "one_idea": "Egy ötlet",
        "five_second": "5 másodperc alatt",
    },
}

VARIANTS = [
    {
        "id": "soft-stage",
        "label": {"en": "Soft stage split", "hu": "Lágy színpad, osztott képernyő"},
        "desc": {
            "en": "Warm paper split hero: rounded copy column with pill actions and a factual ribbon beside an illustrated stage with layered flat waves, loose fact pills and the app phone floating over the art. One soft rise.",
            "hu": "Meleg papír, osztott hősi képernyő: lekerekített szövegoszlop kapszula gombokkal és tény-sávval, mellette illusztrált színpad rétegezett sík hullámokkal, lebegő tény-címkékkel és a telefonos app-előnézettel. Egy lágy belépés.",
        },
        "leans": {"en": "warm paper, rounded stage, phone artifact, loose fact pills", "hu": "meleg papír, kerek színpad, telefonos app, lebegő tény-címkék"},
    },
    {
        "id": "wave-horizon",
        "label": {"en": "Wave horizon centered", "hu": "Középre zárt hullámhorizont"},
        "desc": {
            "en": "Centred statement on cream paper above a full-width flat wavy horizon with layered ribbons and leaves; pill actions below, the app artifact rising from the waves and two loose fact pills. Playful but calm.",
            "hu": "Középre zárt mondat krémszínű papíron, teljes szélességű sík hullámhorizont felett rétegezett szalagokkal és levelekkel; kapszula gombok, a hullámokból kiemelkedő app-eszköz és két lebegő tény-címke. Játékos, de nyugodt.",
        },
        "leans": {"en": "centred copy, wave horizon, artifact rising", "hu": "középre zárt szöveg, hullámhorizont, kiemelkedő eszköz"},
    },
    {
        "id": "still-editorial",
        "label": {"en": "Illustrated still editorial", "hu": "Illusztrált állókép, szerkesztett"},
        "desc": {
            "en": "Split editorial copy beside a flat-vector still scene with sun, hills, water and leaves in depth layers; the app artifact floats over the scene and facts sit in an understated two-column ribbon. Professional content tone.",
            "hu": "Osztott szerkesztett szöveg síkvektoros állókép mellett naplementével, dombokkal, vízzel és levelekkel; az app-eszköz a jelenet felett lebeg, a tények visszafogott kétoszlopos sávban. Szakmai tartalmi hangvétel.",
        },
        "leans": {"en": "flat-vector depth scene, floating artifact, facts ribbon", "hu": "síkvektoros mélységi jelenet, lebegő eszköz, tény-sáv"},
    },
    {
        "id": "brand-field",
        "label": {"en": "Committed brand field with wavy cutout", "hu": "Teljes márkamező hullámos kivágással"},
        "desc": {
            "en": "Full main-colour field with reversed rounded headline, pill actions and reversed facts; a cream organic wavy cutout carries the app artifact in a cream rounded frame with leaf mark. Playful and confident, flat colour only.",
            "hu": "Teljes főszínű mező fordított kerek címsorral, kapszula gombokkal és fordított tényekkel; krémszínű szerves hullámos kivágás tartja az app-eszközt krémszínű kerek keretben, levéljellel. Játékos és magabiztos, csak sík színek.",
        },
        "leans": {"en": "main-colour field, cream wavy cutout, framed artifact", "hu": "főszínű mező, krémszínű hullámos kivágás, keretezett eszköz"},
    },
    {
        "id": "arch-stage",
        "label": {"en": "Arch stage product editorial", "hu": "Íves színpad, termék-központú szerkesztés"},
        "desc": {
            "en": "Copy and a feature facts list with inline icons beside a large arch-shaped stage holding the app artifact, flat ribbons and leaves; sources stay in ruled rows and never overlap. Professional and calm.",
            "hu": "Szöveg és ikonos tény-lista egy nagy íves színpad mellett, benne az app-eszköz, sík szalagok és levelek; a források vonalazott sorokban állnak, átfedés nélkül. Szakmai és nyugodt.",
        },
        "leans": {"en": "arch stage, icon fact list, product-led split", "hu": "íves színpad, ikonos tény-lista, termék-központú osztás"},
    },
]

FAV_MARKS = [
    '<rect x="8" y="8" width="16" height="4" fill="currentColor"/><rect x="8" y="20" width="10" height="4" fill="currentColor"/>',
    '<path d="M8 24C8 15 14 8 24 8" fill="none" stroke="currentColor" stroke-width="3"/>',
    '<circle cx="16" cy="16" r="6" fill="currentColor"/>',
    '<path d="M7 24L16 7l9 17z" fill="currentColor"/>',
    '<path d="M8 11h16M8 16h16M8 21h16" stroke="currentColor" stroke-width="2"/>',
]

ICONS = [
    '<path d="M5 12.5l4.5 4.5L19 7" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>',
    '<path d="M19 5C11 5 6 9 6 16c0 1.4.3 2.6.8 3.7C9 14 12.8 11.2 17 9.8c-3.4 2.3-6.4 5.4-8.2 9.7 1 .4 2 .5 3.2.5 6 0 9-5.4 9-15z" fill="currentColor"/>',
    '<circle cx="12" cy="12" r="4.2" fill="currentColor"/><path d="M12 3v2.5M12 18.5V21M3 12h2.5M18.5 12H21M5.6 5.6l1.8 1.8M16.6 16.6l1.8 1.8M18.4 5.6l-1.8 1.8M7.4 16.6l-1.8 1.8" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    '<path d="M12 3c3.4 4.2 5 7 5 9.6A5 5 0 0 1 7 12.6C7 10 8.6 7.2 12 3z" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linejoin="round"/><path d="M12 9v7.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    '<rect x="5" y="5" width="14" height="14" rx="3.5" fill="none" stroke="currentColor" stroke-width="2.1"/><path d="M7.5 12h9" fill="none" stroke="currentColor" stroke-width="2.1" stroke-linecap="round"/>',
]

LEAF_PATH = "M19 5C11 5 6 9 6 16c0 1.4.3 2.6.8 3.7C9 14 12.8 11.2 17 9.8c-3.4 2.3-6.4 5.4-8.2 9.7 1 .4 2 .5 3.2.5 6 0 9-5.4 9-15z"

BASE_CSS = r"""
*,*::before,*::after{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--text);font-family:var(--font-sans);font-size:1rem;line-height:1.5;-webkit-font-smoothing:antialiased}
h1,h2,h3,p,dl,dd,figure,ul,ol{margin:0}
img,svg{display:block;max-width:100%}
a{color:inherit}
ul,ol{margin:0;padding:0}
.skip{position:absolute;left:-9999px;top:.5rem;padding:.65rem 1rem;background:var(--surface);color:var(--text);font-weight:600;text-decoration:none;z-index:20;border-radius:var(--r-pill);box-shadow:var(--shadow-float)}
.skip:focus{left:.5rem}
:focus-visible{outline:2px solid var(--main);outline-offset:3px}
::selection{background:var(--main);color:var(--on-main)}
.wrap{width:100%;max-width:1240px;margin-inline:auto;padding-inline:clamp(1.25rem,4vw,3.5rem)}
.brand{display:inline-flex;align-items:center;gap:.6rem;font-size:1.0625rem;font-weight:700;line-height:1.1;letter-spacing:-.01em;color:inherit}
.brand .logo{width:2rem;height:2rem;flex:none;color:var(--main)}
.mark-box{width:2rem;height:2rem;flex:none;display:grid;place-items:center;background:var(--main);color:var(--on-main);border-radius:var(--r-sm)}
.mark-box svg{width:1.4rem;height:1.4rem}
.nav{display:flex;align-items:center;justify-content:flex-end;gap:.25rem .85rem;flex-wrap:wrap}
.quiet-link{display:inline-flex;align-items:center;justify-content:center;min-height:2.75rem;min-width:2.75rem;padding-inline:.4rem;font-size:.9375rem;font-weight:600;color:var(--text-muted);text-decoration:none}
.quiet-link:hover{color:var(--text);text-decoration:underline;text-underline-offset:4px}
.nav-cta{display:inline-flex;align-items:center;justify-content:center;min-height:2.75rem;min-width:2.75rem;padding:0 1.1rem;border-radius:var(--r-pill);background:var(--main);color:var(--on-main);font-size:.875rem;font-weight:700;line-height:1.1;text-decoration:none}
.nav-cta:hover{background:var(--main-hover)}
.acts{display:flex;align-items:center;flex-wrap:wrap;gap:.75rem}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:3rem;min-width:2.75rem;padding:.55rem 1.5rem;border:1px solid transparent;border-radius:var(--r-pill);font-size:.9375rem;font-weight:700;line-height:1.15;text-align:center;text-decoration:none}
.btn-solid{background:var(--main);color:var(--on-main)}
.btn-solid:hover{background:var(--main-hover)}
.btn-ghost{background:var(--surface);color:var(--text);border-color:var(--border-strong)}
.btn-ghost:hover{border-color:var(--text)}
.btn-quiet{background:transparent;color:var(--text);border-color:transparent;padding-inline:.5rem;text-decoration:underline;text-underline-offset:4px;text-decoration-color:var(--border-strong)}
.btn-quiet:hover{text-decoration-color:var(--text)}
.diff{display:flex;align-items:flex-start;gap:.5rem;max-width:46ch;font-size:.9375rem;line-height:1.45;color:var(--text-muted);text-wrap:pretty}
.diff svg{width:1.15rem;height:1.15rem;flex:none;color:var(--main);margin-top:.1rem}
.facts{list-style:none;display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.85rem 1.5rem}
.facts li{display:grid;grid-template-columns:1.5rem minmax(0,1fr);gap:.55rem;align-items:start;min-width:0}
.fic{width:1.3rem;height:1.3rem;color:var(--main);margin-top:.1rem;flex:none}
.ffact{display:block;font-size:.875rem;line-height:1.45;color:var(--text);text-wrap:pretty;overflow-wrap:anywhere}
.fsrc{display:block;margin-top:.2rem;font-size:.8125rem;line-height:1.4;color:var(--text-muted);overflow-wrap:anywhere;word-break:break-word}
.float{display:inline-flex;align-items:center;gap:.45rem;max-width:15rem;padding:.55rem .85rem;border-radius:var(--r-pill);background:var(--surface);color:var(--text);box-shadow:var(--shadow-float);font-size:.8125rem;font-weight:600;line-height:1.3;z-index:3}
.float svg{width:1.05rem;height:1.05rem;flex:none;color:var(--main)}
.phone{position:relative;width:100%;max-width:290px;min-width:0;padding:.55rem;background:var(--tone-dark);border-radius:var(--r-lg);box-shadow:var(--shadow-phone);color:var(--text);z-index:2}
.phone-screen{display:grid;gap:.7rem;padding:.95rem .9rem 1rem;background:var(--surface);border-radius:var(--r-md);min-width:0}
.app-head{display:flex;align-items:center;gap:.55rem;min-width:0}
.app-head .logo{width:1.75rem;height:1.75rem;flex:none;color:var(--main)}
.app-head .mark-box{width:1.75rem;height:1.75rem;border-radius:var(--r-xs)}
.app-head .mark-box svg{width:1.15rem;height:1.15rem}
.app-headtext{min-width:0}
.app-title{display:block;font-size:.9375rem;font-weight:700;line-height:1.2;letter-spacing:-.01em;overflow-wrap:anywhere}
.app-meta{display:block;margin-top:.12rem;font-size:.8125rem;line-height:1.35;color:var(--text-muted);overflow-wrap:anywhere}
.app-fields{display:grid;gap:.5rem}
.afield{display:grid;gap:.22rem;min-width:0}
.af-label{font-size:.8125rem;line-height:1.25;font-weight:600;color:var(--text-muted);overflow-wrap:anywhere}
.af-box{display:block;height:1.85rem;border-radius:var(--r-sm);background:var(--bg);box-shadow:inset 0 0 0 1px var(--border-strong)}
.phone.dense .app-fields{gap:.32rem}
.phone.dense .af-box{height:1.45rem}
.phone.dense .phone-screen{gap:.5rem}
.app-actions{display:grid;gap:.5rem}
.app-action{display:flex;align-items:center;justify-content:center;min-height:2.5rem;padding:0 .9rem;border-radius:var(--r-pill);background:var(--main);color:var(--on-main);font-size:.875rem;font-weight:700;line-height:1}
.app-alt{display:flex;align-items:center;justify-content:center;min-height:2.25rem;padding:0 .8rem;border-radius:var(--r-pill);background:var(--bg);box-shadow:inset 0 0 0 1px var(--border);font-size:.8125rem;font-weight:600;line-height:1.2;color:var(--text);text-align:center}
.app-note{font-size:.8125rem;line-height:1.4;color:var(--text-muted);text-wrap:pretty}
.app-lines{list-style:none;display:grid;gap:.35rem}
.app-lines li{padding:.5rem .55rem;border-radius:var(--r-sm);background:var(--bg-subtle);font-size:.875rem;line-height:1.35;overflow-wrap:anywhere}
.app-art{width:100%}
.note{border-top:1px solid var(--border);background:var(--bg);color:var(--text)}
.note .k{font-family:var(--font-mono);font-size:.8125rem;color:var(--text-muted);margin-bottom:.625rem}
.note h2{font-size:clamp(1.25rem,2vw,1.5rem);font-weight:600;letter-spacing:-.01em;margin-bottom:.5rem;text-wrap:balance}
.note p{max-width:60ch;color:var(--text-muted);margin-bottom:.625rem;text-wrap:pretty}
.note a{color:var(--main);font-weight:500;text-decoration:underline;text-underline-offset:3px;display:inline-flex;align-items:center;min-height:44px;padding-block:.5rem}
@media (max-width:760px){
  .facts{grid-template-columns:minmax(0,1fr)}
}
@media (prefers-reduced-motion:no-preference){
  .btn,.nav-cta,.quiet-link{transition:background-color .14s var(--ease),border-color .14s var(--ease),color .14s var(--ease)}
  .btn-quiet{transition:text-decoration-color .14s var(--ease),color .14s var(--ease)}
}
"""

# ---------------------------------------------------------------- variant 1
V1_CSS = r"""
.v1 .hero{min-height:100svh;display:flex;flex-direction:column;background:var(--paper);padding-bottom:clamp(1.25rem,2.5vh,2rem)}
.v1 .top{display:flex;justify-content:space-between;align-items:center;gap:1rem;min-height:4.5rem}
.v1 .grid{flex:1;display:grid;grid-template-columns:minmax(0,1.04fr) minmax(0,.96fr);gap:clamp(1.75rem,4vw,3.5rem);align-items:center;padding-block:clamp(1rem,2.5vh,2rem)}
.v1 .copy{min-width:0;max-width:36rem}
.v1 h1{font-size:clamp(2.7rem,4.1vw,4rem);line-height:1.02;letter-spacing:-.035em;font-weight:700;text-wrap:balance;overflow-wrap:break-word}
.v1 .lede{margin-top:1rem;max-width:44ch;font-size:clamp(1.03rem,1.3vw,1.1875rem);line-height:1.55;color:var(--text-muted);text-wrap:pretty}
.v1 .acts{margin-top:1.5rem}
.v1 .diff{margin-top:.9rem}
.v1 .facts{margin-top:1.5rem;padding-top:1rem;border-top:1px solid var(--border-strong)}
.v1 .stage{position:relative;min-height:clamp(34rem,66vh,37rem);border-radius:var(--r-xl);overflow:hidden;isolation:isolate;background:var(--wash);box-shadow:var(--shadow-soft)}
.v1 .stage .art{position:absolute;inset:0;width:100%;height:100%}
.v1 .phone-wrap{position:absolute;left:5%;top:10%;width:min(50%,260px);z-index:2}
.v1 .phone-wrap .phone{width:100%}
.v1 .fa{position:absolute;right:4%;top:9%;max-width:34%}
.v1 .fb{position:absolute;right:4%;bottom:8%;max-width:36%}
@media (max-width:900px){
  .v1 .grid{grid-template-columns:minmax(0,1fr);gap:2rem;padding-block:1.25rem 1.75rem}
  .v1 .copy{max-width:none}
  .v1 h1{font-size:clamp(2.35rem,10.5vw,3rem)}
  .v1 .facts{grid-template-columns:minmax(0,1fr)}
  .v1 .stage{min-height:0;display:flex;flex-direction:column;align-items:center;gap:.8rem;padding:1rem .9rem 1.15rem;border-radius:var(--r-lg)}
  .v1 .phone-wrap{position:static;order:1;width:min(17rem,100%)}
  .v1 .fa,.v1 .fb{position:static;order:2;max-width:100%}
  .v1 .top .nav .quiet-link{display:none}
}
@media (prefers-reduced-motion:no-preference){
  .v1 .copy{animation:v1rise .56s var(--ease) both}
  .v1 .stage{animation:v1rise .62s var(--ease) .08s both}
  @keyframes v1rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
}
"""

V1_HTML = """<a class="skip" href="#main">$skip</a>
<main id="main">
<section class="hero" aria-labelledby="h1">
  <div class="wrap top">$brand_html$nav</div>
  <div class="wrap grid">
    <div class="copy">
      <h1 id="h1">$headline</h1>
      <p class="lede">$lead</p>
      $acts
      $diff
      $facts
    </div>
    <div class="stage">
      <svg class="art" viewBox="0 0 600 640" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <rect width="600" height="640" fill="var(--wash)"/>
        <circle cx="478" cy="128" r="126" fill="var(--sun-soft)"/>
        <circle cx="478" cy="128" r="74" fill="var(--sun)"/>
        <path d="M0 338C92 286 176 300 250 336C338 378 418 372 600 298V640H0Z" fill="var(--leaf)"/>
        <path d="M0 428C104 384 200 410 292 446C386 482 500 478 600 430V640H0Z" fill="var(--leaf-2)"/>
        <path d="M0 520C124 472 242 512 340 546C432 578 522 566 600 532V640H0Z" fill="var(--leaf-deep)"/>
        <path d="M352 196C398 168 448 178 470 224C430 256 378 250 352 196Z" fill="var(--main)"/>
        <path d="M358 200C398 208 432 222 456 240" fill="none" stroke="var(--wash)" stroke-width="5" stroke-linecap="round"/>
        <path d="M98 122C136 98 182 104 202 142C166 170 118 164 98 122Z" fill="var(--leaf-2)"/>
        <path d="M104 126C138 134 168 146 188 164" fill="none" stroke="var(--wash)" stroke-width="4" stroke-linecap="round"/>
        <path d="M0 232C44 208 92 214 112 246C76 274 30 270 0 242Z" fill="var(--leaf-deep)"/>
        <path d="M392 452C440 424 502 438 524 486" fill="none" stroke="var(--sun)" stroke-width="10" stroke-linecap="round"/>
        <path d="M330 560C380 540 440 548 480 574" fill="none" stroke="var(--wash)" stroke-width="8" stroke-linecap="round"/>
      </svg>
      $stage_extra
    </div>
  </div>
</section>
$note
</main>"""

# ---------------------------------------------------------------- variant 2
V2_CSS = r"""
.v2 .horizon{min-height:100svh;display:flex;flex-direction:column;background:var(--paper);overflow:hidden}
.v2 .top{display:flex;justify-content:space-between;align-items:center;gap:1rem;min-height:3.75rem}
.v2 .copy-stack{display:flex;flex-direction:column;align-items:center;text-align:center;padding-block:clamp(.5rem,1.4vh,.9rem) .35rem}
.v2 h1{max-width:none;font-size:clamp(2.35rem,4vw,4.1rem);line-height:1.02;letter-spacing:-.035em;font-weight:700;text-wrap:balance;overflow-wrap:break-word}
.v2 .lede{margin-top:.7rem;max-width:64ch;font-size:clamp(1rem,1.2vw,1.125rem);line-height:1.55;color:var(--text-muted);text-wrap:pretty}
.v2 .acts{margin-top:1rem;justify-content:center}
.v2 .diff{margin-top:.55rem;justify-content:center;text-align:left}
.v2 .facts{width:100%;max-width:58rem;margin-top:.95rem;padding-top:.75rem;border-top:1px solid var(--border-strong);text-align:left}
.v2 .facts .ffact{font-size:.8125rem;line-height:1.45}
.v2 .waves{position:relative;flex:1;min-height:22rem;margin-top:auto}
.v2 .wave-back{position:absolute;inset:0;width:100%;height:100%;z-index:0}
.v2 .wave-front{position:absolute;left:0;right:0;bottom:0;width:100%;height:clamp(5.5rem,14vh,8.5rem);z-index:1}
.v2 .phone-wrap{position:absolute;left:0;right:0;bottom:.85rem;display:flex;justify-content:center;z-index:2;padding-inline:1rem}
.v2 .phone-wrap .phone{width:min(15.5rem,100%);padding:.34rem;border-radius:var(--r-lg)}
.v2 .phone .phone-screen{gap:.36rem;padding:.62rem .68rem .66rem}
.v2 .phone .app-head{gap:.42rem}
.v2 .phone .app-head .logo,.v2 .phone .app-head .mark-box{width:1.3rem;height:1.3rem}
.v2 .phone .app-head .mark-box svg{width:.9rem;height:.9rem}
.v2 .phone .app-title{font-size:.8125rem}
.v2 .phone .app-meta{font-size:.75rem;margin-top:.05rem}
.v2 .phone .app-fields{gap:.22rem}
.v2 .phone .afield{gap:.08rem}
.v2 .phone .af-label{font-size:.75rem}
.v2 .phone .af-box{height:1.1rem;border-radius:var(--r-xs)}
.v2 .phone .app-actions{gap:.32rem}
.v2 .phone .app-action{min-height:1.85rem;font-size:.8125rem}
.v2 .phone .app-alt{min-height:1.65rem;font-size:.75rem}
.v2 .phone .app-note{font-size:.75rem}
.v2 .fa{position:absolute;left:6%;bottom:16%;max-width:16rem}
.v2 .fb{position:absolute;right:6%;top:22%;max-width:16rem}
@media (max-width:820px){
  .v2 .top .nav .quiet-link{display:none}
  .v2 .copy-stack{padding-block:1.25rem .25rem}
  .v2 h1{font-size:clamp(2.2rem,9.6vw,2.9rem)}
  .v2 .facts{grid-template-columns:minmax(0,1fr);max-width:34rem}
  .v2 .waves{min-height:0;margin-top:.5rem;padding:1.25rem 1rem 1.4rem;display:flex;flex-direction:column;align-items:center;gap:.7rem}
  .v2 .phone-wrap{position:static;padding-inline:0;order:1}
  .v2 .fa,.v2 .fb{position:static;max-width:100%;order:2}
  .v2 .wave-front{display:none}
}
@media (prefers-reduced-motion:no-preference){
  .v2 .copy-stack{animation:v2rise .58s var(--ease) both}
  .v2 .phone-wrap{animation:v2rise .62s var(--ease) .14s both}
  .v2 .fa,.v2 .fb{animation:v2fade .6s var(--ease) .24s both}
  @keyframes v2rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
  @keyframes v2fade{from{opacity:0}to{opacity:1}}
}
"""

V2_HTML = """<a class="skip" href="#main">$skip</a>
<main id="main">
<section class="horizon" aria-labelledby="h1">
  <div class="wrap top">$brand_html$nav</div>
  <div class="wrap copy-stack">
    <h1 id="h1">$headline</h1>
    <p class="lede">$lead</p>
    $acts
    $diff
    $facts
  </div>
  <div class="waves">
    <svg class="wave-back" viewBox="0 0 1440 460" preserveAspectRatio="xMidYMax slice" aria-hidden="true">
      <circle cx="1120" cy="150" r="150" fill="var(--sun-soft)"/>
      <circle cx="1120" cy="150" r="84" fill="var(--sun)"/>
      <path d="M0 250C170 190 310 204 470 252C640 304 790 300 960 240C1120 184 1280 194 1440 236V460H0Z" fill="var(--leaf)"/>
      <path d="M0 314C180 262 350 286 520 324C690 362 840 356 1010 308C1180 260 1310 272 1440 300V460H0Z" fill="var(--leaf-2)"/>
      <path d="M0 378C220 336 410 360 600 390C790 420 980 410 1160 370C1290 342 1370 346 1440 360V460H0Z" fill="var(--leaf-deep)"/>
      <path d="M240 190C300 156 372 166 398 214C350 248 282 240 240 190Z" fill="var(--main)"/>
      <path d="M250 194C300 204 340 218 374 238" fill="none" stroke="var(--wash)" stroke-width="5" stroke-linecap="round"/>
      <path d="M1190 210C1250 184 1316 198 1340 242C1292 270 1228 256 1190 210Z" fill="var(--main)"/>
      <path d="M1000 110C1044 80 1102 86 1128 126C1088 156 1032 150 1000 110Z" fill="var(--leaf-2)"/>
      <path d="M90 130C140 102 198 112 222 154C180 186 118 176 90 130Z" fill="var(--leaf-2)"/>
      <path d="M280 310C330 286 392 296 420 340" fill="none" stroke="var(--sun)" stroke-width="9" stroke-linecap="round"/>
    </svg>
    <svg class="wave-front" viewBox="0 0 1440 160" preserveAspectRatio="none" aria-hidden="true">
      <path d="M0 55C110 20 230 28 330 70C250 108 110 130 0 160Z" fill="var(--main-hover)"/>
      <path d="M1440 65C1330 28 1210 36 1110 78C1190 116 1320 136 1440 160Z" fill="var(--leaf-deep)"/>
    </svg>
    $phone_wrap
    $floats
  </div>
</section>
$note
</main>"""

# ---------------------------------------------------------------- variant 3
V3_CSS = r"""
.v3 .hero{min-height:100svh;display:flex;flex-direction:column;background:var(--paper);padding-bottom:clamp(1.25rem,2.5vh,2rem)}
.v3 .top{display:flex;justify-content:space-between;align-items:center;gap:1rem;min-height:4.5rem}
.v3 .grid{flex:1;display:grid;grid-template-columns:minmax(0,.95fr) minmax(0,1.05fr);gap:clamp(1.75rem,4vw,3.5rem);align-items:center;padding-block:clamp(1rem,2.5vh,2rem)}
.v3 .copy{min-width:0;max-width:33rem}
.v3 h1{font-size:clamp(2.55rem,3.8vw,3.75rem);line-height:1.02;letter-spacing:-.035em;font-weight:700;text-wrap:balance;overflow-wrap:break-word}
.v3 .lede{margin-top:1rem;max-width:42ch;font-size:clamp(1.03rem,1.25vw,1.1875rem);line-height:1.55;color:var(--text-muted);text-wrap:pretty}
.v3 .acts{margin-top:1.4rem}
.v3 .diff{margin-top:.85rem}
.v3 .facts{margin-top:1.4rem;padding-top:.95rem;border-top:1px solid var(--border-strong)}
.v3 .scene{position:relative;min-height:clamp(32rem,68vh,40rem);border-radius:var(--r-xl);overflow:hidden;isolation:isolate;background:var(--wash);box-shadow:var(--shadow-soft)}
.v3 .scene-art{position:absolute;inset:0;width:100%;height:100%}
.v3 .phone-wrap{position:absolute;right:6%;top:8%;width:min(56%,290px);z-index:2}
.v3 .phone-wrap .phone{width:100%}
.v3 .scene-note{position:absolute;left:6%;bottom:8%;max-width:34%;z-index:3}
@media (max-width:900px){
  .v3 .grid{grid-template-columns:minmax(0,1fr);gap:2rem;padding-block:1.25rem 1.75rem}
  .v3 .copy{max-width:none}
  .v3 h1{font-size:clamp(2.35rem,10.5vw,3rem)}
  .v3 .facts{grid-template-columns:minmax(0,1fr)}
  .v3 .scene{min-height:0;display:flex;flex-direction:column;align-items:center;gap:.8rem;padding:1rem .9rem 1.15rem;border-radius:var(--r-lg)}
  .v3 .phone-wrap{position:static;order:1;width:min(17rem,100%)}
  .v3 .scene-note{position:static;order:2;max-width:100%}
}
@media (prefers-reduced-motion:no-preference){
  .v3 .copy{animation:v3rise .56s var(--ease) both}
  .v3 .scene{animation:v3rise .64s var(--ease) .08s both}
  @keyframes v3rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
}
"""

V3_HTML = """<a class="skip" href="#main">$skip</a>
<main id="main">
<section class="hero" aria-labelledby="h1">
  <div class="wrap top">$brand_html$nav</div>
  <div class="wrap grid">
    <div class="copy">
      <h1 id="h1">$headline</h1>
      <p class="lede">$lead</p>
      $acts
      $diff
      $facts
    </div>
    <div class="scene">
      <svg class="scene-art" viewBox="0 0 640 720" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <rect width="640" height="720" fill="var(--wash)"/>
        <circle cx="500" cy="150" r="150" fill="var(--sun-soft)"/>
        <circle cx="500" cy="150" r="86" fill="var(--sun)"/>
        <path d="M0 380C110 300 210 318 318 360C430 404 530 390 640 330V720H0Z" fill="var(--leaf)"/>
        <path d="M0 470C130 420 260 446 374 482C480 514 568 506 640 476V720H0Z" fill="var(--leaf-2)"/>
        <path d="M0 598C148 542 286 574 404 608C492 634 572 628 640 606V720H0Z" fill="var(--leaf-deep)"/>
        <path d="M418 468C468 438 534 450 558 496C516 524 452 512 418 468Z" fill="var(--main)"/>
        <path d="M66 360C128 328 200 342 232 394C184 428 104 416 66 360Z" fill="var(--leaf-deep)"/>
        <path d="M76 366C134 382 180 398 216 426" fill="none" stroke="var(--wash)" stroke-width="6" stroke-linecap="round"/>
        <path d="M72 500C60 440 74 392 108 352" fill="none" stroke="var(--tone-dark)" stroke-width="9" stroke-linecap="round"/>
        <path d="M96 410C130 378 172 376 202 396C176 428 130 440 96 410Z" fill="var(--main)"/>
        <path d="M104 414C128 410 154 402 176 390" fill="none" stroke="var(--wash)" stroke-width="5" stroke-linecap="round"/>
        <path d="M430 560C470 544 520 560 544 600" fill="none" stroke="var(--sun)" stroke-width="11" stroke-linecap="round"/>
        <path d="M300 650C356 632 424 642 470 676" fill="none" stroke="var(--wash)" stroke-width="8" stroke-linecap="round"/>
        <ellipse cx="500" cy="632" rx="140" ry="20" fill="var(--tone-dark)" opacity=".16"/>
      </svg>
      $scene_phone
      $scene_float
    </div>
  </div>
</section>
$note
</main>"""

# ---------------------------------------------------------------- variant 4
V4_CSS = r"""
.v4{background:var(--paper)}
.v4 .field{position:relative;overflow:hidden;min-height:100svh;display:flex;flex-direction:column;background:var(--main);color:var(--on-main)}
.v4 .field :focus-visible{outline-color:var(--on-main)}
.v4 .top{display:flex;justify-content:space-between;align-items:center;gap:1rem;min-height:4.5rem;border-bottom:1px solid color-mix(in srgb,var(--on-main) 28%,transparent)}
.v4 .brand .logo{color:var(--on-main);--logo-on:var(--main);--logo-ink:var(--on-main)}
.v4 .mark-box{background:var(--on-main);color:var(--main)}
.v4 .quiet-link{color:var(--on-main)}
.v4 .quiet-link:hover{color:var(--on-main);text-decoration-color:var(--on-main)}
.v4 .grid{flex:1;display:grid;grid-template-columns:minmax(0,1.02fr) minmax(0,.98fr);gap:clamp(1.5rem,4vw,3.5rem);align-items:center;padding-block:clamp(1.25rem,2.8vh,2.25rem)}
.v4 .gcopy{min-width:0;padding-block:clamp(.5rem,1.5vh,1.25rem)}
.v4 h1{font-size:clamp(2.85rem,4.2vw,4.1rem);line-height:1;letter-spacing:-.035em;font-weight:700;color:var(--on-main);text-wrap:balance;overflow-wrap:break-word}
.v4 .lede{margin-top:1rem;max-width:42ch;font-size:clamp(1.03rem,1.25vw,1.1875rem);line-height:1.55;color:var(--on-main);text-wrap:pretty}
.v4 .acts{margin-top:1.5rem}
.v4 .btn-light{background:var(--on-main);color:var(--main)}
.v4 .btn-light:hover{background:color-mix(in srgb,var(--on-main) 88%,var(--main))}
.v4 .btn-outline{background:transparent;color:var(--on-main);border-color:color-mix(in srgb,var(--on-main) 55%,transparent)}
.v4 .btn-outline:hover{border-color:var(--on-main)}
.v4 .diff{margin-top:.9rem;color:var(--on-main)}
.v4 .diff svg{color:var(--on-main)}
.v4 .facts{margin-top:1.4rem;padding-top:.95rem;border-top:1px solid color-mix(in srgb,var(--on-main) 30%,transparent)}
.v4 .facts .ffact,.v4 .facts .fic{color:var(--on-main)}
.v4 .art{position:relative;min-height:clamp(34rem,70vh,42rem);min-width:0}
.v4 .cut{position:absolute;inset:0;width:100%;height:100%;z-index:0}
.v4 .frame{position:relative;z-index:1;margin:clamp(1.5rem,5vh,2.75rem) auto;width:min(82%,21.5rem);display:grid;gap:.9rem;padding:1.1rem 1.1rem 1.25rem;background:var(--paper-2);color:var(--text);border-radius:var(--r-xl);box-shadow:var(--shadow-phone)}
.v4 .frame-head{display:flex;align-items:center;gap:.55rem;font-size:.9375rem;font-weight:700;line-height:1.2;color:var(--text)}
.v4 .leaf-mark{width:1.6rem;height:1.6rem;flex:none;color:var(--main)}
.v4 .frame .phone{max-width:none;box-shadow:0 0 0 1px color-mix(in srgb,var(--text) 8%,transparent)}
.v4 .frame-fallback{display:grid;gap:.65rem;justify-items:center;text-align:center;padding:1rem .5rem}
.v4 .frame-fallback .leaf-mark{width:3rem;height:3rem}
.v4 .frame-brand{font-size:1.25rem;font-weight:700;letter-spacing:-.01em}
.v4 .frame-note{font-size:.9375rem;line-height:1.5;color:var(--text-muted);max-width:28ch;text-wrap:pretty}
@media (max-width:900px){
  .v4 .grid{grid-template-columns:minmax(0,1fr);gap:1.75rem;padding-block:1.25rem 1.75rem}
  .v4 .gcopy{padding-block:0}
  .v4 h1{font-size:clamp(2.4rem,10.5vw,3.1rem)}
  .v4 .facts{grid-template-columns:minmax(0,1fr)}
  .v4 .art{min-height:0;display:flex;justify-content:center;padding:1.25rem .75rem;border-radius:var(--r-xl);background:var(--paper);overflow:hidden}
  .v4 .cut{display:none}
  .v4 .frame{margin:0;width:min(100%,20rem)}
  .v4 .top .nav .quiet-link{display:none}
}
@media (prefers-reduced-motion:no-preference){
  .v4 .gcopy{animation:v4rise .56s var(--ease) both}
  .v4 .art{animation:v4rise .64s var(--ease) .1s both}
  @keyframes v4rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
}
"""

V4_HTML = """<a class="skip" href="#main">$skip</a>
<main id="main">
<section class="field" aria-labelledby="h1">
  <div class="wrap top">$brand_html$nav</div>
  <div class="wrap grid">
    <div class="gcopy">
      <h1 id="h1">$headline</h1>
      <p class="lede">$lead</p>
      $acts
      $diff
      $facts
    </div>
    <div class="art">
      <svg class="cut" viewBox="0 0 640 760" preserveAspectRatio="none" aria-hidden="true">
        <path d="M172 0C104 92 158 214 110 326C62 438 132 566 94 760H640V0Z" fill="var(--paper)"/>
      </svg>
      $art_block
    </div>
  </div>
</section>
$note
</main>"""

# ---------------------------------------------------------------- variant 5
V5_CSS = r"""
.v5 .hero{min-height:100svh;display:flex;flex-direction:column;background:var(--paper);padding-bottom:clamp(1.25rem,2.5vh,2rem)}
.v5 .top{display:flex;justify-content:space-between;align-items:center;gap:1rem;min-height:4.5rem}
.v5 .grid{flex:1;display:grid;grid-template-columns:minmax(0,1.04fr) minmax(0,.96fr);gap:clamp(1.75rem,4vw,3.5rem);align-items:center;padding-block:clamp(1rem,2vh,1.75rem)}
.v5 .copy{min-width:0;max-width:35rem}
.v5 h1{font-size:clamp(2.5rem,3.9vw,3.7rem);line-height:1.03;letter-spacing:-.035em;font-weight:700;text-wrap:balance;overflow-wrap:break-word}
.v5 .lede{margin-top:.9rem;max-width:44ch;font-size:clamp(1rem,1.2vw,1.125rem);line-height:1.55;color:var(--text-muted);text-wrap:pretty}
.v5 .acts{margin-top:1.3rem}
.v5 .diff{margin-top:.8rem}
.v5 .facts.feature{grid-template-columns:minmax(0,1fr);gap:0;margin-top:1.25rem;border-top:1px solid var(--border-strong)}
.v5 .facts.feature li{grid-template-columns:1.75rem minmax(0,1fr);gap:.65rem;padding:.55rem 0;border-bottom:1px solid var(--border-subtle)}
.v5 .fic-ring{display:grid;place-items:center;width:1.75rem;height:1.75rem;flex:none;border-radius:var(--r-pill);background:var(--main-subtle);color:var(--main)}
.v5 .fic-ring svg{width:1.05rem;height:1.05rem}
.v5 .facts.feature .ffact{font-size:.8125rem;line-height:1.45}
.v5 .arch{position:relative;min-height:clamp(35rem,72vh,43rem);border-radius:var(--r-arch);overflow:hidden;isolation:isolate;background:var(--wash);box-shadow:var(--shadow-soft)}
.v5 .arch .art{position:absolute;inset:0;width:100%;height:100%}
.v5 .phone-wrap{position:absolute;left:0;right:0;bottom:2rem;display:flex;justify-content:center;z-index:2;padding-inline:1rem}
.v5 .phone-wrap .phone{width:min(62%,280px)}
.v5 .arch .float{position:absolute;left:50%;top:11%;transform:translateX(-50%);max-width:15rem;z-index:3}
@media (max-width:900px){
  .v5 .grid{grid-template-columns:minmax(0,1fr);gap:1.75rem;padding-block:1.25rem 1.75rem}
  .v5 .copy{max-width:none}
  .v5 h1{font-size:clamp(2.35rem,10.5vw,3rem)}
  .v5 .arch{min-height:0;display:flex;flex-direction:column;align-items:center;padding:1.25rem .9rem 1.4rem;border-radius:var(--r-xl)}
  .v5 .phone-wrap{position:static;padding-inline:0;order:1}
  .v5 .phone-wrap .phone{width:min(17rem,100%)}
  .v5 .arch .float{display:none}
  .v5 .top .nav .quiet-link{display:none}
}
@media (prefers-reduced-motion:no-preference){
  .v5 .copy{animation:v5rise .56s var(--ease) both}
  .v5 .arch{animation:v5rise .64s var(--ease) .08s both}
  @keyframes v5rise{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
}
"""

V5_HTML = """<a class="skip" href="#main">$skip</a>
<main id="main">
<section class="hero" aria-labelledby="h1">
  <div class="wrap top">$brand_html$nav</div>
  <div class="wrap grid">
    <div class="copy">
      <h1 id="h1">$headline</h1>
      <p class="lede">$lead</p>
      $acts
      $diff
      $facts
    </div>
    <div class="arch">
      <svg class="art" viewBox="0 0 560 700" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <circle cx="280" cy="200" r="190" fill="var(--sun-soft)"/>
        <circle cx="280" cy="200" r="112" fill="var(--sun)"/>
        <path d="M0 430C96 380 190 392 274 430C356 468 452 462 560 402V700H0Z" fill="var(--leaf)"/>
        <path d="M0 520C112 474 224 500 316 534C399 564 486 560 560 528V700H0Z" fill="var(--leaf-2)"/>
        <path d="M0 610C132 570 252 600 348 628C430 652 504 646 560 620V700H0Z" fill="var(--leaf-deep)"/>
        <path d="M92 250C148 216 216 228 244 280C192 318 120 308 92 250Z" fill="var(--main)"/>
        <path d="M102 254C154 266 198 282 232 306" fill="none" stroke="var(--wash)" stroke-width="6" stroke-linecap="round"/>
        <path d="M468 286C424 254 366 264 340 312C386 346 448 334 468 286Z" fill="var(--leaf-2)"/>
        <path d="M456 292C414 302 378 318 352 338" fill="none" stroke="var(--wash)" stroke-width="5" stroke-linecap="round"/>
        <path d="M190 430C250 400 330 408 372 450" fill="none" stroke="var(--sun)" stroke-width="10" stroke-linecap="round"/>
        <path d="M404 520C444 500 500 508 528 544" fill="none" stroke="var(--wash)" stroke-width="8" stroke-linecap="round"/>
      </svg>
      $phone_wrap
      $arch_float
    </div>
  </div>
</section>
$note
</main>"""

# ---------------------------------------------------------------- chooser
CHOOSE_CSS = r"""
.choose{background:var(--paper);color:var(--text)}
.choose .head{padding-block:clamp(2.5rem,7vh,5rem) clamp(1.5rem,4vh,2.5rem);max-width:54rem}
.choose .brand{font-family:var(--font-mono);font-size:.8125rem;font-weight:500;color:var(--text-muted);margin-bottom:1rem}
.choose h1{font-size:clamp(2.25rem,4.6vw,3.875rem);line-height:1.02;letter-spacing:-.03em;font-weight:700;text-wrap:balance}
.choose .lede{font-size:clamp(1.0625rem,1.4vw,1.1875rem);line-height:1.55;color:var(--text-muted);max-width:58ch;margin-top:1.25rem;text-wrap:pretty}
.choose .refs-block{display:flex;flex-wrap:wrap;align-items:baseline;gap:.35rem 1rem;margin-top:1.25rem;padding-top:.85rem;border-top:1px solid var(--border)}
.choose .refs-k{font-size:.9375rem;font-weight:700;color:var(--text)}
.choose .refs{list-style:none;display:flex;flex-wrap:wrap;gap:.35rem 1.1rem;font-size:.875rem;line-height:1.45;color:var(--text-muted)}
.choose .refs li{display:flex;align-items:baseline;gap:.4rem;max-width:38ch;text-wrap:pretty}
.choose .refs li::before{content:"";width:.35rem;height:.35rem;flex:none;border-radius:var(--r-pill);background:var(--main);transform:translateY(-.2rem)}
.choose .list{list-style:none;border-top:1px solid var(--border-strong);margin-bottom:clamp(2rem,5vh,3rem)}
.choose .item{display:grid;grid-template-columns:3.25rem minmax(0,1fr) auto;gap:1.5rem;align-items:start;padding-block:1.5rem;border-bottom:1px solid var(--border)}
.choose .num{font-family:var(--font-mono);font-size:.8125rem;color:var(--text-muted);padding-top:.375rem;font-variant-numeric:tabular-nums}
.choose h2{font-size:clamp(1.25rem,2vw,1.625rem);line-height:1.2;letter-spacing:-.02em;font-weight:600;text-wrap:balance}
.choose .desc{font-size:.9375rem;line-height:1.55;color:var(--text-muted);max-width:60ch;margin-top:.5rem;text-wrap:pretty}
.choose .tags{display:flex;flex-wrap:wrap;gap:.375rem 1.5rem;margin-top:.75rem;font-family:var(--font-mono);font-size:.8125rem;color:var(--text-muted)}
.choose .tags b{font-weight:500;color:var(--text)}
.choose .open{display:inline-flex;align-items:center;justify-content:center;min-height:44px;min-width:44px;padding:.625rem 1.125rem;border:1px solid var(--border-strong);border-radius:var(--r-pill);font-size:.9375rem;font-weight:600;text-decoration:none;white-space:nowrap}
.choose .open:hover{border-color:var(--text);background:var(--surface-hover)}
.choose .workflow{border-left:2px solid var(--accent);padding:.25rem 0 .25rem 1rem;max-width:64ch;font-size:.9375rem;line-height:1.55;color:var(--text-muted);margin-bottom:clamp(2.5rem,6vh,4rem);text-wrap:pretty}
@media (max-width:680px){
  .choose .item{grid-template-columns:2.25rem minmax(0,1fr);gap:.75rem 1rem;row-gap:1rem}
  .choose .open{grid-column:2;justify-self:start}
}
@media (prefers-reduced-motion:no-preference){
  .choose .open{transition:background-color .12s var(--ease),border-color .12s var(--ease)}
}
"""

CHOOSE_HTML = """<a class="skip" href="#main">$skip</a>
<main id="main" class="wrap">
  <header class="head">
    <p class="brand">$brand</p>
    <h1>$choose_title</h1>
    <p class="lede">$choose_lead</p>
    $refs
  </header>
  <ol class="list">
$items
  </ol>
  <p class="workflow">$workflow</p>
</main>"""

COMMON_TOKENS = (
    '--font-mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;'
    '--ease:cubic-bezier(.2,.7,.2,1);'
    '--r-xs:8px;--r-sm:14px;--r-md:22px;--r-lg:32px;--r-xl:44px;'
    '--r-arch:280px 280px 40px 40px;--r-pill:999px;'
    '--paper:color-mix(in srgb,var(--bg) 93%,var(--warning) 7%);'
    '--paper-2:color-mix(in srgb,var(--bg) 87%,var(--warning) 13%);'
    '--wash:color-mix(in srgb,var(--main-subtle) 78%,var(--warning) 7%);'
    '--wash-2:color-mix(in srgb,var(--main-subtle) 55%,var(--warning) 10%);'
    '--leaf:color-mix(in srgb,var(--main) 18%,var(--bg));'
    '--leaf-2:color-mix(in srgb,var(--main) 32%,var(--bg));'
    '--leaf-deep:color-mix(in srgb,var(--main) 48%,var(--bg));'
    '--warm-mix:color-mix(in srgb,var(--accent) 38%,var(--warning) 62%);'
    '--sun:color-mix(in srgb,var(--warm-mix) 62%,var(--bg) 38%);'
    '--sun-soft:color-mix(in srgb,var(--warm-mix) 20%,var(--bg) 80%);'
    '--shadow-soft:0 0 0 1px color-mix(in srgb,var(--text) 6%,transparent),0 26px 50px -30px color-mix(in srgb,var(--tone-dark) 46%,transparent);'
    '--shadow-phone:0 0 0 1px color-mix(in srgb,var(--border-strong) 55%,transparent),0 26px 44px -22px color-mix(in srgb,var(--tone-dark) 58%,transparent);'
    '--shadow-float:0 14px 32px -16px color-mix(in srgb,var(--tone-dark) 42%,transparent)'
)


def esc(v) -> str:
    return html.escape(str(v), quote=True)


def words(s: str) -> int:
    return len(re.sub(r"<[^>]+>", " ", s).split())


def validate(brief: dict) -> list[str]:
    errs = []
    for key in ("brand", "main", "headline", "lead", "primary"):
        if not isinstance(brief.get(key), str) or not brief[key].strip():
            errs.append(f"missing required field: {key}")
    if isinstance(brief.get("main"), str) and not MAIN_RE.match(brief["main"]):
        errs.append("main must be a 6-digit hex colour, e.g. #2563EB")
    mode = brief.get("mode", "system")
    if mode not in ("system", "light", "dark"):
        errs.append("mode must be system, light or dark")
    lang = brief.get("lang", "en")
    if not re.match(r"^[a-z]{2}(-[A-Za-z]{2,8})?$", str(lang)):
        errs.append("lang must be a language tag such as en or hu")
    if isinstance(brief.get("headline"), str):
        n = words(brief["headline"])
        if n > 12:
            errs.append(f"headline has {n} words; keep it to 3-7 (max 12)")
        if n < 2:
            errs.append("headline is too short; use 3-7 words")
    if isinstance(brief.get("primary"), str) and len(brief["primary"]) > 48:
        errs.append("primary label is too long; use 1-3 words")
    for key in ("adjectives", "avoid"):
        v = brief.get(key, [])
        if not isinstance(v, list) or any(not isinstance(x, str) for x in v):
            errs.append(f"{key} must be a list of strings")

    font = brief.get("font")
    if font is not None:
        if not isinstance(font, str) or font not in FONT_FAMILIES:
            errs.append("font must be one of: " + ", ".join(FONT_FAMILIES))

    refs = brief.get("references")
    if refs is not None:
        if not isinstance(refs, list) or any(not isinstance(x, str) for x in refs):
            errs.append("references must be a list of strings")
        elif len(refs) > MAX_REFS:
            errs.append(f"references allows at most {MAX_REFS} entries")
        else:
            for i, r in enumerate(refs):
                if not r.strip():
                    errs.append(f"references[{i}] must be a non-empty string")
                elif len(r.strip()) > MAX_REF_CHARS:
                    errs.append(f"references[{i}] is {len(r.strip())} chars; keep it to {MAX_REF_CHARS}")

    logo = brief.get("logo")
    if logo is not None:
        if not isinstance(logo, str) or not logo.strip():
            errs.append("logo must be a non-empty inline SVG string")
        else:
            size = len(logo.encode("utf-8"))
            if size > MAX_LOGO_BYTES:
                errs.append(f"logo is {size} bytes; keep it at or under {MAX_LOGO_BYTES} bytes")
            if not re.search(r"<svg\b", logo, re.I) or not re.search(r"</svg\s*>", logo, re.I):
                errs.append("logo must be a complete inline <svg> element")
            if LOGO_BAD_RE.search(logo):
                errs.append("logo contains disallowed content (script, event handler, foreignObject, javascript or url)")

    app = brief.get("app")
    if app is not None:
        if not isinstance(app, dict):
            errs.append("app must be an object with label, fields and/or lines")
        else:
            for key in ("label", "meta", "action", "altAction", "note"):
                if key in app and app[key] is not None:
                    if not isinstance(app[key], str) or not app[key].strip():
                        errs.append(f"app.{key} must be a non-empty string")
                    else:
                        limit = {"label": MAX_APP_LABEL_CHARS, "meta": MAX_APP_TEXT_CHARS,
                                 "action": 48, "altAction": 48, "note": MAX_APP_NOTE_CHARS}[key]
                        if len(app[key].strip()) > limit:
                            errs.append(f"app.{key} is {len(app[key].strip())} chars; keep it to {limit}")
            fields = app.get("fields", [])
            if not isinstance(fields, list) or any(not isinstance(x, str) for x in fields):
                errs.append("app.fields must be a list of strings")
            elif len(fields) > MAX_APP_FIELDS:
                errs.append(f"app.fields allows at most {MAX_APP_FIELDS} labels")
            else:
                for i, f in enumerate(fields):
                    if not f.strip():
                        errs.append(f"app.fields[{i}] must be a non-empty string")
                    elif len(f.strip()) > MAX_APP_FIELD_CHARS:
                        errs.append(f"app.fields[{i}] is {len(f.strip())} chars; keep it short ({MAX_APP_FIELD_CHARS})")
            lines = app.get("lines", [])
            if not isinstance(lines, list) or any(not isinstance(x, str) for x in lines):
                errs.append("app.lines must be a list of strings")
            elif len(lines) > MAX_APP_LINES:
                errs.append(f"app.lines allows at most {MAX_APP_LINES} lines")

    if brief.get("differentiator") is not None:
        v = brief["differentiator"]
        if not isinstance(v, str) or not v.strip():
            errs.append("differentiator must be a non-empty string")
        elif len(v.strip()) > MAX_DIRECTION_CHARS:
            errs.append(f"differentiator is {len(v.strip())} chars; keep it to {MAX_DIRECTION_CHARS}")
    five, alias = brief.get("fiveSecond"), brief.get("five_second")
    if five is not None and alias is not None and five != alias:
        errs.append("fiveSecond and five_second are aliases; pass one (or the same value)")
    if five is not None:
        if not isinstance(five, str) or not five.strip():
            errs.append("fiveSecond must be a non-empty string")
        elif len(five.strip()) > MAX_DIRECTION_CHARS:
            errs.append(f"fiveSecond is {len(five.strip())} chars; keep it to {MAX_DIRECTION_CHARS}")
    elif alias is not None:
        if not isinstance(alias, str) or not alias.strip():
            errs.append("five_second must be a non-empty string")
        elif len(alias.strip()) > MAX_DIRECTION_CHARS:
            errs.append(f"five_second is {len(alias.strip())} chars; keep it to {MAX_DIRECTION_CHARS}")
    facts = brief.get("facts")
    if facts is not None:
        if not isinstance(facts, list):
            errs.append("facts must be a list of {fact, source} objects")
        elif len(facts) > MAX_FACTS:
            errs.append(f"facts allows at most {MAX_FACTS} entries (got {len(facts)})")
        else:
            for i, f in enumerate(facts):
                if not isinstance(f, dict):
                    errs.append(f"facts[{i}] must be an object with fact and source")
                    continue
                for key, limit in (("fact", MAX_FACT_CHARS), ("source", MAX_SOURCE_CHARS)):
                    v = f.get(key)
                    if not isinstance(v, str) or not v.strip():
                        errs.append(f"facts[{i}].{key} must be a non-empty string")
                    elif len(v.strip()) > limit:
                        errs.append(f"facts[{i}].{key} is {len(v.strip())} chars; keep it to {limit}")
                where = f.get("where")
                if where is not None:
                    if not isinstance(where, str):
                        errs.append(f"facts[{i}].where must be a string")
                    elif len(where.strip()) > MAX_WHERE_CHARS:
                        errs.append(f"facts[{i}].where is {len(where.strip())} chars; keep it to {MAX_WHERE_CHARS}")
    return errs


def strings_for(lang: str) -> dict:
    return STR["hu"] if str(lang).lower().startswith("hu") else STR["en"]


def favicon(main: str, n: int) -> str:
    mark = FAV_MARKS[(n - 1) % len(FAV_MARKS)].replace("currentColor", "#FFFFFF")
    raw = (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
        f'<rect width="32" height="32" rx="9" fill="{main}"/>{mark}</svg>'
    )
    return "data:image/svg+xml," + quote(raw, safe="")


def token_css(main: str, font=None) -> str:
    if font:
        fam = f'"{font}",ui-sans-serif,system-ui,-apple-system,"Segoe UI",Roboto,sans-serif'
    else:
        fam = '"Helvetica Neue",Helvetica,Arial,ui-sans-serif,system-ui,sans-serif'
    return palette_css(build_palette(main)) + (
        f"\n:root{{color-scheme:light dark;--font-sans:{fam};--font-display:{fam};{COMMON_TOKENS}}}\n"
    )


def font_link(brief: dict) -> str:
    font = brief.get("font")
    if not font:
        return ""
    q = FONT_FAMILIES[font]
    return (
        '<link rel="preconnect" href="https://fonts.googleapis.com">\n'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
        f'<link href="https://fonts.googleapis.com/css2?family={q}&amp;display=swap" rel="stylesheet">\n'
    )


def build_page(brief: dict, lang_code: str, body_class: str, css: str, body: str, fav_idx: int) -> str:
    theme = brief.get("mode", "system")
    theme_attr = f' data-theme="{theme}"' if theme in ("light", "dark") else ""
    title = f"{esc(brief['brand'])}: {esc(brief['headline'])}"
    desc = esc(brief["lead"])
    return (
        "<!doctype html>\n"
        f'<html lang="{esc(lang_code)}"{theme_attr}>\n<head>\n'
        '<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{title}</title>\n"
        f'<meta name="description" content="{desc}">\n'
        f'<link rel="icon" href="{favicon(brief["main"], fav_idx)}">\n'
        + font_link(brief)
        + "<style>\n"
        + token_css(brief["main"], brief.get("font"))
        + BASE_CSS + css + "\n</style>\n</head>\n"
        f'<body class="{body_class}">\n{body}\n</body>\n</html>\n'
    )


def note_html(brief: dict, s: dict, n: int) -> str:
    body = s["preview_body"].format(brand=esc(brief["brand"]), primary=esc(brief["primary"]))
    return (
        '<section class="note" id="start" aria-labelledby="note-title"><div class="wrap">'
        f'<p class="k">{esc(s["dir_of"].format(n=n))}</p>'
        f'<h2 id="note-title">{esc(s["preview_title"])}</h2>'
        f"<p>{body}</p>"
        f'<p><a href="index.html">{esc(s["preview_link"])}</a></p>'
        "</div></section>"
    )


def secondary_link(brief: dict, cls: str, href: str) -> str:
    label = brief.get("secondary")
    if not label:
        return ""
    return f'<a class="{cls}" href="{href}">{esc(label)}</a>'


def five_second_for(brief: dict):
    v = brief.get("fiveSecond")
    return v if v is not None else brief.get("five_second")


def sanitize_logo(logo: str) -> str:
    svg = logo.strip()
    m = re.match(r"<svg\b([^>]*)>", svg, re.S | re.I)
    if not m:
        return ""
    attrs = m.group(1)
    extras = []
    if not re.search(r"\bclass\s*=", attrs, re.I):
        extras.append(' class="logo"')
    else:
        attrs = re.sub(
            r"\bclass\s*=\s*([\"'])(.*?)\1",
            lambda cm: f'class="logo {cm.group(2)}"',
            attrs, count=1, flags=re.S | re.I,
        )
    if not re.search(r"\baria-hidden\s*=", attrs, re.I) and not re.search(r"\brole\s*=", attrs, re.I):
        extras.append(' aria-hidden="true"')
    svg = svg[:m.start(1)] + attrs + "".join(extras) + svg[m.end(1):]

    def repl(cm):
        h = cm.group(0).lower()
        if h in ("#fff", "#ffffff"):
            return "var(--logo-on, var(--on-main))"
        return "var(--logo-ink, var(--main))"

    return re.sub(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", repl, svg)


def brand_mark(brief: dict, n: int) -> str:
    if brief.get("logo"):
        return sanitize_logo(brief["logo"])
    return (
        '<span class="mark-box" aria-hidden="true"><svg viewBox="0 0 32 32">'
        + FAV_MARKS[(n - 1) % len(FAV_MARKS)] + "</svg></span>"
    )


def brand_html(brief: dict, n: int) -> str:
    return f'<span class="brand">{brand_mark(brief, n)}<span>{esc(brief["brand"])}</span></span>'


def nav_html(brief: dict, s: dict, secondary_cls="quiet-link", cta_cls=None) -> str:
    parts = []
    if brief.get("secondary"):
        parts.append(f'<a class="{secondary_cls}" href="#start">{esc(brief["secondary"])}</a>')
    if cta_cls:
        parts.append(f'<a class="nav-cta" href="#start">{esc(brief["primary"])}</a>')
    if not parts:
        return ""
    return f'<nav class="nav" aria-label="{esc(s["nav"])}">' + "".join(parts) + "</nav>"


def actions_html(brief: dict, primary_cls="btn btn-solid", secondary_cls="btn btn-ghost") -> str:
    primary = f'<a class="{primary_cls}" href="#start">{esc(brief["primary"])}</a>'
    return f'<div class="acts">{primary}{secondary_link(brief, secondary_cls, "#start")}</div>'


def icon_svg(idx: int, cls: str = "fic") -> str:
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true">{ICONS[idx % len(ICONS)]}</svg>'


def diff_html(brief: dict, cls: str = "diff") -> str:
    d = brief.get("differentiator")
    if not d:
        return ""
    return f'<p class="{cls}">{icon_svg(0, "diff-ic")}<span>{esc(d)}</span></p>'


def facts_html(brief: dict, feature: bool = False) -> str:
    facts = brief.get("facts") or []
    if not facts:
        return ""
    items = []
    for i, f in enumerate(facts):
        fact = f.get("fact", "")
        if feature:
            icon = f'<span class="fic-ring">{icon_svg(i)}</span>'
            src = f'<span class="fsrc">{esc(f.get("source", ""))}</span>' if f.get("source") else ""
            items.append(f'<li>{icon}<span class="ftxt"><span class="ffact">{esc(fact)}</span>{src}</span></li>')
        else:
            items.append(f'<li>{icon_svg(i)}<span class="ftxt"><span class="ffact">{esc(fact)}</span></span></li>')
    cls = "facts feature" if feature else "facts"
    return f'<ul class="{cls}">' + "".join(items) + "</ul>"


def short_notes(brief: dict, count: int = 2, limit: int = 48) -> list[str]:
    out = []
    for f in brief.get("facts") or []:
        text = (f.get("fact") or "").strip() if isinstance(f, dict) else ""
        if not text:
            continue
        chunk = re.split(r"[.;:]", text)[0].strip(" ,")
        if len(chunk) > limit:
            first = chunk.split(",")[0].strip()
            if 12 <= len(first) <= limit:
                chunk = first
        while len(chunk) > limit and " " in chunk:
            chunk = chunk.rsplit(" ", 1)[0]
        chunk = chunk.rstrip(" ,;:-")
        tail = chunk.rsplit(" ", 1)
        if len(tail) == 2 and tail[1].lower() in {"against", "and", "with", "for", "to", "in", "of", "a", "an", "the", "or", "on", "by", "from"}:
            chunk = tail[0].rstrip(" ,;:-")
        if chunk:
            out.append(chunk)
        if len(out) >= count:
            break
    return out


def float_pill(note: str, idx: int, cls: str) -> str:
    return f'<span class="float {cls}">{icon_svg(idx)}<span>{esc(note)}</span></span>'


def floats_html(brief: dict, prefix: str, count: int = 2) -> str:
    notes = short_notes(brief, count=count)
    classes = ["fa", "fb", "fc"]
    return "".join(float_pill(n, i, f"{prefix} {classes[i] if i < len(classes) else 'fa'}") for i, n in enumerate(notes))


def phone_html(brief: dict, s: dict, n: int, extra_cls: str = "") -> str:
    app = brief.get("app")
    if not app:
        return ""
    fields = [str(x).strip() for x in (app.get("fields") or []) if str(x).strip()]
    lines = [str(x).strip() for x in (app.get("lines") or []) if str(x).strip()]
    label = (app.get("label") or s["app_default"]).strip()
    meta = (app.get("meta") or "").strip()
    action = (app.get("action") or "").strip()
    alt = (app.get("altAction") or "").strip()
    note = (app.get("note") or "").strip()

    aria_parts = [label]
    if meta:
        aria_parts.append(meta)
    if fields:
        aria_parts.append(", ".join(fields))
    if lines and not fields:
        aria_parts.append("; ".join(lines))
    if action:
        aria_parts.append(action)
    if alt:
        aria_parts.append(alt)
    aria = ". ".join(aria_parts)

    head = (
        '<div class="app-head">' + brand_mark(brief, n)
        + f'<div class="app-headtext"><span class="app-title">{esc(label)}</span>'
        + (f'<span class="app-meta">{esc(meta)}</span>' if meta else "")
        + "</div></div>"
    )
    body = ""
    if fields:
        body += '<div class="app-fields">' + "".join(
            f'<div class="afield"><span class="af-label">{esc(f)}</span><span class="af-box" aria-hidden="true"></span></div>'
            for f in fields
        ) + "</div>"
    if lines:
        body += '<ul class="app-lines">' + "".join(f"<li>{esc(x)}</li>" for x in lines) + "</ul>"
    actions = ""
    if action or alt:
        actions = '<div class="app-actions">' + (
            f'<span class="app-action">{esc(action)}</span>' if action else ""
        ) + (f'<span class="app-alt">{esc(alt)}</span>' if alt else "") + "</div>"
    note_html_ = f'<p class="app-note">{esc(note)}</p>' if note else ""
    cls = "phone" + (" dense" if len(fields) >= 5 else "") + (f" {extra_cls}" if extra_cls else "")
    return (
        f'<div class="{cls}" role="img" aria-label="{esc(aria)}">'
        f'<div class="phone-screen">{head}{body}{actions}{note_html_}</div></div>'
    )


def v1_stage(brief: dict, s: dict, n: int) -> str:
    phone = phone_html(brief, s, n)
    wrap = f'<div class="phone-wrap">{phone}</div>' if phone else ""
    return wrap + floats_html(brief, "v1")


def v2_waves(brief: dict, s: dict, n: int) -> tuple[str, str]:
    phone = phone_html(brief, s, n)
    wrap = f'<div class="phone-wrap">{phone}</div>' if phone else ""
    return wrap, floats_html(brief, "v2")


def v3_scene(brief: dict, s: dict, n: int) -> tuple[str, str]:
    phone = phone_html(brief, s, n)
    wrap = f'<div class="phone-wrap">{phone}</div>' if phone else ""
    notes = short_notes(brief, count=1)
    note = float_pill(notes[0], 1, "v3 scene-note") if notes else ""
    return wrap, note


def v4_frame(brief: dict, s: dict, n: int) -> str:
    phone = phone_html(brief, s, n)
    leaf = f'<svg class="leaf-mark" viewBox="0 0 24 24" aria-hidden="true"><path d="{LEAF_PATH}" fill="currentColor"/></svg>'
    fallback = ""
    if not phone:
        notes = short_notes(brief, count=1)
        note = f'<p class="frame-note">{esc(notes[0])}</p>' if notes else ""
        fallback = (
            '<div class="frame-fallback">' + leaf
            + f'<p class="frame-brand">{esc(brief["brand"])}</p>{note}</div>'
        )
    return (
        '<div class="frame">'
        f'<div class="frame-head">{leaf}<span>{esc(brief["brand"])}</span></div>'
        f'{phone}{fallback}</div>'
    )


def v5_arch(brief: dict, s: dict, n: int) -> tuple[str, str]:
    phone = phone_html(brief, s, n)
    wrap = f'<div class="phone-wrap">{phone}</div>' if phone else ""
    notes = short_notes(brief, count=1)
    note = float_pill(notes[0], 0, "v5") if notes else ""
    return wrap, note


def render_variant(brief: dict, idx: int) -> str:
    n = idx + 1
    s = strings_for(brief.get("lang", "en"))
    common = {
        "skip": esc(s["skip"]),
        "headline": esc(brief["headline"]),
        "lead": esc(brief["lead"]),
        "note": note_html(brief, s, n),
        "brand_html": brand_html(brief, n),
    }
    if idx == 0:
        body = Template(V1_HTML).substitute(
            **common,
            nav=nav_html(brief, s, "quiet-link", cta_cls="nav-cta"),
            acts=actions_html(brief, "btn btn-solid", "btn btn-quiet"),
            diff=diff_html(brief),
            facts=facts_html(brief),
            stage_extra=v1_stage(brief, s, n),
        )
        css = V1_CSS
    elif idx == 1:
        wrap, floats = v2_waves(brief, s, n)
        body = Template(V2_HTML).substitute(
            **common,
            nav=nav_html(brief, s, "quiet-link", cta_cls="nav-cta"),
            acts=actions_html(brief, "btn btn-solid", "btn btn-ghost"),
            diff=diff_html(brief),
            facts=facts_html(brief),
            phone_wrap=wrap,
            floats=floats,
        )
        css = V2_CSS
    elif idx == 2:
        scene_phone, scene_float = v3_scene(brief, s, n)
        body = Template(V3_HTML).substitute(
            **common,
            nav=nav_html(brief, s, "quiet-link"),
            acts=actions_html(brief, "btn btn-solid", "btn btn-ghost"),
            diff=diff_html(brief),
            facts=facts_html(brief),
            scene_phone=scene_phone,
            scene_float=scene_float,
        )
        css = V3_CSS
    elif idx == 3:
        body = Template(V4_HTML).substitute(
            **common,
            nav=nav_html(brief, s, "quiet-link"),
            acts=actions_html(brief, "btn btn-light", "btn btn-outline"),
            diff=diff_html(brief),
            facts=facts_html(brief),
            art_block=v4_frame(brief, s, n),
        )
        css = V4_CSS
    else:
        arch_phone, arch_float = v5_arch(brief, s, n)
        body = Template(V5_HTML).substitute(
            **common,
            nav=nav_html(brief, s, "quiet-link", cta_cls="nav-cta"),
            acts=actions_html(brief, "btn btn-solid", "btn btn-ghost"),
            diff=diff_html(brief),
            facts=facts_html(brief, feature=True),
            phone_wrap=arch_phone,
            arch_float=arch_float,
        )
        css = V5_CSS
    return build_page(brief, brief.get("lang", "en"), f"v{n}", css, body, n)


def render_index(brief: dict) -> str:
    s = strings_for(brief.get("lang", "en"))
    lang_key = "hu" if str(brief.get("lang", "en")).lower().startswith("hu") else "en"
    items = []
    for i, v in enumerate(VARIANTS, 1):
        tags = []
        if brief.get("differentiator"):
            tags.append(f'<span><b>{esc(s["one_idea"])}:</b> {esc(brief["differentiator"])}</span>')
        five = five_second_for(brief)
        if five:
            tags.append(f'<span><b>{esc(s["five_second"])}:</b> {esc(five)}</span>')
        if brief.get("adjectives"):
            tags.append(f'<span><b>{esc(s["leans"])}:</b> {esc(", ".join(brief["adjectives"]))}</span>')
        if brief.get("avoid"):
            tags.append(f'<span><b>{esc(s["leaves"])}:</b> {esc(", ".join(brief["avoid"]))}</span>')
        tag_html = f'<p class="tags">{"".join(tags)}</p>' if tags else ""
        items.append(
            f'  <li class="item">\n'
            f'    <span class="num">{i:02d}</span>\n'
            f'    <div class="body">\n'
            f'      <h2>{esc(v["label"][lang_key])}</h2>\n'
            f'      <p class="desc">{esc(v["desc"][lang_key])}</p>\n'
            f'      {tag_html}\n'
            f'    </div>\n'
            f'    <a class="open" href="variant-{i}.html">{esc(s["open"].format(n=i))}</a>\n'
            f'  </li>'
        )
    refs = brief.get("references") or []
    refs_html = ""
    if refs:
        lis = "".join(f"<li>{esc(r)}</li>" for r in refs)
        refs_html = (
            f'<div class="refs-block"><p class="refs-k">{esc(s["refs"])}</p>'
            f'<ul class="refs">{lis}</ul></div>'
        )
    body = Template(CHOOSE_HTML).substitute(
        skip=esc(s["skip"]), brand=esc(brief["brand"]),
        choose_title=esc(s["choose_title"].format(brand=brief["brand"])),
        choose_lead=esc(s["choose_lead"]),
        refs=refs_html,
        items="\n".join(items),
        workflow=esc(s["workflow"]),
    )
    return build_page(brief, brief.get("lang", "en"), "choose", CHOOSE_CSS, body, 2)


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Generate five art-directed first-screen style variants from a brief."
    )
    ap.add_argument("brief", nargs="?", help="path to brief.json")
    ap.add_argument("--out", default="variants", help="output directory (default: variants)")
    ap.add_argument("--schema", action="store_true", help="print the brief schema and exit")
    a = ap.parse_args()

    if a.schema:
        print(json.dumps(SCHEMA, indent=2, ensure_ascii=False))
        return 0
    if not a.brief:
        ap.error("brief.json is required (or pass --schema)")

    try:
        brief = json.loads(Path(a.brief).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        print(f"error: cannot read brief: {e}", file=sys.stderr)
        return 2
    if not isinstance(brief, dict):
        print("error: brief must be a JSON object", file=sys.stderr)
        return 2
    errs = validate(brief)
    if errs:
        for e in errs:
            print(f"error: {e}", file=sys.stderr)
        return 2

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    written = []
    for i in range(len(VARIANTS)):
        p = out / f"variant-{i + 1}.html"
        p.write_text(render_variant(brief, i), encoding="utf-8")
        written.append(p)
    idx = out / "index.html"
    idx.write_text(render_index(brief), encoding="utf-8")
    written.append(idx)

    print("variants written:")
    for p in written:
        print(" ", p)
    print("\nopen the chooser:")
    print(" ", idx)
    return 0


if __name__ == "__main__":
    sys.exit(main())
