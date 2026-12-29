"""The shared checks under quality/ and the templates that carry them (design D-8, test table of D-27).

Python-only groups always run, CI included (CI installs only pyyaml and pytest). Tool groups skip when
their tool is not on PATH, as tests/test_formal_reasoning.py does. Hypothesis is never imported here
(D-18); the property tests live in tests/test_quality_properties.py, from stage 3.
"""

import hashlib
import http.client
import importlib.util
import json
import re
import shutil
import subprocess
import tarfile
import zipfile
from configparser import ConfigParser
from dataclasses import dataclass
from datetime import date, datetime
from io import BytesIO
from pathlib import Path

import pytest
import tomllib
import yaml

from tests.config_resolver import environment

ROOT = Path(__file__).resolve().parents[1]
QUALITY = ROOT / "quality"
SEMGREP = QUALITY / "semgrep"
SEMGREP_FOLDERS = ("rules", "report-only", "suppressions")
MANIFEST = SEMGREP / "external.json"
CHECKMAKE_INI = QUALITY / "checkmake/python-project.ini"
LSLINT_CONFIG = QUALITY / "ls-lint/python-project.yml"
TEMPLATES = ROOT / "skills/project-setup/assets/templates"
MAKEFILE_TMPL = TEMPLATES / "root/Makefile.tmpl"
RUFF_TMPL = TEMPLATES / "root/ruff.toml.tmpl"
SCRIPT = TEMPLATES / "quality/external_sources.py"
FIX = ROOT / "tests/fixtures/quality"
COSMIC = ROOT / "skills/cosmic-python"

needs_semgrep = pytest.mark.skipif(shutil.which("semgrep") is None, reason="semgrep not on PATH")
needs_ruff = pytest.mark.skipif(shutil.which("ruff") is None, reason="ruff not on PATH")
needs_lslint = pytest.mark.skipif(shutil.which("ls-lint") is None, reason="ls-lint not on PATH")
needs_checkmake = pytest.mark.skipif(
    shutil.which("checkmake") is None, reason="checkmake not on PATH"
)
needs_vale = pytest.mark.skipif(shutil.which("vale") is None, reason="vale not on PATH")
VALE = QUALITY / "vale"
VALE_INI = VALE / "vale.ini"
VALE_MANIFEST = VALE / "external.json"
VALE_FIX = FIX / "vale/vale"


# --- Helpers under test (pure Python) ----------------------------------------------------------

# What a rule's message cites (design D-3): a catalogue entry, a checklist item, the suppression rule.
MESSAGE_FORM = re.compile(
    r"cosmic-python:(?:[A-Z]{2}-[A-Z0-9-]+|testing-checklist#\d+)"
    r"|design-by-contract:[A-Z]{2}-[A-Z0-9-]+"
    r"|project-setup:config-files#suppressions"
)
RULE_ID_PREFIX = "mfy-"


def fixture_problems(folder):
    """One line per problem in a Semgrep rule folder: no fixture, a missing mark, a bad id or message."""
    if not folder.is_dir():
        return [f"{folder.name}: folder is missing"]
    problems = []
    for rule_file in sorted(folder.glob("*.yaml")):
        name, fixture = rule_file.stem, rule_file.with_suffix(".py")
        if not fixture.is_file():
            problems.append(f"{name}: no fixture {fixture.name}")
        else:
            text = fixture.read_text(encoding="utf-8")
            problems += [
                f"{name}: fixture has no `{mark}:` mark"
                for mark in ("ruleid", "ok")
                if not re.search(rf"#\s*{mark}:", text)
            ]
        for rule in yaml.safe_load(rule_file.read_text(encoding="utf-8"))["rules"]:
            if not rule["id"].startswith(RULE_ID_PREFIX):
                problems.append(
                    f"{name}: rule id '{rule['id']}' does not start with {RULE_ID_PREFIX}"
                )
            if not MESSAGE_FORM.search(rule.get("message", "")):
                problems.append(f"{name}: message cites none of the four owner forms")
    return problems


def end_date_problems(folder, today):
    """One line per report-only rule with no end date, a malformed one or a passed one (design D-2)."""
    problems = []
    for rule_file in sorted(folder.glob("*.yaml")):
        for rule in yaml.safe_load(rule_file.read_text(encoding="utf-8"))["rules"]:
            raw = (rule.get("metadata") or {}).get("end-date")
            if raw is None:
                problems.append(f"{rule['id']}: no end date")
                continue
            try:
                end = raw if isinstance(raw, date) else date.fromisoformat(str(raw))
            except ValueError:
                problems.append(f"{rule['id']}: end date {raw} is not a date")
                continue
            if end < today:
                problems.append(f"{rule['id']}: end date {end} has passed")
    return problems


PARTIAL = re.compile(r"\s*\(partial: ([^()]*\S[^()]*)\)\s*$")
CODE = r"`[A-Z]+[0-9]*`"
TOOL_SHAPES = (  # (tool, shape of the value after the optional partial is cut off)
    ("ruff", re.compile(rf"Ruff {CODE}(?:(?:, | ){CODE})*")),
    ("import-linter", re.compile(r"import-linter,? [A-Za-z][A-Za-z ,-]*")),
    ("semgrep", re.compile(r"Semgrep `mfy-[a-z0-9-]+`")),
    ("ls-lint", re.compile(r"ls-lint")),
    ("make", re.compile(r"make `[a-z0-9_.-]+`")),
)
REVIEW_ONLY = re.compile(r"review only, because (.+)")
MIN_REASON_WORDS = 3


def split_values(value):
    """Split on `;` outside parentheses, so a `;` inside `(partial: ...)` stays."""
    parts, depth, start = [], 0, 0
    for i, char in enumerate(value):
        depth += (char == "(") - (char == ")")
        if char == ";" and depth == 0:
            parts.append(value[start:i])
            start = i + 1
    return [*parts, value[start:]]


def parse_part(part):
    part = part.strip()
    partial = PARTIAL.search(part)
    if partial:
        part = part[: partial.start()].strip()
    partial = partial.group(1).strip() if partial else None
    review = REVIEW_ONLY.fullmatch(part)
    if review:
        if partial or len(review.group(1).split()) < MIN_REASON_WORDS:
            raise ValueError(
                f"review only needs a reason of {MIN_REASON_WORDS} words and no partial: {part!r}"
            )
        return {"tool": "review", "refs": [], "partial": None}
    for tool, shape in TOOL_SHAPES:
        if shape.fullmatch(part):
            return {
                "tool": tool,
                "refs": re.findall(r"`([^`]+)`", part) if tool != "import-linter" else [],
                "partial": partial,
            }
    raise ValueError(f"not a Checked by value: {part!r}")


def parse_checked_by(value):
    """Parse a "Checked by" value into one dict per checker; ValueError names what is wrong."""
    parts = [parse_part(p) for p in split_values(value)]
    if len(parts) > 1 and any(p["tool"] == "review" for p in parts):
        raise ValueError(f"review only is never joined to a tool: {value!r}")
    return parts


def catalogue_values(text):
    """(label, value) of every table row under a `Checked by` column and every `*Checked by:*` suffix."""
    found, in_table = [], False
    for line in text.splitlines():
        if line.startswith("|"):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells[-1] == "Checked by":
                in_table = True
            elif in_table and not set("".join(cells)) <= set("-: "):
                found.append((cells[0].strip("`"), cells[-1]))
            continue
        in_table = False
        if "*Checked by:*" in line:
            label, value = line.split("*Checked by:*", 1)
            found.append((label.strip(), value.strip()))
    return found


def semgrep_rule_ids(semgrep_dir):
    """Rule ids of the gating and report-only folders (the suppressions rule is not named by a value)."""
    return {
        rule["id"]
        for folder in ("rules", "report-only")
        for f in (semgrep_dir / folder).glob("*.yaml")
        for rule in yaml.safe_load(f.read_text(encoding="utf-8"))["rules"]
    }


def ruff_select(toml_text):
    return tomllib.loads(toml_text)["lint"]["select"]


def ruff_covers(select, code):
    """A letters-only selector is a linter (`DTZ`, `E`), `PL` is the umbrella of the four Pylint
    linters (`PLC`, `PLE`, `PLR`, `PLW`) and `ALL` is everything; one with digits is a code prefix."""
    letters = code.rstrip("0123456789")
    return any(
        code.startswith(s)
        if s != s.rstrip("0123456789")
        else s == "ALL" or letters == s or (s == "PL" and letters.startswith("PL"))
        for s in select
    )


def cross_check_problems(values, semgrep_dir, select, make_targets):
    ids, named, problems = semgrep_rule_ids(semgrep_dir), set(), []
    for entry_name, value in values.items():
        try:
            parts = parse_checked_by(value)
        except ValueError as error:
            problems.append(f"{entry_name}: {error}")
            continue
        for part in parts:
            for ref in part["refs"]:
                if part["tool"] == "semgrep":
                    named.add(ref)
                if part["tool"] == "semgrep" and ref not in ids:
                    problems.append(f"{entry_name}: Semgrep rule {ref} has no rule file")
                if part["tool"] == "ruff" and not ruff_covers(select, ref):
                    problems.append(
                        f"{entry_name}: Ruff code {ref} is not in the template's select"
                    )
                if part["tool"] == "make" and ref not in make_targets:
                    problems.append(f"{entry_name}: make target {ref} is not in Makefile.tmpl")
    return problems + [
        f"{rule_id}: no Checked by value names this rule" for rule_id in sorted(ids - named)
    ]


def _join_continuations(text):
    return text.replace("\\\n", " ")


def makefile_phony(text):
    return {
        t
        for m in re.finditer(r"^\.PHONY\s*:(.*)$", _join_continuations(text), re.M)
        for t in m.group(1).split()
    }


def makefile_targets(text):
    names = set()
    for m in re.finditer(r"^([^\s#:=.%][^:=#]*?)\s*:(?![:=])", _join_continuations(text), re.M):
        names |= set(m.group(1).split())
    return names


def missing_required_targets(required, makefile_text):
    present = makefile_targets(makefile_text) & makefile_phony(makefile_text)
    return [t for t in required if t not in present]


MANIFEST_FIELDS = ("id", "repo", "commit", "paths", "licence", "why", "mode")
PLAIN_PATH = re.compile(r"[A-Za-z0-9_./-]+")


def _value_problems(e, who, modes):
    problems = []
    if isinstance(e.get("id"), str) and e["id"] and not re.fullmatch(r"[a-z0-9-]+", e["id"]):
        problems.append(f"{who}: id must match [a-z0-9-]+")
    if isinstance(e.get("repo"), str) and e["repo"] and not e["repo"].startswith("https://"):
        problems.append(f"{who}: repo must start with https://")
    if "commit" in e and not (
        isinstance(e["commit"], str) and re.fullmatch(r"[0-9a-f]{40}", e["commit"])
    ):
        problems.append(f"{who}: commit must be 40 lower-case hex characters")
    if "mode" in e and e["mode"] not in modes:
        problems.append(f"{who}: mode must be one of {', '.join(modes)}")
    paths = e.get("paths", [])
    if "paths" in e and not (
        isinstance(paths, list)
        and paths
        and all(
            isinstance(p, str)
            and PLAIN_PATH.fullmatch(p)
            and not p.startswith("/")
            and ".." not in p.split("/")
            for p in paths
        )
    ):
        problems.append(f"{who}: paths must be a non-empty list of plain relative paths")
    return problems


def manifest_problems(entries):
    if not isinstance(entries, list):
        return ["manifest: must be a list of entries"]
    modes = load_script().MODES  # one list of modes: the script's
    problems, seen = [], set()
    for i, e in enumerate(entries):
        if not isinstance(e, dict):
            problems.append(f"entry {i}: must be an object")
            continue
        who = e["id"] if isinstance(e.get("id"), str) and e["id"] else f"entry {i}"
        problems += [f"{who}: missing field {f}" for f in MANIFEST_FIELDS if f not in e]
        problems += [f"{who}: unknown field {f}" for f in e if f not in MANIFEST_FIELDS]
        problems += [
            f"{who}: {f} must be a non-empty string"
            for f in ("id", "repo", "licence", "why")
            if f in e and not (e[f] and isinstance(e[f], str))
        ]
        problems += _value_problems(e, who, modes)
        if isinstance(e.get("id"), str):
            if e["id"] in seen:
                problems.append(f"{who}: duplicate id")
            seen.add(e["id"])
    return problems


def ruff_expectations(text):
    """{(row, code)} from the `# expect: CODE[, CODE]` marks of a Ruff fixture."""
    return {
        (row, code)
        for row, line in enumerate(text.splitlines(), 1)
        for m in [re.search(r"#\s*expect:\s*([A-Z0-9, ]+)", line)]
        if m
        for code in re.split(r"[,\s]+", m.group(1).strip())
    }


def render_placeholders(text):
    # As scaffold.sh without a UI tool: a line holding only a UI placeholder goes (#402).
    text = re.sub(r"^<<UI_[A-Z_]+>>\n", "", text, flags=re.MULTILINE)
    return re.sub(r"<<[A-Z_]+>>", "pkg", text.replace("<<PYTHON_VERSION_NODOT>>", "312"))


# --- Test builders -----------------------------------------------------------------------------


def rule_yaml(rule_id="mfy-x", message="a thing (cosmic-python:AP-DICT-AS-MODEL)"):
    return yaml.safe_dump(
        {
            "rules": [
                {
                    "id": rule_id,
                    "message": message,
                    "severity": "ERROR",
                    "languages": ["python"],
                    "pattern": "foo()",
                }
            ]
        }
    )


def write_rule(folder, name, fixture="# ruleid: mfy-x\nfoo()\n# ok: mfy-x\nbar()\n", **kw):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / f"{name}.yaml").write_text(rule_yaml(**kw))
    if fixture is not None:
        (folder / f"{name}.py").write_text(fixture)


# --- TC-03 fixture presence, marks, id prefix, message form -----------------------------------


@pytest.mark.parametrize("folder", SEMGREP_FOLDERS)
def test_semgrep_folder_rules_have_fixtures_marks_and_message_form(folder):
    assert fixture_problems(SEMGREP / folder) == []


def test_good_rule_has_no_problem(tmp_path):
    write_rule(tmp_path, "mfy-x")
    assert fixture_problems(tmp_path) == []


@pytest.mark.parametrize(
    "message",
    [
        "x (cosmic-python:AP-SPARQL-FROM-STRINGS)",
        "x (cosmic-python:testing-checklist#12)",
        "x (project-setup:config-files#suppressions)",
        "x (design-by-contract:AP-CONTRACT-WEAKENED)",
    ],
)
def test_each_message_form_is_accepted(tmp_path, message):
    write_rule(tmp_path, "mfy-x", message=message)
    assert fixture_problems(tmp_path) == []


@pytest.mark.parametrize(
    "case, kwargs, needle",
    [
        ("no fixture", {"fixture": None}, "no fixture"),
        ("ruleid only", {"fixture": "# ruleid: mfy-x\nfoo()\n"}, "ok:"),
        ("ok only", {"fixture": "# ok: mfy-x\nbar()\n"}, "ruleid:"),
        ("id without prefix", {"rule_id": "x"}, "mfy-"),
        ("no message form", {"message": "avoid foo"}, "message"),
        ("an unknown owner", {"message": "x (cosmic-python:testing-checklist)"}, "message"),
        (
            "a contract owner without an id",
            {"message": "x (design-by-contract:weakened)"},
            "message",
        ),
    ],
)
def test_fixture_problem_is_named(tmp_path, case, kwargs, needle):
    write_rule(tmp_path, "mfy-x", **kwargs)
    problems = fixture_problems(tmp_path)
    assert problems, case
    assert all("mfy-x" in p for p in problems), problems
    assert any(needle in p for p in problems), problems


def test_a_missing_folder_is_a_problem(tmp_path):
    assert fixture_problems(tmp_path / "nowhere")


# --- End date of a report-only rule (design D-2) ------------------------------------------------

TODAY = date(2026, 12, 21)


def write_dated_rule(folder, name, end_date=None):
    folder.mkdir(parents=True, exist_ok=True)
    rule = {
        "id": name,
        "message": "x",
        "severity": "ERROR",
        "languages": ["python"],
        "pattern": "foo()",
    }
    if end_date is not None:
        rule["metadata"] = {"end-date": end_date}
    (folder / f"{name}.yaml").write_text(yaml.safe_dump({"rules": [rule]}))


@pytest.mark.parametrize(
    "end_date, expected",
    [
        (None, "mfy-x: no end date"),
        ("soon", "mfy-x: end date soon is not a date"),
        ("2026-12-20", "mfy-x: end date 2026-12-20 has passed"),
        ("2026-12-21", None),
        ("2027-06-30", None),
    ],
)
def test_end_date_problems(tmp_path, end_date, expected):
    write_dated_rule(tmp_path, "mfy-x", end_date)
    assert end_date_problems(tmp_path, TODAY) == ([expected] if expected else [])


def test_report_only_rules_all_have_a_live_end_date():
    assert end_date_problems(SEMGREP / "report-only", datetime.now().astimezone().date()) == []


# --- TC-04 the "Checked by" parser -------------------------------------------------------------


@pytest.mark.parametrize(
    "value, tool, refs",
    [
        ("Ruff `PLR2004`", "ruff", ["PLR2004"]),
        ("Ruff `C901`, `PLR0912`, `PLR0913`", "ruff", ["C901", "PLR0912", "PLR0913"]),
        ("Ruff `C901` `PLR0912`", "ruff", ["C901", "PLR0912"]),
        ("import-linter, the tier and layer contracts", "import-linter", []),
        ("import-linter a forbidden contract", "import-linter", []),
        ("Semgrep `mfy-test-real-sleep`", "semgrep", ["mfy-test-real-sleep"]),
        ("ls-lint", "ls-lint", []),
        ("make `test`", "make", ["test"]),
        ("make `clean-code`", "make", ["clean-code"]),
    ],
)
def test_one_tool_value_parses(value, tool, refs):
    parsed = parse_checked_by(value)
    assert [(p["tool"], p["refs"]) for p in parsed] == [(tool, refs)]


def test_review_only_with_three_word_reason_parses():
    parsed = parse_checked_by("review only, because duplication across files needs a reader")
    assert [p["tool"] for p in parsed] == ["review"]


def test_partial_is_kept_on_its_tool():
    parsed = parse_checked_by("Semgrep `mfy-free-string-key` (partial: report-only)")
    assert parsed[0]["tool"] == "semgrep"
    assert parsed[0]["partial"] == "report-only"


def test_values_joined_by_semicolon_parse_each():
    value = (
        "Ruff `PLR2004`; Semgrep `mfy-free-string-key` "
        "(partial: subscripts and attribute names are report-only)"
    )
    parsed = parse_checked_by(value)
    assert [p["tool"] for p in parsed] == ["ruff", "semgrep"]
    assert parsed[0]["partial"] is None
    assert "subscripts" in parsed[1]["partial"]


def test_a_semicolon_inside_a_partial_does_not_split():
    parsed = parse_checked_by("ls-lint (partial: names; the rest is read)")
    assert len(parsed) == 1
    assert parsed[0]["partial"] == "names; the rest is read"


@pytest.mark.parametrize(
    "value, why",
    [
        ("", "empty"),
        ("   ", "blank"),
        ("review only", "no reason"),
        ("review only, because too short", "reason under three words"),
        ("review only, because it is a judgement; Ruff `E501`", "review only joined to a tool"),
        ("Ruff `E501`; review only, because it is a judgement", "review only joined to a tool"),
        ("review only, because it is a judgement (partial: none)", "partial on review only"),
        ("Ruff", "Ruff without a code"),
        ("Ruff PLR2004", "code not in backticks"),
        ("Semgrep", "Semgrep without an id"),
        ("Semgrep `no-prefix`", "not an mfy id"),
        ("make test", "target not in backticks"),
        ("make", "make without a target"),
        ("import-linter", "no contract kind in words"),
        ("Pylint `C0114`", "unknown tool"),
        ("Ruff `E501` (see above)", "a parenthesis that is not a partial"),
        ("Ruff `E501` (partial: )", "empty partial"),
        ("Ruff `E501`;", "empty part"),
    ],
)
def test_unparsable_value_is_refused(value, why):
    with pytest.raises(ValueError):
        parse_checked_by(value)


def test_catalogue_values_are_read_from_table_rows_and_suffixes():
    text = (
        "| ID | Rule | Checked by |\n|---|---|---|\n| `AP-X` | a | Ruff `E501` |\n"
        "| `AP-Y` | b |  |\n\nNot a table row.\n"
        "3. A checklist item. *Checked by:* review only, because it needs a reader\n"
        "- A bullet *Checked by:* ls-lint\n"
    )
    assert catalogue_values(text) == [
        ("AP-X", "Ruff `E501`"),
        ("AP-Y", ""),
        ("3. A checklist item.", "review only, because it needs a reader"),
        ("- A bullet", "ls-lint"),
    ]


DESIGN_BY_CONTRACT = ROOT / "skills/design-by-contract/SKILL.md"
CATALOGUE_SOURCES = [
    COSMIC / "references/principles-and-anti-patterns.md",
    COSMIC / "references/testing-checklist.md",
    DESIGN_BY_CONTRACT,
]  # D-42: cosmic-python's SKILL.md holds no entry; design-by-contract owns four
NUMBERED_ITEM = re.compile(r"(\d+)\. ")


def source_entries(source):
    """The entries of one source; the skill's numbered steps are a walk-through, not checklist items."""
    return catalogue_entries(
        source.read_text(encoding="utf-8"), numbered=source != DESIGN_BY_CONTRACT
    )


def catalogue_entries(text, numbered=True):
    """(label, value) of every catalogue table row and every numbered item; '' when it has no value (D-52)."""
    values, entries, item = dict(catalogue_values(text)), [], None
    for line in [*text.splitlines(), ""]:
        if item and line.startswith(" "):
            item[1].append(line.strip())
            continue
        if item:
            found = catalogue_values(" ".join(item[1]))
            entries.append((f"testing-checklist#{item[0]}", found[0][1] if found else ""))
            item = None
        number = NUMBERED_ITEM.match(line) if numbered else None
        if number:
            item = (number.group(1), [line])
        elif line.startswith("| `"):
            label = line.strip("| ").split("|")[0].strip().strip("`")
            entries.append((label, values.get(label, "")))
    return entries


def test_the_collector_finds_a_row_and_an_item_with_no_value():
    text = (
        "| id | Rule | Checked by |\n|---|---|---|\n| `AP-X` | a | Ruff `E501` |\n| `AP-Y` | b | |\n\n"
        "1. First item\n   goes on. *Checked by:* ls-lint\n2. Second item.\n"
    )
    assert catalogue_entries(text) == [
        ("AP-X", "Ruff `E501`"),
        ("AP-Y", ""),
        ("testing-checklist#1", "ls-lint"),
        ("testing-checklist#2", ""),
    ]


def test_no_id_has_two_owners():
    labels = [label for s in CATALOGUE_SOURCES for label, _ in source_entries(s)]
    assert sorted({x for x in labels if labels.count(x) > 1}) == []


# --- the reviewer's share (rules-to-checks INV-3, INV-4) ---------------------------------------

CODE_REVIEW = ROOT / "skills/meaningfy-code-review/SKILL.md"
REGION_ID = re.compile(r"`((?:PR|BP|AP)-[A-Z0-9-]+)`")
PROMOTED = (
    "testing-checklist#6",
    "testing-checklist#14",
    "testing-checklist#15",
    "testing-checklist#17",
    "BP-INJECT-ADAPTERS",
    "CC-DIP",
    "BP-STRICT-BASE-MODEL",
    "AP-IO-IN-MODELS",
    "AP-LOGIC-IN-EDGES",
    "CC-LSP",
)
MAX_REVIEW_ONLY = {"items": 14, "ids": 20}


def review_only(value):
    return all(p["tool"] == "review" for p in parse_checked_by(value))


def fully_checked(value):
    """No review part, no partial and no report-only rule (design: INV-4)."""
    report_only = {f.stem for f in (SEMGREP / "report-only").glob("*.yaml")}
    return not any(
        p["tool"] == "review" or p["partial"] or set(p["refs"]) & report_only
        for p in parse_checked_by(value)
    )


def test_review_only_share():
    """INV-3: the reviewer reads at most 14 of items 1 to 22 and 20 of the 40 ids, the promoted ones none."""
    items = source_entries(COSMIC / "references/testing-checklist.md")
    ids = source_entries(COSMIC / "references/principles-and-anti-patterns.md")
    assert (len(items), len(ids)) == (22, 40)
    assert sum(review_only(v) for _, v in items) <= MAX_REVIEW_ONLY["items"]
    assert sum(review_only(v) for _, v in ids) <= MAX_REVIEW_ONLY["ids"]
    values = dict(items + ids)
    assert [p for p in PROMOTED if review_only(values[p])] == []


def test_no_region_names_a_fully_checked_entry():
    """INV-4: a lens region lists no entry that a gating check fully enforces."""
    values = dict(v for s in CATALOGUE_SOURCES for v in source_entries(s))
    region = "\n".join(
        line
        for line in CODE_REVIEW.read_text(encoding="utf-8").splitlines()
        if line.startswith("| **`")
    )
    named = sorted(set(REGION_ID.findall(region)))
    assert named, "no region id found"
    assert [i for i in named if i in values and fully_checked(values[i])] == []


@pytest.mark.parametrize("source", CATALOGUE_SOURCES, ids=lambda s: s.name)
def test_the_live_catalogue_values_all_parse(source):
    entries = source_entries(source)
    assert entries, source
    for label, value in entries:
        try:
            parse_checked_by(value)
        except ValueError as error:
            pytest.fail(f"{source.name}: {label}: {error}")


# --- TC-05 the cross-checks --------------------------------------------------------------------


def make_semgrep_dir(tmp_path, gating=("mfy-a",), report=(), suppress=("mfy-suppress",)):
    for folder, ids in (("rules", gating), ("report-only", report), ("suppressions", suppress)):
        for rule_id in ids:
            write_rule(
                tmp_path / folder,
                rule_id,
                rule_id=rule_id,
                fixture=f"# ruleid: {rule_id}\nfoo()\n# ok: {rule_id}\nbar()\n",
            )
    return tmp_path


def problems_for(tmp_path, values, select=("E", "DTZ", "PLR2004"), targets=("test",), **dirs):
    semgrep = make_semgrep_dir(tmp_path, **dirs)
    return cross_check_problems(values, semgrep, list(select), set(targets))


def test_a_consistent_set_has_no_problem(tmp_path):
    values = {"AP-A": "Semgrep `mfy-a`", "AP-B": "Ruff `E722`", "AP-C": "make `test`"}
    assert problems_for(tmp_path, values) == []


def test_a_semgrep_id_with_no_rule_file_is_named(tmp_path):
    problems = problems_for(tmp_path, {"AP-A": "Semgrep `mfy-a`", "AP-B": "Semgrep `mfy-gone`"})
    assert any("AP-B" in p and "mfy-gone" in p for p in problems), problems


def test_a_gating_or_report_only_rule_no_value_names_is_named(tmp_path):
    values = {"AP-A": "Semgrep `mfy-a`"}
    problems = problems_for(tmp_path, values, gating=("mfy-a", "mfy-orphan"), report=("mfy-quiet",))
    assert any("mfy-orphan" in p for p in problems), problems
    assert any("mfy-quiet" in p for p in problems), problems


def test_the_suppressions_rule_need_not_be_named(tmp_path):
    problems = problems_for(tmp_path, {"AP-A": "Semgrep `mfy-a`"}, suppress=("mfy-suppress",))
    assert all("mfy-suppress" not in p for p in problems), problems


def test_a_report_only_rule_may_be_named(tmp_path):
    values = {"AP-A": "Semgrep `mfy-a`", "AP-B": "Semgrep `mfy-q` (partial: report-only)"}
    assert problems_for(tmp_path, values, report=("mfy-q",)) == []


def test_a_ruff_family_covers_a_code_of_the_family(tmp_path):
    assert problems_for(tmp_path, {"AP-A": "Semgrep `mfy-a`", "AP-B": "Ruff `DTZ005`"}) == []


def test_an_unselected_ruff_code_is_named(tmp_path):
    problems = problems_for(tmp_path, {"AP-A": "Semgrep `mfy-a`", "AP-B": "Ruff `S113`"})
    assert any("AP-B" in p and "S113" in p for p in problems), problems


def test_a_make_target_not_in_the_template_is_named(tmp_path):
    problems = problems_for(tmp_path, {"AP-A": "Semgrep `mfy-a`", "AP-B": "make `clean-code`"})
    assert any("AP-B" in p and "clean-code" in p for p in problems), problems


def test_an_unparsable_value_is_named_with_its_entry(tmp_path):
    problems = problems_for(tmp_path, {"AP-A": "Semgrep `mfy-a`", "AP-B": ""})
    assert any("AP-B" in p for p in problems), problems


def test_ruff_selection_is_read_from_the_template_text():
    select = ruff_select('[lint]\nselect = [\n  "E",  # a\n  "DTZ",\n]\n')
    assert select == ["E", "DTZ"]


def test_makefile_targets_and_phony_are_read():
    text = ".PHONY: a b\nc d: ## doc\n\techo\n.PHONY: e\na: x\nb:\ne:\n"
    assert makefile_phony(text) == {"a", "b", "e"}
    assert {"a", "b", "e"} <= makefile_targets(text)


def test_the_live_catalogue_names_only_real_checkers():
    values = dict(v for s in CATALOGUE_SOURCES for v in source_entries(s))
    template = re.sub(
        r"^<<\w+>>$", "", RUFF_TMPL.read_text(encoding="utf-8"), flags=re.M
    )  # a bare placeholder line
    select = ruff_select(template)
    assert (
        cross_check_problems(values, SEMGREP, select, makefile_targets(MAKEFILE_TMPL.read_text()))
        == []
    )


# --- TC-06 the manifest of external sources ----------------------------------------------------

COMMIT = "a" * 40


def entry(**changes):
    base = {
        "id": "src",
        "repo": "https://github.com/o/r",
        "commit": COMMIT,
        "paths": ["p"],
        "licence": "MIT",
        "why": "a reason",
        "mode": "report-only",
    }
    return {**base, **changes}


def test_the_live_manifest_is_valid():
    assert manifest_problems(json.loads(MANIFEST.read_text(encoding="utf-8"))) == []


def test_empty_manifest_passes():
    assert manifest_problems([]) == []


@pytest.mark.parametrize("mode", ["gate", "report-only"])
def test_each_mode_passes(mode):
    assert manifest_problems([entry(mode=mode)]) == []


@pytest.mark.parametrize(
    "changes, field",
    [
        ({"commit": "a" * 39}, "commit"),
        ({"commit": "a" * 41}, "commit"),
        ({"commit": "G" * 40}, "commit"),
        ({"commit": "A" * 40}, "commit"),
        ({"mode": "block"}, "mode"),
        ({"paths": []}, "paths"),
        ({"paths": "p"}, "paths"),
        ({"licence": ""}, "licence"),
        ({"why": ""}, "why"),
        ({"repo": ""}, "repo"),
    ],
)
def test_a_wrong_field_names_the_entry_and_the_field(changes, field):
    problems = manifest_problems([entry(id="the-entry", **changes)])
    assert problems, changes
    assert any(field in p for p in problems), problems
    assert all("the-entry" in p for p in problems), problems


def test_an_empty_id_is_named():
    assert any("id" in p for p in manifest_problems([entry(id="")]))


def test_a_missing_field_is_named():
    e = entry(id="the-entry")
    del e["licence"]
    problems = manifest_problems([e])
    assert any("the-entry" in p and "licence" in p for p in problems), problems


def test_an_unknown_field_and_a_duplicate_id_are_named():
    problems = manifest_problems([entry(extra=1), entry()])
    assert any("extra" in p for p in problems), problems
    assert any("duplicate" in p for p in problems), problems


def test_a_manifest_that_is_not_a_list_is_refused():
    assert manifest_problems({"id": "x"})


# --- TC-10 the required targets ---------------------------------------------------------------


def required_targets(ini):
    parser = ConfigParser()
    parser.read(ini, encoding="utf-8")
    return [t.strip() for t in parser["minphony"]["required"].split(",") if t.strip()]


def test_every_required_target_is_a_phony_target_of_the_template():
    required = required_targets(CHECKMAKE_INI)
    assert required
    assert missing_required_targets(required, MAKEFILE_TMPL.read_text(encoding="utf-8")) == []


def test_a_renamed_or_unphony_target_is_missing():
    text = ".PHONY: lint test\nlint:\ntest-all:\n"
    assert missing_required_targets(["lint", "test"], text) == ["test"]
    assert missing_required_targets(["lint"], "lint:\n") == ["lint"]  # present but not phony


# --- TC-12 the gap rows (switched on by task 3.7, D-17) ----------------------------------------


def test_no_gap_row_names_this_epic_after_stage_3():
    rows = (
        (ROOT / "skills/test-strategy/references/software.md")
        .read_text(encoding="utf-8")
        .splitlines()
    )
    assert [r for r in rows if r.startswith("|") and r.rstrip().endswith("gap → B |")] == []


# --- TC-13 the Ruff fixtures under the template's selection (needs ruff) -----------------------


@pytest.fixture(scope="module")
def ruff_findings(tmp_path_factory):
    work = tmp_path_factory.mktemp("ruff")
    config = work / "ruff.toml"
    config.write_text(render_placeholders(RUFF_TMPL.read_text(encoding="utf-8")))
    for source in (FIX / "ruff").glob("*.py"):
        shutil.copy(source, work / source.name)
    result = subprocess.run(
        [
            "ruff",
            "check",
            "--config",
            str(config),
            "--no-cache",
            "--output-format",
            "json",
            str(work),
        ],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert result.returncode in (0, 1), result.stderr
    found = {}
    for finding in json.loads(result.stdout):
        found.setdefault(Path(finding["filename"]).name, set()).add(
            (finding["location"]["row"], finding["code"])
        )
    return found


@needs_ruff
@pytest.mark.parametrize("name", ["bad.py", "catalogue_bad.py"])
def test_each_bad_case_is_flagged_by_its_code(ruff_findings, name):
    expected = ruff_expectations((FIX / "ruff" / name).read_text(encoding="utf-8"))
    assert expected
    assert expected - ruff_findings.get(name, set()) == set()


@needs_ruff
def test_good_case_is_silent(ruff_findings):
    assert ruff_findings.get("good.py", set()) == set()


def test_ruff_expectations_are_read_from_marks():
    assert ruff_expectations("a\nb()  # expect: S113\nc()  # expect: DTZ005, E722\n") == {
        (2, "S113"),
        (3, "DTZ005"),
        (3, "E722"),
    }


# --- IT-01 Semgrep rule tests (needs semgrep) --------------------------------------------------

# A layer rule reads the project's layers, not its tests: a hit under `tests/` stays silent (D-12).
LAYER_HITS = {
    "mfy-adapter-built-in-service": (
        "services",
        "from pkg.adapters.db import Db\n\n\ndef run():\n    return Db()\n",
    ),
    "mfy-io-in-domain": ("domain", "def load(path):\n    return open(path)\n"),
    "mfy-model-not-on-strict-base": (
        "models",
        "from pydantic import BaseModel\n\n\nclass A(BaseModel):\n    x: int\n",
    ),
}


def semgrep_hits(rule, tmp_path, relative, source):
    """Relative paths of the files in which a rule of either folder fires, run from `tmp_path`."""
    config = next(
        p
        for folder in ("rules", "report-only")
        for p in [SEMGREP / folder / f"{rule}.yaml"]
        if p.is_file()
    )
    target = tmp_path / relative
    target.parent.mkdir(parents=True)
    target.write_text(source, encoding="utf-8")
    done = subprocess.run(
        [
            "semgrep",
            "scan",
            "--metrics=off",
            "--quiet",
            "--json",
            "--config",
            str(config),
            relative,
        ],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        check=False,
    )
    return {r["path"] for r in json.loads(done.stdout)["results"]}


@needs_semgrep
@pytest.mark.parametrize("rule", sorted(LAYER_HITS))
def test_a_layer_rule_fires_in_its_layer_and_not_under_tests(rule, tmp_path):
    layer, source = LAYER_HITS[rule]
    assert semgrep_hits(rule, tmp_path / "a", f"pkg/{layer}/m.py", source) == {f"pkg/{layer}/m.py"}
    assert semgrep_hits(rule, tmp_path / "b", f"tests/unit/pkg/{layer}/m.py", source) == set()


@needs_semgrep
@pytest.mark.parametrize("folder", SEMGREP_FOLDERS)
def test_semgrep_rule_fixtures_pass(folder):
    assert (SEMGREP / folder).is_dir()
    result = subprocess.run(
        ["semgrep", "scan", "--test", "--metrics=off", str(SEMGREP / folder)],
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert result.returncode == 0, result.stdout + result.stderr


# --- IT-02 ls-lint on trees (needs ls-lint) ----------------------------------------------------


def run_lslint(tree):
    return subprocess.run(
        ["ls-lint", "-config", str(LSLINT_CONFIG), "-workdir", str(tree)],
        capture_output=True,
        text=True,
        timeout=120,
    )


@needs_lslint
def test_lslint_accepts_the_good_tree():
    result = run_lslint(FIX / "ls-lint/good")
    assert result.returncode == 0, result.stdout + result.stderr


@needs_lslint
def test_lslint_names_both_banned_files_in_the_bad_tree():
    result = run_lslint(FIX / "ls-lint/bad")
    assert result.returncode != 0
    output = result.stdout + result.stderr
    assert "pkg/utils.py" in output and "tests/helpers.py" in output


# --- IT-03 checkmake on the rendered template (needs checkmake) --------------------------------


def run_checkmake(tmp_path, text):
    (tmp_path / "Makefile").write_text(text)
    return subprocess.run(
        ["checkmake", "--config", str(CHECKMAKE_INI), "Makefile"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=120,
    )


@needs_checkmake
def test_checkmake_accepts_the_rendered_template(tmp_path):
    result = run_checkmake(tmp_path, render_placeholders(MAKEFILE_TMPL.read_text(encoding="utf-8")))
    assert result.returncode == 0, result.stdout + result.stderr


@needs_checkmake
def test_checkmake_rejects_the_template_without_test(tmp_path):
    text = render_placeholders(MAKEFILE_TMPL.read_text(encoding="utf-8"))
    # Renaming the target everywhere leaves the template whole but without a `test` target.
    text = re.sub(r"(?<![\w-])test(?![\w-])", "test-all", text)
    result = run_checkmake(tmp_path, text)
    assert result.returncode != 0, result.stdout + result.stderr
    assert "test" in result.stdout + result.stderr  # the missing target is named


@needs_checkmake
def test_checkmake_accepts_target_specific_variables(tmp_path):
    """#431: a target-specific variable line is not a second definition of its target."""
    text = render_placeholders(MAKEFILE_TMPL.read_text(encoding="utf-8"))
    result = run_checkmake(
        tmp_path, f"{text}\ntest-unit: export SLOTS = 1\ntest-unit: LANE := unit\n"
    )
    assert result.returncode == 0, result.stdout + result.stderr


# --- check-semgrep of the rendered template (#432, #433) ----------------------------------------

SPARQL_RULE = "mfy-sparql-built-from-strings"
BUILDS_SPARQL = 'def find(name):\n    return f"SELECT ?s WHERE {{ ?s a {name} }}"\n'


def semgrep_project(root, files, **variables):
    """Write a git repository with the rendered Makefile, the shared rules and `files`; return the
    command that runs its check-semgrep (without the tool installation)."""
    template = MAKEFILE_TMPL.read_text(encoding="utf-8").replace("<<ARCHETYPE_LINE>>\n", "")
    (root / "Makefile").write_text(render_placeholders(template))
    shutil.copy(TEMPLATES / "root/dot-semgrepignore", root / ".semgrepignore")
    shutil.copytree(SEMGREP, root / ".quality/semgrep")
    (root / ".quality/semgrep/external.json").write_text("[]")
    (root / "scripts/quality").mkdir(parents=True)
    shutil.copy(SCRIPT, root / "scripts/quality")
    for name, text in {"pkg/__init__.py": "", "tests/__init__.py": "", **files}.items():
        (root / name).parent.mkdir(parents=True, exist_ok=True)
        (root / name).write_text(text)
    subprocess.run(["git", "init", "-q", str(root)], check=True)
    return [
        "make",
        "-o",
        "quality-tools",
        "check-semgrep",
        *(f"{k}={v}" for k, v in variables.items()),
    ]


def run_check_semgrep(root, files, **variables):
    command = semgrep_project(
        root, files, SEMGREP="semgrep scan --metrics=off --quiet", **variables
    )
    result = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=300)
    return result.returncode, result.stdout + result.stderr


@pytest.mark.parametrize(
    "variables, scanned",
    [
        ({}, "other pkg"),
        ({"EXTRA_PACKAGES": "lib/deep"}, "lib/deep other pkg"),
    ],
)
def test_every_semgrep_pass_scans_every_package(tmp_path, variables, scanned):
    """#433: each top-level package is scanned, tests once, and a folder without __init__.py is not."""
    files = {"other/__init__.py": "", "notes/x.py": ""}
    command = semgrep_project(tmp_path, files, SEMGREP="echo SCAN", **variables)
    result = subprocess.run(command, cwd=tmp_path, capture_output=True, text=True, timeout=60)
    scans = [line for line in result.stdout.splitlines() if line.startswith("SCAN")]
    assert result.returncode == 0, result.stdout + result.stderr
    assert len(scans) == 3, result.stdout + result.stderr
    assert all(line.endswith(f" {scanned} {tmp_path}/tests") for line in scans), scans


@needs_semgrep
def test_the_sparql_rule_only_reports_in_the_builder_paths(tmp_path):
    """#432: the finding is printed, and the target passes."""
    code, output = run_check_semgrep(
        tmp_path, {"pkg/store/q.py": BUILDS_SPARQL}, SPARQL_BUILDER_PATHS="pkg/store"
    )
    assert code == 0, output
    assert "pkg/store/q.py" in output, output
    assert SPARQL_RULE in output, output


@needs_semgrep
@pytest.mark.parametrize(
    "files, variables, named",
    [
        ({"pkg/store/q.py": BUILDS_SPARQL}, {}, "pkg/store/q.py"),
        # The same folder name below another package is not exempt.
        (
            {"pkg/store/q.py": "", "other/__init__.py": "", "other/pkg/store/q.py": BUILDS_SPARQL},
            {"SPARQL_BUILDER_PATHS": "pkg/store"},
            "other/pkg/store/q.py",
        ),
        # The other gating rules keep gating in the builder paths.
        (
            {"pkg/store/q.py": "class BadError(Exception):\n    pass\n"},
            {"SPARQL_BUILDER_PATHS": "pkg/store"},
            "mfy-exception-outside-exceptions-module",
        ),
    ],
)
def test_check_semgrep_still_gates(tmp_path, files, variables, named):
    code, output = run_check_semgrep(tmp_path, files, **variables)
    assert code != 0, output
    assert named in output, output


def run_installed_semgrep(root, files, in_git, semgrep):
    """Run check-semgrep with `semgrep` at the place of the installed one, in or outside git."""
    command = semgrep_project(root, files)
    if not in_git:
        shutil.rmtree(root / ".git")
    (root / ".quality/venv/bin").mkdir(parents=True)
    (root / ".quality/venv/bin/semgrep").symlink_to(semgrep)
    result = subprocess.run(command, cwd=root, capture_output=True, text=True, timeout=300)
    return result.returncode, result.stdout + result.stderr


@pytest.mark.parametrize("in_git", [True, False])
def test_semgrep_gets_the_project_root_only_outside_git(tmp_path, in_git):
    """Outside git Semgrep takes each scanned folder as the root, and no path rule sees `tests/`;
    in git the option would make it scan the git-ignored files."""
    code, output = run_installed_semgrep(tmp_path, {}, in_git, shutil.which("echo"))
    scans = [line for line in output.splitlines() if line.startswith("scan ")]
    assert code == 0, output
    assert len(scans) == 3, output
    assert all(("--project-root ." in line) is not in_git for line in scans), output


@needs_semgrep
@pytest.mark.parametrize("in_git", [True, False])
def test_the_exception_rule_spares_the_scaffolded_tests_and_gates_the_package(tmp_path, in_git):
    files = {
        f"tests/{name}": (TEMPLATES / "tests" / name).read_text(encoding="utf-8")
        for name in ("changed.py", "mutate_changed.py")
    }
    semgrep = shutil.which("semgrep")
    (tmp_path / "good").mkdir()
    code, output = run_installed_semgrep(tmp_path / "good", files, in_git, semgrep)
    assert code == 0, output
    files["pkg/store.py"] = "class BadError(Exception):\n    pass\n"
    (tmp_path / "bad").mkdir()
    code, output = run_installed_semgrep(tmp_path / "bad", files, in_git, semgrep)
    assert code != 0, output
    assert "pkg/store.py" in output and "changed.py" not in output, output


# --- TC-09 external_sources.py (the template, loaded by path) ----------------------------------


def load_script():
    spec = importlib.util.spec_from_file_location("external_sources", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def archive(files):
    """A GitHub-style archive: everything sits under one top folder named <repo>-<commit>."""
    buffer = BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
        for name, content in files.items():
            data = content.encode()
            info = tarfile.TarInfo(f"repo-{COMMIT}/{name}")
            info.size = len(data)
            tar.addfile(info, BytesIO(data))
    return buffer.getvalue()


class FakeDownload:
    def __init__(self, fail=False):
        self.urls, self.fail = [], fail

    def __call__(self, url):
        self.urls.append(url)
        if self.fail:
            raise OSError("no network")
        return archive({"python/requests/rule.yaml": "rules: []\n", "README.md": "x"})


def project(tmp_path, monkeypatch, entries):
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".quality/semgrep").mkdir(parents=True)
    (tmp_path / ".quality/semgrep/external.json").write_text(json.dumps(entries))
    return tmp_path


def test_fetch_downloads_the_archive_of_the_pinned_commit_and_unpacks_it_whole(
    tmp_path, monkeypatch, capsys
):
    project(tmp_path, monkeypatch, [entry(id="one")])
    download = FakeDownload()
    assert load_script().main(["fetch"], download=download) == 0
    assert download.urls == [f"https://github.com/o/r/archive/{COMMIT}.tar.gz"]
    assert (tmp_path / ".quality/external/one/python/requests/rule.yaml").is_file()
    assert (tmp_path / ".quality/external/one/README.md").is_file()
    assert capsys.readouterr().out.splitlines() == ["fetched one"]
    assert [p.name for p in (tmp_path / ".quality/external").iterdir()] == ["one"]


def test_fetch_takes_only_the_absent_source(tmp_path, monkeypatch, capsys):
    project(tmp_path, monkeypatch, [entry(id="there"), entry(id="absent")])
    (tmp_path / ".quality/external/there").mkdir(parents=True)
    (tmp_path / ".quality/external/there/fetched.txt").write_text("x")
    download = FakeDownload()
    assert load_script().main(["fetch"], download=download) == 0
    assert len(download.urls) == 1
    assert capsys.readouterr().out.splitlines() == ["fetched absent"]
    assert [p.name for p in (tmp_path / ".quality/external/there").iterdir()] == ["fetched.txt"]


def test_fetch_with_everything_present_downloads_nothing(tmp_path, monkeypatch, capsys):
    project(tmp_path, monkeypatch, [entry(id="there")])
    (tmp_path / ".quality/external/there").mkdir(parents=True)
    (tmp_path / ".quality/external/there/fetched.txt").write_text("x")
    download = FakeDownload()
    assert load_script().main(["fetch"], download=download) == 0
    assert download.urls == []
    assert capsys.readouterr().out == ""


def test_fetch_on_an_empty_manifest_succeeds_quietly(tmp_path, monkeypatch, capsys):
    project(tmp_path, monkeypatch, [])
    assert load_script().main(["fetch"], download=FakeDownload()) == 0
    assert capsys.readouterr().out == ""


def test_a_failed_download_exits_1_and_leaves_nothing_behind(tmp_path, monkeypatch, capsys):
    project(tmp_path, monkeypatch, [entry(id="one")])
    assert load_script().main(["fetch"], download=FakeDownload(fail=True)) == 1
    captured = capsys.readouterr()
    assert "one" in captured.err
    assert captured.out == ""
    external = tmp_path / ".quality/external"
    assert not external.exists() or list(external.iterdir()) == []


def test_an_archive_that_escapes_its_folder_is_refused(tmp_path, monkeypatch):
    project(tmp_path, monkeypatch, [entry(id="one")])
    buffer = BytesIO()
    with tarfile.open(fileobj=buffer, mode="w:gz") as tar:
        info = tarfile.TarInfo("../escape.txt")
        info.size = 1
        tar.addfile(info, BytesIO(b"x"))
    assert load_script().main(["fetch"], download=lambda url: buffer.getvalue()) == 1
    assert not (tmp_path / ".quality/escape.txt").exists()
    assert not (tmp_path / ".quality/external/one").exists()


def test_paths_prints_one_line_for_the_asked_mode(tmp_path, monkeypatch, capsys):
    project(
        tmp_path,
        monkeypatch,
        [
            entry(id="a", mode="gate", paths=["x/y", "z"]),
            entry(id="b", mode="report-only", paths=["q"]),
            entry(id="c", mode="gate", paths=["w"]),
        ],
    )
    script = load_script()
    assert script.main(["paths", "gate"]) == 0
    gate = capsys.readouterr().out
    assert gate == (
        "--config .quality/external/a/x/y --config .quality/external/a/z "
        "--config .quality/external/c/w\n"
    )
    assert script.main(["paths", "report-only"]) == 0
    assert capsys.readouterr().out == "--config .quality/external/b/q\n"


def test_paths_prints_an_empty_line_when_there_is_none(tmp_path, monkeypatch, capsys):
    project(tmp_path, monkeypatch, [entry(id="b", mode="report-only")])
    assert load_script().main(["paths", "gate"]) == 0
    assert capsys.readouterr().out == "\n"


def test_paths_on_an_empty_manifest_prints_an_empty_line(tmp_path, monkeypatch, capsys):
    project(tmp_path, monkeypatch, [])
    assert load_script().main(["paths", "report-only"]) == 0
    assert capsys.readouterr().out == "\n"


def test_a_missing_manifest_exits_2_with_a_message(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)
    assert load_script().main(["paths", "gate"]) == 2
    assert "external.json" in capsys.readouterr().err


# --- TC-09 the manifest at the project boundary and the failure paths (design D-40) -------------


@dataclass(frozen=True)
class _MainOptions:
    raw: str | None = None
    argv: tuple = ("fetch",)
    download: object = None


def run_main(tmp_path, monkeypatch, entries=None, **options):
    given = _MainOptions(**options)
    monkeypatch.chdir(tmp_path)
    (tmp_path / ".quality/semgrep").mkdir(parents=True)
    (tmp_path / ".quality/semgrep/external.json").write_text(
        given.raw if given.raw is not None else json.dumps(entries)
    )
    return load_script().main(list(given.argv), download=given.download or FakeDownload())


@pytest.mark.parametrize("raw", ["{not json", '{"id": "x"}', '["x"]', "[null]", '"text"'])
def test_a_manifest_of_the_wrong_shape_exits_2_with_a_message(tmp_path, monkeypatch, capsys, raw):
    assert run_main(tmp_path, monkeypatch, raw=raw) == 2
    err = capsys.readouterr().err
    assert "external.json" in err
    assert "Traceback" not in err


@pytest.mark.parametrize(
    "changes, field",
    [
        ({"repo": "http://github.com/o/r"}, "repo"),
        ({"repo": "git@github.com:o/r"}, "repo"),
        ({"id": "Up"}, "id"),
        ({"id": "../x"}, "id"),
        ({"id": "a/b"}, "id"),
        ({"id": ""}, "id"),
        ({"commit": "a" * 39}, "commit"),
        ({"commit": "A" * 40}, "commit"),
        ({"commit": 12}, "commit"),
        ({"paths": ["../etc"]}, "paths"),
        ({"paths": ["a/../b"]}, "paths"),
        ({"paths": ["/etc"]}, "paths"),
        ({"paths": ["a b"]}, "paths"),
        ({"paths": ["a;b"]}, "paths"),
        ({"paths": "p"}, "paths"),
        ({"paths": []}, "paths"),
        ({"mode": "block"}, "mode"),
    ],
)
@pytest.mark.parametrize("command", [("fetch",), ("paths", "gate")])
def test_an_invalid_entry_exits_2_naming_the_entry_and_the_field(
    tmp_path, monkeypatch, capsys, command, changes, field
):
    download = FakeDownload()
    assert run_main(tmp_path, monkeypatch, [entry(**changes)], argv=command, download=download) == 2
    captured = capsys.readouterr()
    assert "entry 0" in captured.err, captured.err
    assert f"{field}:" in captured.err, captured.err
    assert download.urls == []
    assert captured.out == ""


def test_an_entry_missing_a_field_exits_2_naming_it(tmp_path, monkeypatch, capsys):
    e = entry()
    del e["mode"]
    assert run_main(tmp_path, monkeypatch, [e]) == 2
    assert "mode" in capsys.readouterr().err


@pytest.mark.parametrize(
    "error",
    [EOFError("cut"), http.client.IncompleteRead(b"x"), http.client.RemoteDisconnected("gone")],
)
def test_a_cut_download_exits_1_and_leaves_nothing_behind(tmp_path, monkeypatch, capsys, error):
    def download(url):
        raise error

    assert run_main(tmp_path, monkeypatch, [entry(id="one")], download=download) == 1
    assert "one" in capsys.readouterr().err
    assert list((tmp_path / ".quality/external").iterdir()) == []


def test_a_source_folder_that_is_empty_is_fetched_again(tmp_path, monkeypatch, capsys):
    project(tmp_path, monkeypatch, [entry(id="one")])
    (tmp_path / ".quality/external/one").mkdir(parents=True)
    assert load_script().main(["fetch"], download=FakeDownload()) == 0
    assert (tmp_path / ".quality/external/one/README.md").is_file()
    assert capsys.readouterr().out.splitlines() == ["fetched one"]


def test_entries_sharing_a_repo_and_commit_download_once(tmp_path, monkeypatch):
    download = FakeDownload()
    assert (
        run_main(
            tmp_path,
            monkeypatch,
            [entry(id="a"), entry(id="b"), entry(id="c", commit="b" * 40)],
            download=download,
        )
        == 0
    )
    assert len(download.urls) == 2
    assert (tmp_path / ".quality/external/a/README.md").is_file()
    assert (tmp_path / ".quality/external/b/README.md").is_file()


def test_a_trailing_slash_on_the_repo_is_dropped(tmp_path, monkeypatch):
    download = FakeDownload()
    assert (
        run_main(tmp_path, monkeypatch, [entry(repo="https://github.com/o/r/")], download=download)
        == 0
    )
    assert download.urls == [f"https://github.com/o/r/archive/{COMMIT}.tar.gz"]


# --- quality-fetch and get-tool of the rendered template (#1095, #1098, #1099) ------------------

FAKE_CURL = """#!/bin/sh
echo "$@" >> "$CURL_LOG"
out=/dev/stdout
while [ $# -gt 0 ]; do [ "$1" = -o ] && out=$2; shift; done
cat "$CURL_BODY" > "$out"
exit "$CURL_EXIT"
"""
GOOD_TOOL = "#!/bin/sh\necho good\n"
TOOLS = {"ls-lint": "LS_LINT_VERSION", "checkmake": "CHECKMAKE_VERSION"}


@dataclass(frozen=True)
class _ToolProject:
    """A project with the rendered Makefile, its shared checks fetched and Semgrep installed, whose
    downloads give `body` and end with `code`."""

    root: Path

    @property
    def quality(self):
        return self.root / ".quality"

    @property
    def lock(self):
        return self.root / "scripts/quality/semgrep.lock"

    @property
    def downloads(self):
        log = self.root / "curl.log"
        return log.read_text().splitlines() if log.exists() else []

    def version(self, name):
        return _one(rf"^{name}\s*=\s*(\S+)", (self.root / "Makefile").read_text(encoding="utf-8"))

    def tool(self, name):
        return self.quality / f"bin/{name}-{self.version(TOOLS[name])}-linux-amd64"

    def make(self, target, *variables, body=b"", code=0):
        (self.root / "body").write_bytes(body)
        env = {
            **environment(),
            "PATH": f"{self.root / 'stubs'}:{environment()['PATH']}",
            "CURL_LOG": str(self.root / "curl.log"),
            "CURL_BODY": str(self.root / "body"),
            "CURL_EXIT": str(code),
            "PIP_CONFIG_FILE": "/dev/null",
            "PIP_NO_INDEX": "1",
            "PIP_FIND_LINKS": str(self.root / "wheels"),
        }
        done = subprocess.run(
            ["make", target, "QUALITY_OS=linux", "QUALITY_ARCH=amd64", *variables],
            cwd=self.root,
            env=env,
            capture_output=True,
            text=True,
            timeout=60,
        )
        return done.returncode, done.stdout + done.stderr


def _write_program(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)
    path.chmod(0o755)


@pytest.fixture
def tool_project(tmp_path):
    template = MAKEFILE_TMPL.read_text(encoding="utf-8").replace("<<ARCHETYPE_LINE>>\n", "")
    (tmp_path / "Makefile").write_text(render_placeholders(template))
    made = _ToolProject(tmp_path)
    _write_program(tmp_path / "stubs/curl", FAKE_CURL)
    _write_program(
        made.quality / "venv/bin/semgrep", f"#!/bin/sh\necho {made.version('SEMGREP_VERSION')}\n"
    )
    (made.quality / ".version").write_text(f"{made.version('QUALITY_VERSION')}\n")
    (made.quality / "semgrep").mkdir()
    (made.quality / "semgrep/external.json").write_text("[]")
    (tmp_path / "scripts/quality").mkdir(parents=True)
    shutil.copy(SCRIPT, tmp_path / "scripts/quality")
    digest = hashlib.sha256(GOOD_TOOL.encode()).hexdigest()
    (tmp_path / "scripts/quality/tools.sha256").write_text(
        "".join(f"{digest}  {made.tool(name).name}\n" for name in TOOLS)
    )
    for lock in (made.lock, made.quality / "venv/semgrep.lock"):
        lock.write_text(_lock(made.version("SEMGREP_VERSION"), "0" * 64))
    return made


def _lock(version, digest):
    return f"semgrep=={version} \\\n    --hash=sha256:{digest}\n"


def _semgrep_wheel(folder, version):
    """A wheel whose `semgrep` prints `version`, for an installation without the network; its digest."""
    folder.mkdir()
    wheel = folder / f"semgrep-{version}-py3-none-any.whl"
    info = f"semgrep-{version}.dist-info"
    files = {
        f"semgrep-{version}.data/scripts/semgrep": f"#!python\nprint('{version}')\n",
        f"{info}/METADATA": f"Metadata-Version: 2.1\nName: semgrep\nVersion: {version}\n",
        f"{info}/WHEEL": "Wheel-Version: 1.0\nRoot-Is-Purelib: true\nTag: py3-none-any\n",
    }
    files[f"{info}/RECORD"] = "".join(f"{name},,\n" for name in (*files, f"{info}/RECORD"))
    with zipfile.ZipFile(wheel, "w") as made:
        for name, text in files.items():
            made.writestr(name, text)
    return hashlib.sha256(wheel.read_bytes()).hexdigest()


def test_semgrep_is_installed_again_when_its_lock_changes(tool_project):
    """#1097: an installation made without this lock, or with an older one, does not stay."""
    version = tool_project.version("SEMGREP_VERSION")
    digest = _semgrep_wheel(tool_project.root / "wheels", version)
    tool_project.lock.write_text(_lock(version, digest))
    code, output = tool_project.make("quality-tools", body=GOOD_TOOL.encode())
    assert code == 0, output
    assert (tool_project.quality / "venv/pyvenv.cfg").is_file()
    installed = (tool_project.quality / "venv/semgrep.lock").read_text()
    assert installed == tool_project.lock.read_text()


def test_a_wrong_semgrep_hash_stops_the_installation(tool_project):
    """#1097: and the next run does not take the half-made environment for a good one."""
    version = tool_project.version("SEMGREP_VERSION")
    _semgrep_wheel(tool_project.root / "wheels", version)
    tool_project.lock.write_text(_lock(version, "1" * 64))
    for _ in range(2):
        code, output = tool_project.make("quality-tools", body=GOOD_TOOL.encode())
        assert code != 0, output
        assert "DO NOT MATCH THE HASHES" in output
    assert not (tool_project.quality / "venv/bin/semgrep").exists()


def test_semgrep_is_installed_from_wheels_with_hashes_only():
    """#1097: a source package runs build tools that no hash covers."""
    recipe = MAKEFILE_TMPL.read_text(encoding="utf-8")
    assert "install --quiet --require-hashes --only-binary :all: -r scripts/quality/" in recipe


def test_a_semgrep_version_that_the_lock_does_not_hold_is_named(tool_project):
    """#1097"""
    code, output = tool_project.make("quality-tools", "SEMGREP_VERSION=9.9.9")
    assert code != 0, output
    assert "scripts/quality/semgrep.lock does not hold semgrep 9.9.9" in output


def test_the_tools_are_downloaded_once(tool_project):
    for _ in range(2):
        code, output = tool_project.make("quality-tools", body=GOOD_TOOL.encode())
        assert code == 0, output
    assert len(tool_project.downloads) == len(TOOLS)
    assert [tool_project.tool(name).read_text() for name in TOOLS] == [GOOD_TOOL] * len(TOOLS)
    assert all(tool_project.tool(name).stat().st_mode & 0o111 for name in TOOLS)


@pytest.mark.parametrize("name", TOOLS)
def test_a_replaced_tool_fails_the_checksum_and_is_named(tool_project, name):
    """#1095: a program already in .quality/bin is checked too, and a wrong one does not stay."""
    for tool in TOOLS:
        _write_program(tool_project.tool(tool), GOOD_TOOL)
    _write_program(tool_project.tool(name), "#!/bin/sh\necho REPLACED\n")
    code, output = tool_project.make("quality-tools")
    assert code != 0, output
    version = tool_project.version(TOOLS[name])
    assert f"{name} {version} checksum mismatch on linux-amd64" in output
    assert not tool_project.tool(name).exists()


@pytest.mark.parametrize("body", [b"", b"half a pro"], ids=["404", "cut off"])
def test_a_failed_tool_download_names_the_tool_and_leaves_no_file(tool_project, body):
    """#1098"""
    code, output = tool_project.make("quality-tools", body=body, code=22)
    assert code != 0, output
    version = tool_project.version(TOOLS["ls-lint"])
    assert f"cannot download ls-lint {version} for linux-amd64" in output
    assert list((tool_project.quality / "bin").iterdir()) == []


@pytest.mark.parametrize("kind", ["folder", "file"])
def test_quality_fetch_refuses_a_place_it_did_not_make(tool_project, kind):
    """#1099"""
    victim = tool_project.root / "victim"
    note = victim / "note.txt" if kind == "folder" else victim
    note.parent.mkdir(exist_ok=True)
    note.write_text("precious")
    code, output = tool_project.make(
        "quality-fetch", "QUALITY_DIR=victim", body=archive({"quality/README.md": "new"})
    )
    assert note.is_file(), output
    assert note.read_text() == "precious"
    assert code != 0, output
    assert "victim" in output
    assert tool_project.downloads == []


@pytest.mark.parametrize("before", ["absent", "empty", "older"])
def test_quality_fetch_fills_a_place_that_is_free_or_its_own(tool_project, before):
    place = tool_project.root / "shared"
    if before != "absent":
        place.mkdir()
    if before == "older":
        (place / ".version").write_text("v0.0.1\n")
        (place / "old.txt").write_text("old")
    code, output = tool_project.make(
        "quality-fetch", "QUALITY_DIR=shared", body=archive({"quality/README.md": "new"})
    )
    assert code == 0, output
    assert sorted(p.name for p in place.iterdir()) == [".version", "README.md"]
    assert (place / ".version").read_text().strip() == tool_project.version("QUALITY_VERSION")


@pytest.mark.parametrize("ending", ["exit 1", "kill -9 $PPID"], ids=["fails", "is killed"])
def test_quality_fetch_repairs_a_folder_that_was_filled_in_part(tool_project, ending):
    """Between two file systems the folder is copied file by file, so it can stop halfway."""
    shutil.rmtree(tool_project.quality)
    half = (
        '#!/bin/sh\nfrom=$1\nfor to; do [ -d "$to" ] && from=$to && break; done\nfor to; do :; done\n'
        'mkdir -p "$to"\necho half > "$to/README.md"\n'
        '[ ! -f "$from/.version" ] || cat "$from/.version" > "$to/.version"\n'
    )
    for name in ("cp", "mv"):
        _write_program(tool_project.root / "stubs" / name, f"{half}{ending}\n")
    body = archive({"quality/README.md": "new"})
    code, output = tool_project.make("quality-fetch", body=body)
    assert code != 0, output
    for name in ("cp", "mv"):
        (tool_project.root / "stubs" / name).unlink()
    code, output = tool_project.make("quality-fetch", body=body)
    assert code == 0, output
    assert (tool_project.quality / "README.md").read_text() == "new"


# --- TC-14 each tool version agrees across the files that name it (design D-40) -----------------


def _one(pattern, text):
    found = set(re.findall(pattern, text, re.M))
    assert len(found) == 1, (pattern, found)
    return found.pop()


def test_each_tool_version_agrees_across_files():
    make = MAKEFILE_TMPL.read_text(encoding="utf-8")
    shas = (TEMPLATES / "quality/tools.sha256").read_text(encoding="utf-8")
    requirements = (ROOT / "requirements-quality.txt").read_text(encoding="utf-8")
    ruff_pin = _one(
        r"^\s*\"ruff==([^\"]+)\"",
        (TEMPLATES / "root/pyproject.toml.tmpl").read_text(encoding="utf-8"),
    )
    versions = {  # tool -> every version the files name
        "semgrep": {
            _one(r"^SEMGREP_VERSION\s*=\s*(\S+)", make),
            _one(
                r"^semgrep==(\S+)",
                (TEMPLATES / "quality/semgrep.lock").read_text(encoding="utf-8"),
            ),
            _one(r"^semgrep==(\S+)", requirements),
        },
        "ls-lint": {
            _one(r"^LS_LINT_VERSION\s*=\s*(\S+)", make),
            *re.findall(r"  ls-lint-([\d.]+)-", shas),
        },
        "checkmake": {
            _one(r"^CHECKMAKE_VERSION\s*=\s*(\S+)", make),
            *re.findall(r"  checkmake-([\d.]+)-", shas),
        },
        "vale": {
            _one(
                r"Vale \(([\d.]+)\)",
                (ROOT / "docs/modules/ROOT/pages/development/quality.adoc").read_text(
                    encoding="utf-8"
                ),
            )
        },
        "ruff": {
            ruff_pin,
            _one(r"^ruff==(\S+)", requirements),
            _one(
                r"rev:\s*v(\S+)",
                (TEMPLATES / "root/dot-pre-commit-config.yaml").read_text(encoding="utf-8"),
            ),
        },
    }
    registered = {
        d["name"].lower(): str(d["pin"])
        for d in yaml.safe_load((ROOT / "dependencies.yaml").read_text(encoding="utf-8"))
        if d["name"].lower() in versions and "pin" in d
    }
    for tool, pin in registered.items():
        versions[tool].add(pin)
    assert {t: v for t, v in versions.items() if len(v) != 1} == {}


# --- TC-15 the stopping rule and its neighbours (design D-54, D-55) -----------------------------


def _checklist_rule(n):
    text = (COSMIC / "references/testing-checklist.md").read_text(encoding="utf-8")
    body = re.search(rf"^{n}\. (.*?)(?=^\d+\. |^## |\Z)", text, re.M | re.S).group(1)
    return " ".join(body.split())


def _missing(text, phrases):
    return [p for p in phrases if p not in text]


def test_where_to_stop_rule_22_holds_its_phrases():
    phrases = ("minimal necessary and sufficient", "for confidence", "report names")
    assert _missing(_checklist_rule(22), phrases) == [], "Where to stop"


def test_rules_that_fail_through_one_branch_rule_8_holds_its_phrases():
    phrases = ("distinct failure branch", "share one negative case")
    assert _missing(_checklist_rule(8), phrases) == [], "Rules that fail through one branch"


def test_a_property_and_its_examples_rule_10_holds_its_phrases():
    phrases = ("RuleBasedStateMachine", "Schemathesis", "instead of the example cases")
    assert _missing(_checklist_rule(10), phrases) == [], "A property and its examples"


def test_examples_rows_in_one_class_bdd_gherkin_quality_checks():
    gherkin = (ROOT / "skills/bdd-gherkin/SKILL.md").read_text(encoding="utf-8")
    checks = gherkin.split("## Quality checks", 1)[1].split("\n## ", 1)[0]
    phrase = "One `Examples:` row per equivalence class or boundary"
    assert phrase in checks, "Examples rows in one class"


def test_coverage_below_the_floor_the_row_holds_its_phrases():
    principles = (COSMIC / "references/principles-and-anti-patterns.md").read_text(encoding="utf-8")
    row = next(
        line for line in principles.splitlines() if line.startswith("| `BP-COVERAGE-PER-LAYER`")
    )
    phrases = ("80%", "never add a test only to raise the number")
    assert _missing(row, phrases) == [], "Coverage below the floor"


# --- C-TC-9..12, C-IT-1 Vale: configuration, manifest, folder and fixtures (design D-8, D-9, D-29) ---

VALE_MANIFEST_FIELDS = ("id", "repository", "tag", "licence", "reason", "mode")
VALE_FILES = {"vale.ini", "external.json"}
VALE_PACKAGE = re.compile(r"/vale-cli/([^/]+)/releases/download/([^/]+)/\1\.zip$")


def vale_manifest_problems(entries):
    if not isinstance(entries, list):
        return ["vale manifest: must be a list of entries"]
    problems, seen = [], set()
    for position, item in enumerate(entries):
        name = item.get("id") or f"#{position}"
        for field in VALE_MANIFEST_FIELDS:
            value = item.get(field)
            if not isinstance(value, str) or not value.strip():
                problems.append(f"{name}: {field} is missing or empty")
        if item.get("mode") != "report-only":
            problems.append(f"{name}: mode must be report-only")
        if name in seen:
            problems.append(f"{name}: duplicate id")
        seen.add(name)
    return problems


def vale_folder_problems(folder):
    return [
        f"{p.name}: not a Vale configuration or manifest"
        for p in sorted(folder.rglob("*"))
        if p.is_file() and p.relative_to(folder).as_posix() not in VALE_FILES
    ]


def vale_packages(ini_text):
    """Package id -> release tag, read from the `Packages` line of a Vale configuration."""
    line = re.search(r"^Packages\s*=\s*(.+)$", ini_text, re.M)
    found = {}
    for address in (a.strip() for a in line.group(1).split(",")) if line else []:
        match = VALE_PACKAGE.search(address)
        found[match.group(1) if match else address] = match.group(2) if match else ""
    return found


def vale_rules(ini_text):
    return sorted(re.findall(r"^(\w+\.\w+)\s*=\s*YES\s*$", ini_text, re.M))


def vale_entry(**changes):
    base = {
        "id": "Google",
        "repository": "https://github.com/vale-cli/Google",
        "tag": "v0.7.2",
        "licence": "MIT",
        "reason": "a reason",
        "mode": "report-only",
    }
    return {**base, **changes}


def test_c_tc_9_the_vale_configuration_has_a_bad_and_a_good_page():
    assert VALE_INI.is_file()
    assert (VALE_FIX / "bad.md").is_file()
    assert (VALE_FIX / "good.md").is_file()


def test_c_tc_10_the_live_vale_manifest_is_valid():
    assert vale_manifest_problems(json.loads(VALE_MANIFEST.read_text(encoding="utf-8"))) == []


@pytest.mark.parametrize(
    "field", VALE_MANIFEST_FIELDS[1:]
)  # an entry with no id has no name to show
def test_c_tc_10_a_missing_field_names_the_entry_and_the_field(field):
    e = vale_entry(id="the-entry")
    del e[field]
    assert any("the-entry" in p and field in p for p in vale_manifest_problems([e])), field


@pytest.mark.parametrize("field", ["tag", "licence", "reason"])
def test_c_tc_10_an_empty_field_names_the_entry_and_the_field(field):
    problems = vale_manifest_problems([vale_entry(id="the-entry", **{field: ""})])
    assert any("the-entry" in p and field in p for p in problems), problems


def test_c_tc_10_a_mode_other_than_report_only_is_named():
    assert any("mode" in p for p in vale_manifest_problems([vale_entry(mode="gate")]))


def test_c_tc_11_the_vale_folder_holds_only_its_two_files():
    assert vale_folder_problems(VALE) == []
    assert {p.name for p in VALE.iterdir()} == VALE_FILES


def test_c_tc_11_a_style_file_is_named(tmp_path):
    for name in VALE_FILES:
        (tmp_path / name).write_text("x", encoding="utf-8")
    (tmp_path / "styles/Google").mkdir(parents=True)
    (tmp_path / "styles/Google/EmDash.yml").write_text("x", encoding="utf-8")
    assert any("EmDash.yml" in p for p in vale_folder_problems(tmp_path))


def test_c_tc_12_the_packages_equal_the_manifest_ids():
    ids = {e["id"] for e in json.loads(VALE_MANIFEST.read_text(encoding="utf-8"))}
    assert set(vale_packages(VALE_INI.read_text(encoding="utf-8"))) == ids


def test_c_tc_12_each_package_sits_at_its_manifest_tag():
    tags = {e["id"]: e["tag"] for e in json.loads(VALE_MANIFEST.read_text(encoding="utf-8"))}
    assert vale_packages(VALE_INI.read_text(encoding="utf-8")) == tags


def test_c_tc_12_a_package_with_no_entry_is_seen():
    ini = "Packages = https://github.com/vale-cli/Other/releases/download/v1/Other.zip\n"
    assert set(vale_packages(ini)) == {"Other"}


@needs_vale
def test_c_it_1_vale_flags_the_bad_page_once_per_enabled_rule_and_leaves_the_good_page(
    tmp_path, monkeypatch
):
    ini_text = VALE_INI.read_text(encoding="utf-8")
    rules = vale_rules(ini_text)
    assert rules, "no enabled rule in vale.ini"
    config = tmp_path / "vale.ini"
    config.write_text(
        ini_text, encoding="utf-8"
    )  # a copy: the sync lands beside it, never in quality/
    monkeypatch.setenv("XDG_CONFIG_HOME", str(tmp_path / "xdg-config"))
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg-data"))
    sync = subprocess.run(
        ["vale", "sync", "--config", str(config)], capture_output=True, text=True, timeout=300
    )
    assert sync.returncode == 0, sync.stdout + sync.stderr
    run = subprocess.run(
        [
            "vale",
            "--config",
            str(config),
            "--output=JSON",
            "--no-exit",
            str(VALE_FIX / "bad.md"),
            str(VALE_FIX / "good.md"),
        ],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert run.returncode == 0, run.stdout + run.stderr
    found = {
        Path(path).name: [a["Check"] for a in alerts]
        for path, alerts in json.loads(run.stdout).items()
    }
    assert sorted(found.get("bad.md", [])) == rules
    assert found.get("good.md", []) == []
    assert not (VALE / "styles").exists()


# --- TC-07 check_contracts.py (the template, run as a script; design D-11) ---------------------

CHECK_CONTRACTS = TEMPLATES / "quality/check_contracts.py"
CONTRACT_HEAD = "[importlinter]\nroot_package = mypkg\n\n"
LAYERS = (
    "[importlinter:contract:layers]\nname = Layers\ntype = layers\ncontainers = mypkg\n"
    "exhaustive = true\nlayers =\n    (services)\n    (models)\n"
)

CONTRACT_CASES = {
    "clean, no ignore_imports": (CONTRACT_HEAD + LAYERS, 0, []),
    "no exhaustive root contract": (
        CONTRACT_HEAD + LAYERS.replace("exhaustive = true\n", ""),
        1,
        [".importlinter:1: mypkg: no layers contract is exhaustive over the root package"],
    ),
    "exhaustive but the root is not a container": (
        CONTRACT_HEAD + LAYERS.replace("containers = mypkg", "containers = other"),
        1,
        [".importlinter:1: mypkg: no layers contract is exhaustive over the root package"],
    ),
    "ignore entry with a decision comment above": (
        CONTRACT_HEAD
        + LAYERS
        + "ignore_imports =\n    ; ADR-7 legacy bridge\n    mypkg.a -> mypkg.b\n",
        0,
        [],
    ),
    "comment two lines above": (
        CONTRACT_HEAD + LAYERS + "ignore_imports =\n    # D-3 bridge\n\n    mypkg.a -> mypkg.b\n",
        1,
        [".importlinter:15: mypkg.a -> mypkg.b: no decision comment on the line above"],
    ),
    "inline comment does not count": (
        CONTRACT_HEAD + LAYERS + "ignore_imports =\n    mypkg.a -> mypkg.b  ; DEC-4 bridge\n",
        1,
        [
            ".importlinter:13: mypkg.a -> mypkg.b  ; DEC-4 bridge: no decision comment on the line above"
        ],
    ),
    "comment without a decision id": (
        CONTRACT_HEAD + LAYERS + "ignore_imports =\n    ; legacy bridge\n    mypkg.a -> mypkg.b\n",
        1,
        [".importlinter:14: mypkg.a -> mypkg.b: no decision comment on the line above"],
    ),
    "exhaustive_ignores entry without a comment": (
        CONTRACT_HEAD + LAYERS + "exhaustive_ignores =\n    config\n",
        1,
        [".importlinter:13: config: no decision comment on the line above"],
    ),
    "exhaustive_ignores entry with a comment": (
        CONTRACT_HEAD + LAYERS + "exhaustive_ignores =\n    # DEC-12 settings module\n    config\n",
        0,
        [],
    ),
    "worked example: the second entry under one comment fails": (
        CONTRACT_HEAD
        + LAYERS
        + "ignore_imports =\n    ; ADR-7 legacy bridge, removed with the rewrite\n"
        "    mypkg.loader.services -> mypkg.api.adapters\n    mypkg.loader.services -> mypkg.api.models\n",
        1,
        [
            ".importlinter:15: mypkg.loader.services -> mypkg.api.models: no decision comment on the line above"
        ],
    ),
}


@pytest.mark.parametrize("text, code, lines", CONTRACT_CASES.values(), ids=CONTRACT_CASES.keys())
def test_tc_07_check_contracts_exit_code_and_messages(tmp_path, text, code, lines):
    (tmp_path / ".importlinter").write_text(text, encoding="utf-8")
    run = subprocess.run(
        ["python3", str(CHECK_CONTRACTS)], capture_output=True, text=True, cwd=tmp_path
    )
    assert run.returncode == code, run.stdout + run.stderr
    assert (run.stdout + run.stderr).splitlines() == lines


def test_tc_07_check_contracts_missing_file_exits_2_with_a_message(tmp_path):
    run = subprocess.run(
        ["python3", str(CHECK_CONTRACTS)], capture_output=True, text=True, cwd=tmp_path
    )
    assert run.returncode == 2
    assert ".importlinter" in run.stdout + run.stderr
