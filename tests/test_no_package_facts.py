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

DURATION = re.compile(r"\d+(?:\s*[–-]\s*\d+)?[\s-]*(?:day|week)s?\b", re.IGNORECASE)
AMOUNT = re.compile(r"(?:€|\$|\bEUR\b)\s*\d[\d.,]*\s*[kKmM]?|\d[\d.,]*\s*[kKmM]?\s*(?:€|\bEUR\b)")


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
    for pattern, words, kind in ((DURATION, STAGE_WORDS, "duration"), (AMOUNT, PACKAGE_WORDS, "amount")):
        for m in pattern.finditer(text):
            if _near(_window(text, m.start(), m.end()), words):
                line = text.count("\n", 0, m.start()) + 1
                errors.append(f"line {line}: {kind} {m.group(0).strip()!r} beside a package word")
    return sorted(errors, key=lambda e: int(e.split()[1].rstrip(":")))


def field_line_errors(path: str, text: str) -> list[str]:
    """INV-2: the field line appears only in the template."""
    if path == TEMPLATE:
        return []
    return [f"line {n}: the template's field line outside {TEMPLATE}"
            for n, line in enumerate(text.splitlines(), 1) if FIELD_LINE in line]


# --- regression cases: today's package facts, pinned from the tree (they must fail) -------------

REGRESSION = {
    "calendar-boxed duration": "| **Proof of Value** | 4–6 weeks, calendar-boxed | a safe, informed decision |",
    "the fixed frame": "whose price is the 11-day fixed frame; and a SoW whose section 4 (out)",
    "discovery workshop": "The ladder: a 1–2 day discovery workshop then the next stage",
    "a price beside a package": "the offer for this package costs €5,000 per client",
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


# --- the real tree -------------------------------------------------------------------------------

def _skill_files() -> list[Path]:
    return sorted(p for p in SKILLS.rglob("*") if p.is_file() and p.suffix in TEXT_SUFFIXES)


def test_inv2_field_line_only_in_the_template():
    errors = [f"{p.relative_to(REPO)} {e}" for p in _skill_files()
              for e in field_line_errors(p.relative_to(REPO).as_posix(), p.read_text(encoding="utf-8"))]
    assert not errors, "\n".join(errors)


@pytest.mark.xfail(strict=True, reason="commercial-portfolio, until 3.1")
def test_inv1_no_skill_states_a_package_fact():
    errors = [f"{p.relative_to(REPO)} {e}" for p in _skill_files()
              for e in package_fact_errors(p.read_text(encoding="utf-8"))]
    assert not errors, "\n".join(errors)
