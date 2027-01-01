#!/bin/sh
# Budget, frontmatter, attribution and portability checks for the skill set.
# usage: sh dev/tests/skills-test.sh

set -u

ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}

exec "$PYTHON" - "$ROOT" <<'PY'
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(sys.argv[1])
SKILLS = ROOT / "skills"
RULES = ROOT / "rules/global.md"
MAX_DESC_WORDS = 35
MAX_BODY_LINES = 150
MAX_RULE_LINES = 20
FORBIDDEN = re.compile(
    r"disable-model-invocation|argument-hint|Claude Code|Codex|~/\\.|"
    r"subagent_type|Skill tool|Task tool|TypeScript|React|Next\\.js|"
    r"Tailwind|shadcn|pstack-models|Vue|Angular|Django|Rails|Laravel|"
    r"Flask|FastAPI|SwiftUI|Jetpack Compose"
)
UPSTREAM = re.compile(
    r"mattpocock|addyosmani|pstack|janestreet|blader|DietrichGebert|latent-spaces|coreyhaines31"
)

passed = 0
failed = 0


def ok(label):
    global passed
    passed += 1
    print("ok    %s" % label)


def bad(label):
    global failed
    failed += 1
    print("FAIL  %s" % label)


def read_text(path):
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


def read_bytes(path):
    try:
        return path.read_bytes()
    except OSError:
        return b""


# A backticked other-skill name in the body is a hidden prerequisite. The only
# sanctioned places are a Related: line (with a fallback), loop's composition
# steps and router's table, which are the contract. The source line is exempt.
MENTION_TOKEN = re.compile(r"`[A-Za-z0-9_.-]+`")


def check_mentions(text, self_name, known):
    for lineno, line in enumerate(text.splitlines(), 1):
        if line.startswith("Related:") or line.startswith(">"):
            continue
        for token in MENTION_TOKEN.findall(line):
            name = token[1:-1]
            if name in known and name != self_name:
                return "%d: names %s outside a Related line" % (lineno, name)
    return ""


# A Related: clause is <skill> (fallback: <text>), comma-separated. The fallback
# states what to do when that skill is not installed.
RELATED_CLAUSE = re.compile(r"^`[A-Za-z0-9_.-]+` \(fallback: [^)]+\)$")


def check_related(text, known):
    for lineno, line in enumerate(text.splitlines(), 1):
        if not line.startswith("Related:"):
            continue
        rest = line[len("Related:"):].lstrip(" \t")
        if rest == "":
            return "%d: empty Related line" % lineno
        for raw in rest.split(","):
            clause = raw.strip(" \t")
            if not RELATED_CLAUSE.fullmatch(clause):
                return "%d: clause is not <skill> (fallback: <text>): %s" % (lineno, clause)
            token = clause[1:].split("`", 1)[0]
            if token not in known:
                return "%d: Related names an unknown skill: %s" % (lineno, token)
    return ""


def first_field(lines, prefix):
    pattern = re.compile(r"^" + re.escape(prefix) + r": *")
    for line in lines:
        match = pattern.match(line)
        if match:
            return line[match.end():]
    return ""


def skill_files(base):
    for dirpath, dirnames, filenames in os.walk(base):
        dirnames[:] = sorted(
            name for name in dirnames
            if not name.startswith(".") and name != "__pycache__"
        )
        for filename in sorted(filenames):
            if filename.startswith(".") or filename.endswith(".pyc") or "__pycache__" in filename:
                continue
            path = Path(dirpath) / filename
            if path.is_file():
                yield path


skill_dirs = []
if SKILLS.is_dir():
    skill_dirs = sorted(
        path for path in SKILLS.iterdir()
        if not path.name.startswith(".")
        and path.is_dir()
        and (path / "SKILL.md").is_file()
    )
skill_names = [path.name for path in skill_dirs]
known = set(skill_names)

for skill_dir in skill_dirs:
    name = skill_dir.name
    file = skill_dir / "SKILL.md"
    text = read_text(file)
    lines = text.splitlines()

    fm_name = first_field(lines, "name")
    if fm_name == name:
        ok("%s: name matches the directory" % name)
    else:
        bad("%s: name is '%s', expected '%s'" % (name, fm_name, name))

    desc = first_field(lines, "description")
    if desc:
        words = len(desc.split())
        if words <= MAX_DESC_WORDS:
            ok("%s: description is %d words" % (name, words))
        else:
            bad("%s: description is %d words (max %d)" % (name, words, MAX_DESC_WORDS))
    else:
        bad("%s: missing description" % name)

    body_start = None
    dashes = 0
    for lineno, line in enumerate(lines, 1):
        if line == "---":
            dashes += 1
            if dashes == 2:
                body_start = lineno + 1
                break
    if body_start is not None:
        body_lines = max(0, len(lines) - body_start + 1)
        if body_lines <= MAX_BODY_LINES:
            ok("%s: body is %d lines" % (name, body_lines))
        else:
            bad("%s: body is %d lines (max %d)" % (name, body_lines, MAX_BODY_LINES))
    else:
        bad("%s: no closing frontmatter" % name)

    if re.search(r"^> Adapted from", text, re.M):
        if UPSTREAM.search(text):
            ok("%s: adapted source is named" % name)
        else:
            bad("%s: adapted source does not name the upstream" % name)
    elif re.search(r"^> Original to this repo", text, re.M):
        ok("%s: marked original" % name)
    else:
        bad("%s: missing source line" % name)

    hit = None
    for lineno, line in enumerate(lines, 1):
        if FORBIDDEN.search(line):
            hit = "%d:%s" % (lineno, line)
            break
    if hit is None:
        ok("%s: no runtime or stack token" % name)
    else:
        bad("%s: forbidden token at %s" % (name, hit))

    if name == "loop" or name == "router":
        ok("%s: composes other skills by design" % name)
    else:
        mentions = check_mentions(text, name, known)
        if not mentions:
            ok("%s: no skill named outside Related lines" % name)
        else:
            bad("%s: %s" % (name, mentions))

    related = check_related(text, known)
    if not related:
        ok("%s: every Related clause carries a fallback" % name)
    else:
        bad("%s: %s" % (name, related))

# The README is the index; a skill missing from it is invisible.
readme_text = read_text(ROOT / "README.md")
for name in skill_names:
    if ("`%s`" % name) in readme_text:
        ok("README lists %s" % name)
    else:
        bad("README does not list %s" % name)

# Every reference must be reachable from its skill; an unlinked file is dead weight.
for skill_dir in skill_dirs:
    files = list(skill_files(skill_dir))
    contents = {path: read_bytes(path) for path in files}
    skill_md = skill_dir / "SKILL.md"
    if skill_md not in contents:
        contents[skill_md] = read_bytes(skill_md)
    skill_bytes = contents[skill_md]
    for ref in files:
        if ref.name == "SKILL.md":
            continue
        rel = ref.relative_to(SKILLS).as_posix()
        name = ref.name
        needle = name.encode("utf-8", "surrogateescape")
        linked = needle in skill_bytes or any(
            needle in data for other, data in contents.items() if other != ref
        )
        if linked:
            ok("reference is linked: %s" % rel)
        else:
            bad("unlinked reference: %s" % rel)

# The PR body is the human proof gate; a missing section is a silent regression.
PR = SKILLS / "loop" / "references" / "pr.md"
if PR.is_file():
    pr_text = read_text(PR)
    pr_lines = pr_text.splitlines()
    for heading in ("What", "Why", "Could break", "ACCEPT", "Evidence"):
        if ("## %s" % heading) in pr_lines:
            ok("pr.md has the %s section" % heading)
        else:
            bad("pr.md is missing the %s section" % heading)
    for token in ("| Artifact | Path | Shows |", "docs/evidence/", "2 MB", "raw.githubusercontent.com", "Issue: #"):
        if token in pr_text:
            ok("pr.md mentions %s" % token)
        else:
            bad("pr.md does not mention %s" % token)
    if re.search(r"stop at", pr_text, re.I):
        ok("pr.md stops at the PR")
    else:
        bad("pr.md does not stop at the PR")
else:
    bad("missing loop/references/pr.md")

if RULES.is_file():
    rule_lines = read_bytes(RULES).count(b"\n")
    if rule_lines <= MAX_RULE_LINES:
        ok("rules/global.md is %d lines" % rule_lines)
    else:
        bad("rules/global.md is %d lines (max %d)" % (rule_lines, MAX_RULE_LINES))
else:
    bad("missing rules/global.md")

attributions = (
    "NOTICE.md",
    "licenses/mattpocock-skills.txt",
    "licenses/addyosmani-agent-skills.txt",
    "licenses/pstack.txt",
    "licenses/janestreet-agent-skills.txt",
    "licenses/blader-humanizer.txt",
    "licenses/dietrichgebert-ponytail.txt",
    "licenses/latent-spaces-brag.txt",
    "licenses/coreyhaines31-marketingskills.txt",
)
for rel in attributions:
    if (ROOT / rel).is_file():
        ok("attribution: %s" % rel)
    else:
        bad("missing %s" % rel)

install = ROOT / "install.sh"
if install.is_file() and b"--bin" not in read_bytes(install):
    ok("install.sh has no binary install")
else:
    bad("install.sh still mentions --bin")

for rel in (
    "verify.sh",
    "dev/eval/run.sh",
    "hooks/pre-commit",
    "rules/repo-AGENTS.md",
    "models.md",
    "docs/CONTEXT.md",
    "docs/decisions.md",
    "docs/mistakes.md",
    "docs/CONSTRAINTS.md",
    "docs/security.md",
    "docs/tracker.md",
    "scripts/prune-specs.sh",
    "scripts/tracker.sh",
    "dev/tests/tracker-test.sh",
    "scripts/check-upstream.sh",
    ".github/workflows/verify.yml",
    "extras/omp/hooks/pre/guard.js",
    "skills/agent-lab/references/selftest.py",
):
    if (ROOT / rel).is_file():
        ok("kit: %s" % rel)
    else:
        bad("missing %s" % rel)

# Self-test: the reference checks must catch a real violation in a copied skill,
# so a green run means the checks work rather than that they never fired.
with tempfile.TemporaryDirectory() as tmp:
    tmp_path = Path(tmp)

    mention_dir = tmp_path / "mention" / "verify"
    mention_dir.mkdir(parents=True)
    mention_file = mention_dir / "SKILL.md"
    source = SKILLS / "verify" / "SKILL.md"
    mention_file.write_bytes(source.read_bytes() if source.is_file() else b"")
    with mention_file.open("ab") as handle:
        handle.write(b"\nRun `tdd` first.\n")
    if check_mentions(read_text(mention_file), "verify", known):
        ok("self-test: a bare skill mention is caught")
    else:
        bad("self-test: a bare skill mention was not caught")

    fallback_dir = tmp_path / "fallback"
    fallback_dir.mkdir(parents=True)
    fallback_file = fallback_dir / "SKILL.md"
    fallback_file.write_bytes(source.read_bytes() if source.is_file() else b"")
    with fallback_file.open("ab") as handle:
        handle.write(b"\nRelated: `tdd`\n")
    if check_related(read_text(fallback_file), known):
        ok("self-test: a Related clause without a fallback is caught")
    else:
        bad("self-test: a Related clause without a fallback was not caught")

print("\n%d passed, %d failed" % (passed, failed))
sys.exit(0 if failed == 0 else 1)
PY
