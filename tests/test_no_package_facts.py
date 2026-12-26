"""No skill states a package's facts (change `commercial-portfolio`, design D-8, INV-1 and INV-2).

INV-1: no file under `skills/` states a package's duration or price: a number of days or weeks
within five words of a stage or frame word, or a currency amount within five words of a package
word. Stage names alone are allowed. INV-2: the template's field list exists in one file, so the
field line "Price and pricing basis" appears only in `offering-template.md`.

Each check is a pure function (text in, error strings out), so the regression and allowed cases run
on synthetic text; the real-tree test runs them on `skills/` and names the file and line that fail.
The word lists are in this one place; a case that trips them is reworded with placeholders, never
added to an allow-list.
"""

import re
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SKILLS = REPO / "skills"
TEMPLATE = "skills/semantic-consulting-coach/assets/offering-template.md"
TEXT_SUFFIXES = {".md", ".yaml", ".yml"}
WINDOW = 5

# "stage" and "tier" are not duration words: a CRM stage's cadence and an alert tier are not a
# package's stages (D-8 amended 2026-12-14); they stay package words for amounts.
STAGE_WORDS = ("workshop", "proof of value", "discovery", "scaling", "frame", "pilot")
PACKAGE_WORDS = ("package", "offer", "offering", "stage", "workshop", "proof of value")
FIELD_LINE = "Price and pricing basis"

NUMBER_WORDS = "one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|fortnight"
# a number (digits or a word, optionally a range), an optional qualifier word, then the unit
DURATION = re.compile(
    rf"(?:\d+|\b(?:{NUMBER_WORDS})\b)(?:\s*(?:[–-]|to)\s*(?:\d+|(?:{NUMBER_WORDS})))?"
    r"[\s-]*(?:(?:working|calendar|person|man)[\s-]+)?(?:day|week|wk|month)s?\b",
    re.IGNORECASE,
)
CURRENCY = r"€|\$|£|\bEUR\b|\bUSD\b|\bGBP\b"
AMOUNT = re.compile(
    rf"(?:{CURRENCY})\s*\d[\d.,]*\s*[kKmM]?|\d[\d.,]*\s*[kKmM]?\s*(?:{CURRENCY}|\beuros?\b)",
    re.IGNORECASE,
)


def _window(text: str, start: int, end: int) -> str:
    """The five words before `start` and the five after `end`, lower case, joined."""
    before = re.findall(r"\w+", text[:start])[-WINDOW:]
    after = re.findall(r"\w+", text[end:])[:WINDOW]
    return " ".join(before + after).lower()


def _near(window: str, words: tuple[str, ...]) -> bool:
    return any(re.search(rf"\b{re.escape(w)}", window) for w in words)


def package_fact_errors(text: str) -> list[str]:
    """INV-1: errors, each `line N: <the matched figure>`."""
    errors = []
    for pattern, words, kind in (
        (DURATION, STAGE_WORDS, "duration"),
        (AMOUNT, PACKAGE_WORDS, "amount"),
    ):
        for m in pattern.finditer(text):
            if _near(_window(text, m.start(), m.end()), words):
                line = text.count("\n", 0, m.start()) + 1
                errors.append(f"line {line}: {kind} {m.group(0).strip()!r} beside a package word")
    return sorted(errors, key=lambda e: int(e.split()[1].rstrip(":")))


def template_fields(template_text: str) -> list[str]:
    """The first cell of each row of the template's table, header and separator excluded."""
    cells = [re.match(r"\|\s*([^|]+?)\s*\|", line) for line in template_text.splitlines()]
    return [
        m.group(1)
        for m in cells
        if m and m.group(1) not in ("Field",) and not set(m.group(1)) <= {"-", " "}
    ]


def field_line_errors(path: str, text: str, fields: tuple[str, ...] = ()) -> list[str]:
    """INV-2: the field line appears only in the template, and no other file holds a table that
    restates three or more of the template's fields as rows."""
    if path == TEMPLATE:
        return []
    errors = [
        f"line {n}: the template's field line outside {TEMPLATE}"
        for n, line in enumerate(text.splitlines(), 1)
        if FIELD_LINE in line
    ]
    rows = {
        m.group(1) for line in text.splitlines() if (m := re.match(r"\|\s*([^|]+?)\s*\|", line))
    }
    restated = sorted(rows & set(fields))
    if len(restated) >= 3:
        errors.append(
            f"the template's field rows restated outside {TEMPLATE}: {', '.join(restated)}"
        )
    return errors


# --- regression cases: today's package facts, pinned from the tree (they must fail) -------------

REGRESSION = {
    "calendar-boxed duration": "| **Proof of Value** | 7–9 weeks, calendar-boxed | a safe, informed decision |",
    "the fixed frame": "whose price is the 17-day fixed frame; and a SoW whose section 4 (out)",
    "discovery workshop": "The ladder: a 3–4 day discovery workshop then the next stage",
    "a euro price beside a package": "the offer for this package costs €5,000 per client",
    "a dollar price": "the package price is $4,000 for the workshop",
    "a EUR price": "Offer: EUR 5 000 fixed",
    "a spelled-out duration": "The workshop lasts six weeks.",
    "a spelled-out count": "a two-day workshop",
    "abbreviated weeks": "workshop 2-3 wks",
    "working days": "pilot: 10 working days",
    "person-days beside a frame": "the fixed frame is 17 person-days",
    "euros in words": "the package costs 5,000 euros",
}

ALLOWED = {
    "a stage name alone": "Presale is free; the Proof of Value is a paid stage, then Scaling.",
    "the package's own duration": "the duration comes from the package document",
    "placeholders": "Duration: <duration>; price: <amount> <currency>",
    "a CRM stage's cadence": "The date follows stars and stage: three stars within 7 days; always inside the stage's days to rot.",
    "an alert tier": "# Ticket tier: the certificate expires within 14 days (page within 7 days, below).",
    "a day count far from any stage word": "Run the weekly review every Monday; reply within 2 days to the buyer's security questionnaire",
}


@pytest.mark.parametrize("name", REGRESSION)
def test_regression_case_is_caught(name):
    assert package_fact_errors(REGRESSION[name]), name


@pytest.mark.parametrize("name", ALLOWED)
def test_allowed_case_passes(name):
    assert package_fact_errors(ALLOWED[name]) == [], name


def test_field_line_is_caught_outside_the_template_only():
    line = f"| {FIELD_LINE} | <price> |"
    assert field_line_errors("skills/proposal-writing/SKILL.md", line)
    assert field_line_errors(TEMPLATE, line) == []


def test_restated_field_rows_are_caught_outside_the_template_only():
    fields = ("Promise", "Terms", "Proof", "Perks and guarantees")
    table = "| Promise | x |\n| Terms | y |\n| Proof | z |\n"
    assert field_line_errors("skills/proposal-writing/SKILL.md", table, fields)
    assert field_line_errors("skills/proposal-writing/SKILL.md", "| Terms | y |\n", fields) == []
    assert field_line_errors(TEMPLATE, table, fields) == []


# --- the real tree -------------------------------------------------------------------------------


def _skill_files() -> list[Path]:
    return sorted(p for p in SKILLS.rglob("*") if p.is_file() and p.suffix in TEXT_SUFFIXES)


def test_inv2_field_line_only_in_the_template():
    template = (REPO / TEMPLATE).read_text(encoding="utf-8")
    fields = tuple(template_fields(template))
    assert FIELD_LINE in template, "the guard needs the template's twelve fields"
    assert len(fields) == 12, "the guard needs the template's twelve fields"
    assert _skill_files(), "no files scanned"
    errors = [
        f"{p.relative_to(REPO)} {e}"
        for p in _skill_files()
        for e in field_line_errors(
            p.relative_to(REPO).as_posix(), p.read_text(encoding="utf-8"), fields
        )
    ]
    assert not errors, "\n".join(errors)


# Scope: .md, .yaml and .yml under skills/ (design INV-1 says every file; no other suffix holds a
# hit today, and a wider set would scan templates and JSON whose numbers are not package facts).
def test_inv1_no_skill_states_a_package_fact():
    errors = [
        f"{p.relative_to(REPO)} {e}"
        for p in _skill_files()
        for e in package_fact_errors(p.read_text(encoding="utf-8"))
    ]
    assert not errors, "\n".join(errors)


# --- the source of a price (issue #862) -----------------------------------------------------------

PRICE = re.compile(r"\bpric(?:e|es|ed|ing)\b", re.IGNORECASE)


def unsourced_price_errors(text: str) -> list[str]:
    """The sentences and list items that speak of a price without naming both its sources."""
    parts = re.split(r"\n\s*\n|\n\s*(?:[-*]|\d+\.)\s|(?<=[.!?])\s", text)
    flat = (" ".join(part.split()) for part in parts)
    return [s for s in flat if PRICE.search(s) and not ("package document" in s and "owner" in s)]


def test_unsourced_price_is_caught():
    assert unsourced_price_errors("the PERT total + contingency is the\n   fixed-frame price.")
    assert unsourced_price_errors("A price comes from the package document or the owner.") == []


def test_estimation_never_sets_a_price():
    files = sorted((SKILLS / "estimation").rglob("*.md"))
    assert files, "no files scanned"
    errors = [
        f"{p.relative_to(REPO)}: {e}"
        for p in files
        for e in unsourced_price_errors(p.read_text(encoding="utf-8"))
    ]
    assert not errors, "\n".join(errors)


def test_no_skill_bases_a_price_on_effort():
    errors = [
        f"{p.relative_to(REPO)}: {m.group(0)}"
        for p in _skill_files()
        for m in re.finditer(
            r"effort-based|estimate and price", p.read_text(encoding="utf-8"), re.IGNORECASE
        )
    ]
    assert not errors, "\n".join(errors)


def test_proposal_writer_sends_pricing_strategy_to_the_coach():
    description = (
        (REPO / "agents/proposal-writer.md").read_text(encoding="utf-8").split("\ntype:")[0]
    )
    assert "Not for pricing strategy alone (semantic-consulting-coach)" in " ".join(
        description.split()
    )
