"""check_style.py (the template, run as a script) on small repositories (design D-1, D-5).

Tests assert the exit code, the file a finding names and a key word, on the gate table the skill
development-style holds.
"""

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/check_style.py"
GATE = ROOT / "skills/development-style/assets/gate.tsv"
RECORD = "development-style.toml"
CONF = "skillery-conf.toml"
PROMOTION = {"decision": "DEC-4", "content_approved_by": "Ana", "promotion_approved_by": "Dan"}


def entry(outcome: str, to: str, **extra: str) -> str:
    keys = {"outcome": outcome, "to": to, "date": "2026-12-24", **extra}
    return "[[gate]]\n" + "".join(f'{key} = "{value}"\n' for key, value in keys.items())


def record(style: str, *entries: str) -> str:
    return f'style = "{style}"\n' + "".join(entries or (entry("setup", style),))


def agents_line(style: str) -> str:
    return f"- **Development style:** {style} ({RECORD}) → **development-style**\n"


@pytest.fixture
def repo(tmp_path: Path) -> Path:
    (tmp_path / "scripts/quality").mkdir(parents=True)
    shutil.copy(GATE, tmp_path / "scripts/quality/style-gate.tsv")
    return tmp_path


def put(root: Path, name: str, text: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def run(root: Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, str(SCRIPT), str(root)], capture_output=True, text=True)


def assert_clean(root: Path) -> None:
    result = run(root)
    assert (result.returncode, result.stdout, result.stderr) == (0, "", "")


def assert_finding(root: Path, file: str, word: str) -> None:
    """Exactly one finding, `file: what: reason`, naming `file` and holding `word`."""
    result = run(root)
    assert result.returncode == 1, result.stderr
    (line,) = result.stdout.splitlines()
    assert line.startswith(f"{file}: ")
    assert len(line.split(": ", 2)) == 3
    assert word in line


@pytest.mark.parametrize(
    "text",
    [
        record("engineered"),
        record(
            "low-code", entry("setup", "low-code"), entry("harden", "low-code", decision="DEC-2")
        ),
        record(
            "engineered",
            entry("setup", "prototype-first"),
            entry("promote", "engineered", **PROMOTION),
        ),
    ],
)
def test_clean_record(repo, text):
    put(repo, RECORD, text)
    assert_clean(repo)


def test_no_record(tmp_path):
    put(tmp_path, "openspec/changes/a/tasks.md", "- [ ] 1.1\n")
    put(tmp_path, "quality-profile.toml", 'tier = "critical"\n')
    assert_clean(tmp_path)


def test_unknown_style(repo):
    put(repo, RECORD, record("waterfall"))
    assert_finding(repo, RECORD, "unknown")


@pytest.mark.parametrize(
    "text",
    [record("engineered", entry("setup", "low-code")), entry("setup", "low-code")],
    ids=["edited", "no-key"],
)
def test_style_edited_without_entry(repo, text):
    put(repo, RECORD, text)
    assert_finding(repo, RECORD, "last")


def test_two_style_keys(repo):
    put(repo, RECORD, 'style = "engineered"\n' + record("low-code"))
    result = run(repo)
    assert result.returncode == 2
    (line,) = result.stderr.splitlines()
    assert RECORD in line


@pytest.mark.parametrize(
    "text",
    [
        record("low-code", entry("harden", "low-code", decision="DEC-2")),
        'style = "low-code"\n',
    ],
)
def test_first_entry_is_not_setup(repo, text):
    put(repo, RECORD, text)
    assert_finding(repo, RECORD, "setup")


def test_entry_without_decision(repo):
    put(repo, RECORD, record("low-code", entry("setup", "low-code"), entry("harden", "low-code")))
    assert_finding(repo, RECORD, "decision")


@pytest.mark.parametrize(
    "first, outcome, after",
    [
        ("low-code", "promote", "engineered"),
        ("prototype-first", "discard", "engineered"),
        ("engineered", "carry-on", "low-code"),
    ],
)
def test_transition_not_in_gate_table(repo, first, outcome, after):
    put(repo, RECORD, record(after, entry("setup", first), entry(outcome, after, **PROMOTION)))
    assert_finding(repo, RECORD, "gate table")


@pytest.mark.parametrize("approval", ["content_approved_by", "promotion_approved_by"])
@pytest.mark.parametrize("value", [None, ""])
def test_promotion_with_one_approval(repo, approval, value):
    approvals = {
        key: name for key, name in {**PROMOTION, approval: value}.items() if name is not None
    }
    put(
        repo,
        RECORD,
        record(
            "engineered",
            entry("setup", "prototype-first"),
            entry("promote", "engineered", **approvals),
        ),
    )
    assert_finding(repo, RECORD, approval)


@pytest.mark.parametrize("style", ["low-code", "prototype-first"])
def test_critical_light_style_without_decision(repo, style):
    put(repo, "quality-profile.toml", 'tier = "critical"\n')
    put(repo, RECORD, record(style))
    assert_finding(repo, RECORD, "critical")
    put(repo, RECORD, record(style, entry("setup", style, decision="DEC-1")))
    assert_clean(repo)


@pytest.mark.parametrize("text", [None, record("engineered")])
def test_record_removed_agents_line_remains(repo, text):
    put(repo, "AGENTS.md", "# Manual\n" + agents_line("low-code"))
    if text:
        put(repo, RECORD, text)
    assert_finding(repo, "AGENTS.md", "low-code")


def test_agents_line_matching_the_record(repo):
    put(repo, "AGENTS.md", agents_line("low-code"))
    put(repo, RECORD, record("low-code"))
    assert_clean(repo)


def test_plan_before_fate_decision(repo):
    put(repo, RECORD, record("prototype-first"))
    put(repo, "openspec/changes/archive/2026-01-01-old/tasks.md", "- [x] 1.1\n")
    assert_clean(repo)
    put(repo, "openspec/changes/shop/tasks.md", "- [ ] 1.1\n")
    assert_finding(repo, "openspec/changes/shop/tasks.md", "fate decision")


@pytest.mark.parametrize(
    "name, text",
    [
        ("app.py", "import prototype\n"),
        ("src/app.py", "import os, prototype.cart as cart\n"),
        ("src/app.py", "def f():\n    from prototype.cart import total\n"),
        ("src/app.py", "from ..prototype import cart\n"),
        ("app.py", "from . import (\n    models,\n    prototype,\n)\n"),
        ("web/app.ts", "import { total } from '../prototype/cart';\n"),
        ("web/app.tsx", 'import "../prototype/style.css";\n'),
        ("app.js", "const cart = require('./prototype/cart');\n"),
        ("src/app.js", "const cart = await import('prototype/cart');\n"),
        ("src/app.ts", "export * from\n  '../prototype';\n"),
    ],
)
def test_import_from_prototype(repo, name, text):
    put(repo, "prototype/cart.py", "")
    put(repo, name, text)
    assert_finding(repo, name, "prototype")


@pytest.mark.parametrize(
    "name, text",
    [
        ("prototype/app.py", "from prototype import cart\n"),
        (".venv/lib/app.py", "import prototype\n"),
        ("node_modules/x/app.js", "require('../../prototype/cart')\n"),
        ("app.py", "import prototypes\nfrom shop.prototype import x\n# import prototype\n"),
        ("src/app.py", "from .prototype import cart\n"),
        ("web/app.ts", "import a from './prototype/cart';\n// import b from '../prototype/b';\n"),
        ("notes.md", "import prototype\n"),
    ],
)
def test_import_that_stays_out_of_prototype(repo, name, text):
    put(repo, "prototype/cart.py", "")
    put(repo, name, text)
    assert_clean(repo)


def test_import_without_a_prototype_folder(repo):
    put(repo, "app.py", "import prototype\n")
    assert_clean(repo)


@pytest.mark.parametrize(
    "name, text",
    [
        (RECORD, "style = \n"),
        (RECORD, 'style = "engineered"\ngate = "setup"\n'),
        ("quality-profile.toml", "tier = \n"),
        ("scripts/quality/style-gate.tsv", "low-code\tharden\n"),
        ("scripts/quality/style-gate.tsv", None),
        ("AGENTS.md", None),
    ],
)
def test_unreadable_input(repo, name, text):
    """None stands for a folder where the file should be, or the file missing for the gate table."""
    put(repo, RECORD, record("engineered"))
    path = repo / name
    if text is not None:
        put(repo, name, text)
    elif path.exists():
        path.unlink()
    else:
        path.mkdir()
    result = run(repo)
    assert (result.returncode, result.stdout) == (2, "")
    (line,) = result.stderr.splitlines()
    assert Path(name).name in line


# ---- the settings, read through skillery_conf.py ----------------------------------------------------


def test_new_file_alone(repo):
    put(repo, CONF, record("low-code"))
    assert_clean(repo)
    put(repo, CONF, 'tier = "critical"\n' + record("low-code"))
    assert_finding(repo, CONF, "critical")


@pytest.mark.parametrize("old", [RECORD, "quality-profile.toml"])
def test_new_and_old_file_together(repo, old):
    put(repo, CONF, record("low-code"))
    put(repo, old, "")
    result = run(repo)
    assert (result.returncode, result.stdout) == (2, "")
    (line,) = result.stderr.splitlines()
    assert line == f"{old} and {CONF} both exist: run skillery_conf.py move"


def test_lighter_style_with_no_entry(repo):
    put(repo, CONF, 'style = "low-code"\n')
    assert run(repo).stdout == f"{CONF}: gate: a lighter style has no setup entry\n"


def test_agents_file_names_no_style(repo):
    put(repo, CONF, record("low-code"))
    assert_clean(repo)
    put(repo, "AGENTS.md", "# Manual\n")
    assert (
        run(repo).stdout == "AGENTS.md: development style: names none, the record holds low-code\n"
    )


def test_misnamed_settings_file(repo):
    put(repo, "skillery_conf.toml", record("low-code"))
    put(repo, "AGENTS.md", agents_line("low-code"))
    result = run(repo)
    assert (result.returncode, result.stdout) == (
        1,
        "AGENTS.md: development style: names low-code, the record holds engineered\n",
    )


def test_promoted_repository_keeps_its_entries(repo):
    entries = entry("setup", "prototype-first") + entry("promote", "engineered", **PROMOTION)
    put(repo, CONF, entries)
    put(repo, "AGENTS.md", "# Manual\n")
    assert_clean(repo)


def copy_scripts(root: Path, *names: str) -> subprocess.CompletedProcess:
    """Run a copy of the check in `root`, with the named scripts only."""
    for name in names:
        shutil.copy(SCRIPT.parent / name, root / "scripts/quality" / name)
    script = root / "scripts/quality" / SCRIPT.name
    return subprocess.run([sys.executable, str(script), str(root)], capture_output=True, text=True)


def test_reader_not_beside_the_check(repo):
    result = copy_scripts(repo, SCRIPT.name)
    assert (result.returncode, result.stdout, result.stderr) == (
        2,
        "",
        "needs skillery_conf.py beside it\n",
    )


def test_check_leaves_no_bytecode(repo):
    result = copy_scripts(repo, SCRIPT.name, "skillery_conf.py")
    assert result.returncode == 0, result.stderr
    assert not list(repo.rglob("__pycache__"))


# ---- adversarial: odd import lines (INV-3) ----------------------------------------------------------


def test_non_utf8_source_with_a_huge_import_line_is_still_read(repo):
    put(repo, "prototype/cart.py", "")
    huge = "import " + ", ".join(["os"] * 200_000) + ", prototype\n"
    (repo / "app.py").write_bytes(b"# caf\xe9\n" + huge.encode())
    assert_finding(repo, "app.py", "prototype")


# ---- adversarial: malformed records (INV-1, INV-2) --------------------------------------------------


@pytest.mark.parametrize("style", ['["low-code"]', "{ a = 1 }", "7", "2026-01-01", '""'])
def test_non_string_style(repo, style):
    put(repo, RECORD, f"style = {style}\n" + entry("setup", "low-code"))
    assert_finding(repo, RECORD, "unknown")


@pytest.mark.parametrize("key", ["decision", "content_approved_by", "promotion_approved_by"])
@pytest.mark.parametrize("value", ["true", "4", '["Ana"]', '"  "'])
def test_non_string_or_blank_gate_value(repo, key, value):
    others = {name: text for name, text in PROMOTION.items() if name != key}
    promotion = entry("promote", "engineered", **others) + f"{key} = {value}\n"
    put(repo, RECORD, record("engineered", entry("setup", "prototype-first"), promotion))
    result = run(repo)
    assert result.returncode == 1, result.stderr
    (line,) = result.stdout.splitlines()
    assert line.startswith(f"{RECORD}: ")


@pytest.mark.parametrize(
    "content",
    [
        pytest.param(b'style = "low-code" # \xe9\n', id="non-utf8"),
        pytest.param(None, id="symlink-loop"),
    ],
)
def test_hostile_record(repo, content):
    path = repo / RECORD
    if content is None:
        path.symlink_to(RECORD)
    else:
        path.write_bytes(content)
    result = run(repo)
    assert result.returncode == 2, result.stderr[-300:]
    (line,) = result.stderr.splitlines()
    assert RECORD in line
