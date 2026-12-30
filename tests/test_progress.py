"""The status block of development-style's progress.py (D-10, INV-1)."""

import importlib.util
import itertools
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

SKILL = Path(__file__).resolve().parent.parent / "skills" / "development-style"
SCRIPT = SKILL / "scripts" / "progress.py"
HEADINGS = ["**Where you are**", "**Done**", "**Next**", "**Options**"]


def _load():
    spec = importlib.util.spec_from_file_location("progress", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _parts(block: str) -> dict[str, str]:
    """The block's text by heading; fails unless the four headings appear once, in order."""
    assert re.findall(r"^\*\*.+\*\*$", block, re.MULTILINE) == HEADINGS
    bodies = re.split(r"^\*\*.+\*\*$", block, flags=re.MULTILINE)[1:]
    return {
        heading.strip("*"): body.strip() for heading, body in zip(HEADINGS, bodies, strict=False)
    }


def _repo(root: Path, style: str | None, progress: str | None = None) -> Path:
    if style:
        (root / "development-style.toml").write_text(f'style = "{style}"\n', "utf-8")
    if progress is not None:
        (root / "development-progress.toml").write_text(progress, "utf-8")
    return root


def _show(capsys, root: Path, *args: str) -> tuple[int, str, str]:
    code = _load().main(["--root", str(root), *(args or ("show",))])
    out, err = capsys.readouterr()
    return code, out, err


def test_status_complete_property() -> None:  # INV-1
    progress = _load()
    data = progress.load_data(SKILL / "assets")
    every = [phase for phase in data.phases]
    for style, path in data.paths.items():
        in_path = [phase for phase in every if phase.split("/")[0] in path]
        skip_sets = [
            set(chosen)
            for size in range(len(in_path) + 1)
            for chosen in itertools.combinations(in_path, size)
        ]
        # None is the missing progress file; a phase outside the path is a stale one.
        for current, skipped in itertools.product([None, *every], skip_sets):
            parts = _parts(progress.status(data, style, current, skipped))
            assert all(parts.values()), (style, current, skipped, parts)


def test_after_the_model_the_low_code_next_step_is_platform_setup(tmp_path, capsys) -> None:
    root = _repo(tmp_path, "low-code", 'phase = "discovery/3"\nnot_applicable = []\n')
    code, out, _ = _show(capsys, root)
    parts = _parts(out)
    assert code == 0
    assert "low-code" in parts["Where you are"]
    assert "model and examples (discovery/3), 4 of 9" in parts["Where you are"]
    assert "(platform/1)" in parts["Next"]
    assert "story" in parts["Done"]


@pytest.mark.parametrize("phase", ["discovery/4", "discovery/5"])
def test_a_phase_done_inside_the_build_is_never_next_and_reads_as_the_build(
    tmp_path, capsys, phase
) -> None:
    root = _repo(tmp_path, "low-code", f'phase = "{phase}"\n')
    _, out, _ = _show(capsys, root)
    parts = _parts(out)
    assert "(platform/2)" in parts["Where you are"]
    assert "is done inside this phase" in parts["Where you are"]
    assert "(platform/3)" in parts["Next"]


def test_no_progress_file_is_the_first_phase(tmp_path, capsys) -> None:
    code, out, _ = _show(capsys, _repo(tmp_path, "low-code"))
    parts = _parts(out)
    assert code == 0
    assert "(setup/1), 1 of 9" in parts["Where you are"]
    assert parts["Done"] == "nothing yet"
    assert "go back" not in parts["Options"]


def test_no_style_file_reads_as_engineered_and_the_last_phase_has_no_gate(tmp_path, capsys) -> None:
    root = _repo(tmp_path, None, 'phase = "engineered/4"\n')
    parts = _parts(_show(capsys, root)[1])
    assert "engineered" in parts["Where you are"]
    assert "last phase" in parts["Next"]


def test_reassessment_offers_the_gate_outcomes(tmp_path, capsys) -> None:
    root = _repo(tmp_path, "low-code", 'phase = "reassessment/1"\n')
    parts = _parts(_show(capsys, root)[1])
    assert "gate" in parts["Next"]
    for outcome in ("harden", "hand-over", "carry-on"):
        assert outcome in parts["Options"]


def test_a_phase_left_behind_by_a_gate_is_said_and_the_path_resumes(tmp_path, capsys) -> None:
    root = _repo(tmp_path, "engineered", 'phase = "fate/1"\n')
    code, out, _ = _show(capsys, root)
    parts = _parts(out)
    assert code == 0
    assert "fate/1 is not in the engineered path" in parts["Where you are"]
    assert "(engineered/1)" in parts["Where you are"]
    assert "project setup" in parts["Done"]


def test_a_planned_phase_says_so_and_offers_no_continue(tmp_path, capsys) -> None:
    assets = tmp_path / "skill" / "assets"
    shutil.copytree(SKILL / "assets", assets)
    phases = assets / "phases.tsv"
    rows = phases.read_text("utf-8").splitlines()
    rows = [
        "platform\t2\tbuild\tplanned" if row.startswith("platform\t2\t") else row for row in rows
    ]
    phases.write_text("\n".join(rows) + "\n", "utf-8")
    progress = _load()
    block = progress.status(progress.load_data(assets), "low-code", "platform/2", set())
    parts = _parts(block)
    assert "no skill owns this phase" in parts["Where you are"].lower()
    assert "continue" not in parts["Options"]
    assert "go back" in parts["Options"]
    assert "stop here" in parts["Options"]


def test_set_writes_the_file_and_keeps_earlier_skips(tmp_path, capsys) -> None:
    root = _repo(tmp_path, "low-code")
    assert _show(capsys, root, "set", "discovery/1", "--skip", "discovery/5")[0] == 0
    assert _show(capsys, root, "set", "platform/1", "--skip", "platform/3")[0] == 0
    assert (root / "development-progress.toml").read_text("utf-8") == (
        'phase = "platform/1"\nnot_applicable = ["discovery/5", "platform/3"]\n'
    )
    _, out, _ = _show(capsys, root)
    # setup, three of discovery, three of platform, reassessment: 8, platform setup 5th
    assert "(platform/1), 5 of 8" in out


@pytest.mark.parametrize(
    ("style", "progress", "named"),
    [
        ("low-code", 'phase = "platform/9"\n', "development-progress.toml line 1"),
        (
            "low-code",
            'phase = "setup/1"\nnot_applicable = ["x/1"]\n',
            "development-progress.toml line 2",
        ),
        (
            "low-code",
            'phase = "setup/1"\nnot_applicable = "x"\n',
            "development-progress.toml line 2",
        ),
        ("low-code", "not_applicable = []\n", "development-progress.toml"),
        ("low-code", 'phase = "setup/1"\nbroken\n', "line 2"),
        ("waterfall", None, "development-style.toml line 1"),
    ],
)
def test_an_unknown_phase_or_unreadable_file_exits_2_naming_the_line(
    tmp_path, capsys, style, progress, named
) -> None:
    code, out, err = _show(capsys, _repo(tmp_path, style, progress))
    assert code == 2
    assert out == ""
    assert named in err
    assert len(err.strip().splitlines()) == 1


@pytest.mark.parametrize(
    ("name", "text", "style"),
    [
        ("skillery-conf.toml", 'style = "low-code"\n', "low-code"),
        ("development-style.toml", 'style = "low-code"\n', "low-code"),
        ("skillery-conf.toml", 'tier = "standard"\n', "engineered"),
    ],
)
def test_show_reads_the_style_from_either_generation(tmp_path, capsys, name, text, style) -> None:
    (tmp_path / name).write_text(text, "utf-8")
    code, out, _ = _show(capsys, tmp_path)
    assert code == 0
    assert f"{style} style" in _parts(out)["Where you are"]


def test_both_generations_together_are_one_error_line(tmp_path, capsys) -> None:
    root = _repo(tmp_path, "low-code")
    (root / "skillery-conf.toml").write_text('style = "low-code"\n', "utf-8")
    code, out, err = _show(capsys, root)
    assert (code, out) == (2, "")
    assert "development-style.toml and skillery-conf.toml both exist" in err
    assert len(err.strip().splitlines()) == 1


def _installed(root: Path, *skills: str) -> subprocess.CompletedProcess:
    """`show` run from a copy of the skills, as installed."""
    for skill in skills:
        ignore = shutil.ignore_patterns("__pycache__")
        shutil.copytree(SKILL.parent / skill, root / "skills" / skill, ignore=ignore)
    script = root / "skills" / "development-style" / "scripts" / "progress.py"
    # -E: an inherited PYTHONDONTWRITEBYTECODE must not hide a written cache.
    command = [sys.executable, "-E", str(script), "--root", str(root), "show"]
    return subprocess.run(command, capture_output=True, text=True)


def test_a_missing_reader_is_one_error_line(tmp_path) -> None:
    done = _installed(tmp_path, "development-style")
    assert (done.returncode, done.stdout) == (2, "")
    assert "reinstall meaningfy-building" in done.stderr
    assert len(done.stderr.strip().splitlines()) == 1


def test_loading_the_reader_writes_nothing_into_the_installed_skill(tmp_path) -> None:
    done = _installed(tmp_path, "development-style", "project-setup")
    assert done.returncode == 0, done.stderr
    assert not list(tmp_path.rglob("__pycache__"))


@pytest.mark.parametrize("args", [("set", "platform/9"), ("set", "setup/1", "--skip", "x/1")])
def test_set_refuses_an_unknown_phase_and_writes_nothing(tmp_path, capsys, args) -> None:
    code, _, err = _show(capsys, _repo(tmp_path, "low-code"), *args)
    assert code == 2
    assert "unknown phase" in err
    assert not (tmp_path / "development-progress.toml").exists()
