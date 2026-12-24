"""Guard of the spec shortening (D-2, INV-1); deleted with the change (D-19).

The baseline was written once by `python -m tests.test_spec_shortening`; never edit it by hand.
"""

import json
import re
from collections import Counter
from dataclasses import asdict, dataclass
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
SPECS = REPO / "openspec/specs"
CHANGE = REPO / "openspec/changes/architecture-as-docs"
BASELINE = CHANGE / "evidence/spec-baseline"
TABLE = CHANGE / "evidence/spec-shortening.tsv"
COLUMNS = ["spec", "requirement", "kind", "text", "old"]

HEADING = re.compile(r"^(#{1,6})\s+(?:(Requirement|Scenario):\s*)?(.*)$")
ITEM = re.compile(r"^\s*(?:[-*+]|\d{1,2}\.)\s+")
KEYWORD = re.compile(r"^\*\*(?:GIVEN|WHEN|THEN|AND)\*\*\s*")
SENTENCE_END = re.compile(r"(?<!e\.g\.)(?<!i\.e\.)(?<!\bvs\.)(?<!\bcf\.)(?<=[.!?])\s+")
DOCS_PATH = re.compile(r"docs/(?:[^\s`()\[\]\"',;]*[^\s`()\[\]\"',;:.!?])?")
BINDING = re.compile(r"\b(?:SHALL|MUST)\b")


@dataclass
class Sentence:
    text: str
    in_body: bool  # stands in a requirement body, not in a scenario or the preamble


@dataclass
class Spec:
    sentences: list[Sentence]
    requirements: list[str]
    scenarios: list[str]


@dataclass
class Row:
    spec: str
    requirement: str
    kind: str
    text: str
    old: str


def split_sentences(block: str) -> list[str]:
    return [s for s in SENTENCE_END.split(" ".join(block.split())) if s]


def read_spec(markdown: str) -> Spec:
    """Cut a spec into sentences; paragraphs, list items, table rows and code lines end one."""
    spec = Spec([], [], [])
    block: list[str] = []
    in_body = fenced = False

    def close() -> None:
        text = KEYWORD.sub("", " ".join(block).strip())
        spec.sentences.extend(Sentence(s, in_body) for s in split_sentences(text))
        block.clear()

    for line in markdown.splitlines():
        if line.lstrip().startswith("```"):
            close()
            fenced = not fenced
        elif fenced:
            if line.strip():
                spec.sentences.append(Sentence(line.strip(), in_body))
        elif heading := HEADING.match(line):
            close()
            _, kind, name = heading.groups()
            in_body = kind == "Requirement"
            if kind:
                names = spec.requirements if in_body else spec.scenarios
                names.append(name.strip())
        elif not line.strip():
            close()
        elif ITEM.match(line):
            close()
            block.append(ITEM.sub("", line))
        elif line.lstrip().startswith("|"):
            close()
            block.append(line)
            close()
        else:
            block.append(line.strip())
    close()
    return spec


def key(text: str) -> str:
    """What two texts are compared by: no whitespace, any docs/ path as a placeholder."""
    return "".join(DOCS_PATH.sub("docs/*", text).split())


def shortening_problems(name: str, baseline: Spec, current: str, rows: list[Row]) -> list[str]:
    now = read_spec(current)
    rows = [row for row in rows if row.spec == name]
    anywhere = Counter(key(s.text) for s in now.sentences)
    bodies = Counter(key(s.text) for s in now.sentences if s.in_body)
    reworded = {key(r.old): split_sentences(r.text) for r in rows if r.kind == "reworded"}
    problems = []

    for sentence in baseline.sentences:
        old = key(sentence.text)
        binding = sentence.in_body and BINDING.search(sentence.text)
        new = reworded.get(old)
        if anywhere[old]:
            anywhere[old] -= 1
            if binding and not bodies[old]:
                problems.append(f"{name}: no longer in a requirement body: {sentence.text}")
            bodies[old] -= 1
        elif new:
            found = bodies if binding else anywhere
            where = " in a requirement body" if binding else ""
            problems += [
                f"{name}: reworded text not found{where}: {s}" for s in new if not found[key(s)]
            ]
        else:
            problems.append(f"{name}: sentence missing: {sentence.text}")

    lost = Counter(map(key, baseline.scenarios)) - Counter(map(key, now.scenarios))
    problems += [f"{name}: scenario missing: {s}" for s in baseline.scenarios if key(s) in lost]

    for kind, old_names, new_names in (
        ("new-name", baseline.requirements, now.requirements),
        ("written-scenario", baseline.scenarios, now.scenarios),
    ):
        known = {key(n) for n in old_names} | {key(r.text) for r in rows if r.kind == kind}
        problems += [f"{name}: no {kind} row: {n}" for n in new_names if key(n) not in known]
    return problems


def read_rows(table: Path) -> list[Row]:
    header, *lines = table.read_text(encoding="utf-8").splitlines()
    assert header.split("\t") == COLUMNS, f"{table.name}: header must be {COLUMNS}"
    cells = [line.split("\t") for line in lines if line.strip()]
    return [Row(*c, *[""] * (len(COLUMNS) - len(c))) for c in cells]  # editors strip tabs


def read_baseline(path: Path) -> Spec:
    data = json.loads(path.read_text(encoding="utf-8"))
    sentences = [Sentence(**s) for s in data.pop("sentences")]
    return Spec(sentences=sentences, **data)


def write_baseline() -> None:
    BASELINE.mkdir(parents=True, exist_ok=True)
    for path in sorted(SPECS.glob("*/spec.md")):
        data = asdict(read_spec(path.read_text(encoding="utf-8")))
        text = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
        (BASELINE / f"{path.parent.name}.json").write_text(text, encoding="utf-8")


@pytest.mark.parametrize("name", sorted(p.stem for p in BASELINE.glob("*.json")))
def test_spec_shortening_keeps_rules(name):
    current = SPECS / name / "spec.md"
    assert current.is_file(), f"{name}: spec is gone"
    problems = shortening_problems(
        name,
        read_baseline(BASELINE / f"{name}.json"),
        current.read_text(encoding="utf-8"),
        read_rows(TABLE),
    )
    assert not problems, "\n".join(problems)


def spec_text(*requirements: str) -> str:
    return "# demo\n\n## Requirements\n\n" + "\n\n".join(requirements) + "\n"


BEFORE = spec_text(
    "### Requirement: A\n"
    "The tool SHALL read `docs/a/b.md`. It MUST never write.\n"
    "For example, a log.\n\n"
    "#### Scenario: Reading\n- **WHEN** it runs\n- **THEN** it reads"
)

SPLIT = spec_text(
    "### Requirement: A\nThe tool SHALL read `docs/modules/ROOT/pages/a/b.adoc`.\n\n"
    "#### Scenario: Reading\n- **WHEN** it runs\n- **THEN** it reads\n\n"
    "#### Scenario: A log\n- **WHEN** asked\n- **THEN** For example, a log.",
    "### Requirement: A, second rule\nIt MUST never\nwrite.\n\n"
    "#### Scenario: No write\n- **WHEN** it runs\n- **THEN** nothing is written",
)

SPLIT_ROWS = [
    Row("demo", "A", "written-scenario", "A log", ""),
    Row("demo", "A", "new-name", "A, second rule", ""),
    Row("demo", "A, second rule", "written-scenario", "No write", ""),
]


def check(current: str, rows: list[Row] = SPLIT_ROWS) -> list[str]:
    return shortening_problems("demo", read_spec(BEFORE), current, rows)


def test_correct_split_passes():
    assert check(SPLIT) == []


def test_dropped_sentence_fails():
    problems = check(SPLIT.replace("For example, a log.", "a log is kept"))
    assert any("demo" in p and "For example, a log." in p for p in problems)


def test_altered_sentence_fails():
    problems = check(SPLIT.replace("It MUST never", "Unless asked, It MUST never"))
    assert any("It MUST never write." in p for p in problems)


def test_reworded_row_needs_its_new_text():
    row = Row("demo", "A", "reworded", "It MUST not write.", "It MUST never write.")
    rows = [*SPLIT_ROWS, row]
    assert check(SPLIT.replace("It MUST never\nwrite.", "It MUST not write."), rows) == []
    problems = check(SPLIT.replace("It MUST never\nwrite.", "It writes."), rows)
    assert any("It MUST not write." in p for p in problems)


def test_binding_sentence_moved_into_scenario_fails():
    moved = SPLIT.replace("It MUST never\nwrite.", "Nothing.").replace(
        "- **THEN** nothing is written", "- **THEN** It MUST never write."
    )
    problems = check(moved)
    assert any("requirement body" in p and "It MUST never write." in p for p in problems)


def test_missing_scenario_name_fails():
    problems = check(SPLIT.replace("Scenario: Reading", "Scenario: Seeing"))
    assert any("Reading" in p for p in problems)


def test_new_names_need_rows():
    problems = check(SPLIT, [])
    for name in ("A log", "A, second rule", "No write"):
        assert any(name in p for p in problems)


def test_row_without_trailing_old_column_is_read(tmp_path):
    table = tmp_path / "table.tsv"
    table.write_text("\t".join(COLUMNS) + "\ndemo\tA\tnew-name\tA, second rule\n")
    assert read_rows(table) == [Row("demo", "A", "new-name", "A, second rule", "")]


if __name__ == "__main__":
    write_baseline()
