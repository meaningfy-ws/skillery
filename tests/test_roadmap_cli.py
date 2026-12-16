"""The roadmap command line: any repo, one chosen page, one chosen file, links that still resolve.

`skillery-roadmap` is the installed face of `python -m tools.roadmap`; both call `cli.run`.
"""

import importlib
import importlib.util
import json
import sys
import tomllib
from pathlib import Path

import pytest

from tests.test_roadmap import _change, _doc, _epic, _write_yaml
from tests.test_roadmap_page import _TASKS
from tools.roadmap import cli, derive as roadmap

REPO = Path(__file__).resolve().parents[1]


def _source(tmp_path):
    """A repo with the roadmap file and one open change, and no generated page."""
    _change(tmp_path, "alpha", tasks=_TASKS)
    _write_yaml(tmp_path, _doc(_epic("alpha"), _epic("cand", ["alpha"])))
    return tmp_path


def test_default_writes_both_pages_of_the_given_repo(tmp_path):
    repo = _source(tmp_path)
    assert cli.run(["--repo", str(repo)]) == 0
    assert (repo / roadmap.PAGE).is_file() and (repo / roadmap.HTML_PAGE).is_file()


def test_the_repo_defaults_to_the_current_directory(tmp_path, monkeypatch):
    repo = _source(tmp_path)
    monkeypatch.chdir(repo)
    assert cli.run([]) == 0
    assert (repo / roadmap.HTML_PAGE).is_file()


def test_format_html_writes_only_the_html_page(tmp_path):
    repo = _source(tmp_path)
    assert cli.run(["--repo", str(repo), "--format", "html"]) == 0
    assert (repo / roadmap.HTML_PAGE).is_file() and not (repo / roadmap.PAGE).exists()


def test_out_writes_one_file_and_nothing_else(tmp_path):
    repo = _source(tmp_path / "repo")
    out = tmp_path / "site" / "roadmap.html"
    assert cli.run(["--repo", str(repo), "--format", "html", "--out", str(out)]) == 0
    assert out.is_file()
    assert not (repo / "docs").exists()


def test_out_needs_one_format(tmp_path):
    repo = _source(tmp_path)
    with pytest.raises(SystemExit) as stop:
        cli.run(["--repo", str(repo), "--out", str(tmp_path / "x.html")])
    assert stop.value.code == 2


def test_links_are_rebased_to_the_folder_of_the_output(tmp_path):
    repo = _source(tmp_path / "repo")
    out = repo / "site" / "roadmap.html"
    cli.run(["--repo", str(repo), "--format", "html", "--out", str(out)])
    assert 'href="../openspec/changes/alpha/proposal.md"' in out.read_text(encoding="utf-8")


def test_the_default_location_keeps_the_links_of_the_committed_page(tmp_path):
    repo = _source(tmp_path)
    cli.run(["--repo", str(repo), "--format", "md"])
    assert "](../../openspec/changes/alpha/proposal.md)" in (repo / roadmap.PAGE).read_text(encoding="utf-8")


def test_base_url_makes_the_links_absolute(tmp_path):
    repo = _source(tmp_path / "repo")
    out = tmp_path / "roadmap.html"
    base = "https://github.com/o/r/blob/main/"
    cli.run(["--repo", str(repo), "--format", "html", "--out", str(out), "--base-url", base])
    page = out.read_text(encoding="utf-8")
    assert f'href="{base}openspec/changes/alpha/proposal.md"' in page
    assert 'href="../' not in page


def test_a_base_url_without_a_slash_gets_one(tmp_path):
    repo = _source(tmp_path / "repo")
    out = tmp_path / "roadmap.md"
    cli.run(["--repo", str(repo), "--format", "md", "--out", str(out), "--base-url", "https://x.test/blob/main"])
    assert "](https://x.test/blob/main/openspec/changes/alpha/proposal.md)" in out.read_text(encoding="utf-8")


def test_an_output_outside_the_repo_still_links_to_it(tmp_path):
    repo = _source(tmp_path / "work" / "repo")
    out = tmp_path / "site" / "roadmap.html"
    cli.run(["--repo", str(repo), "--format", "html", "--out", str(out)])
    assert 'href="../work/repo/openspec/changes/alpha/proposal.md"' in out.read_text(encoding="utf-8")


@pytest.mark.parametrize("formats, out", [(("md", "html"), True), ((), False), (("pdf",), False)])
def test_main_refuses_formats_it_cannot_write(tmp_path, formats, out):
    repo = _source(tmp_path)
    with pytest.raises(ValueError):
        roadmap.main(repo, formats, tmp_path / "x" if out else None)
    assert not (repo / "docs").exists()


def test_the_package_works_under_its_installed_name(tmp_path):
    """No absolute `tools.` import may creep back: the wheel installs the folder as `skillery_roadmap`."""
    folder = REPO / "tools" / "roadmap"
    spec = importlib.util.spec_from_file_location(
        "skillery_roadmap", folder / "__init__.py", submodule_search_locations=[str(folder)]
    )
    package = importlib.util.module_from_spec(spec)
    sys.modules["skillery_roadmap"] = package
    try:
        spec.loader.exec_module(package)
        installed = importlib.import_module("skillery_roadmap.cli")
        repo = _source(tmp_path)
        assert installed.run(["--repo", str(repo), "--format", "html"]) == 0
        assert (repo / roadmap.HTML_PAGE).is_file()
    finally:
        for name in [n for n in sys.modules if n == "skillery_roadmap" or n.startswith("skillery_roadmap.")]:
            del sys.modules[name]


def test_a_source_error_exits_1_and_writes_nothing(tmp_path):
    out = tmp_path / "roadmap.html"
    assert cli.run(["--repo", str(tmp_path), "--format", "html", "--out", str(out)]) == 1
    assert not out.exists()


def test_the_package_declares_the_command_and_ships_its_assets():
    meta = tomllib.loads((REPO / "pyproject.toml").read_text(encoding="utf-8"))
    assert meta["project"]["scripts"]["skillery-roadmap"].endswith(":main")
    package = REPO / "tools" / "roadmap"
    for asset in ("page.css", "page.js"):
        assert (package / asset).is_file(), asset
    assert meta["tool"]["setuptools"]["package-dir"]["skillery_roadmap.schemas"] == "openspec/schemas"
    assert roadmap.SCHEMA_PATH == REPO / "openspec" / "schemas" / "roadmap-schema.yaml" and roadmap.SCHEMA_PATH.is_file()


def test_no_symlink_leaves_the_bundles_folder():
    """CI refuses a git symlink outside bundles/ (a Windows checkout cannot follow it)."""
    assert not (REPO / "tools" / "roadmap" / "roadmap-schema.yaml").is_symlink()


# ---------- `next` (roadmap-lead D-3) ----------

_GATE_PASS = "- run 1, 2026-01-01: 9.5/10 pass\n"


def _queue_repo(tmp_path):
    """One gated EPIC with no dependency: the queue holds one `ready` item."""
    _change(tmp_path, "alpha", design=True, tasks="## 1. S\n\n- [ ] 1.1 a\n", gate=_GATE_PASS)
    _write_yaml(tmp_path, _doc(_epic("alpha")))
    return tmp_path


def test_next_prints_one_line_per_item(tmp_path, capsys):
    assert cli.run(["next", "--repo", str(_queue_repo(tmp_path))]) == 0
    assert capsys.readouterr().out == "alpha 1 1.1 ready\n"


def test_next_json_prints_startable_and_delivering(tmp_path, capsys):
    assert cli.run(["next", "--json", "--repo", str(_queue_repo(tmp_path))]) == 0
    got = json.loads(capsys.readouterr().out)
    assert got == {"startable": [{"id": "alpha", "stage": 1, "task": "1.1", "kind": "ready"}], "delivering": []}


def test_next_without_items_exits_0_and_prints_nothing(tmp_path, capsys):
    _change(tmp_path, "alpha", tasks="## 1. S\n\n- [ ] 1.1 a\n")
    _write_yaml(tmp_path, _doc(_epic("alpha")))
    assert cli.run(["next", "--repo", str(tmp_path)]) == 0
    assert capsys.readouterr().out == ""


def test_next_defaults_to_the_current_directory(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(_queue_repo(tmp_path))
    assert cli.run(["next"]) == 0
    assert "alpha" in capsys.readouterr().out


def test_next_source_error_exits_1_and_prints_nothing_on_stdout(tmp_path, capsys):
    assert cli.run(["next", "--repo", str(tmp_path)]) == 1
    assert capsys.readouterr().out == ""


def test_next_bad_call_exits_2():
    with pytest.raises(SystemExit) as stop:
        cli.run(["next", "--format", "md"])
    assert stop.value.code == 2


def test_next_writes_nothing(tmp_path):
    repo = _queue_repo(tmp_path)
    before = sorted(p for p in repo.rglob("*") if p.is_file())
    cli.run(["next", "--repo", str(repo)])
    assert sorted(p for p in repo.rglob("*") if p.is_file()) == before
