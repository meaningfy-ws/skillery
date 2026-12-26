"""Text on the bundle pages that must follow the files it comes from."""

import re
from pathlib import Path

import pytest
import yaml

from tools import skill_inventory

ROOT = Path(__file__).resolve().parents[1]


def _text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def _sales(name: str) -> str:
    folder = "references" if name == "configuration.md" else "assets"
    return f"{skill_inventory.SALES_SKILL}/{folder}/{name}"


SOURCES = ("configuration.md", "sales-config.example.yaml", "offer-catalogue.example.md")


@pytest.mark.parametrize(
    "source,drop",
    [
        ("sales-config.example.yaml", "offer_catalogue:"),
        ("sales-config.example.yaml", "# sales-config.yaml"),
        ("configuration.md", "| `owner`"),
        ("offer-catalogue.example.md", "# Offer catalogue"),
    ],
)
def test_a_line_removed_from_a_sales_source_changes_the_generated_blocks(tmp_path, source, drop):
    for name in SOURCES:
        (tmp_path / _sales(name)).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / _sales(name)).write_text(_text(_sales(name)), encoding="utf-8")
    before = skill_inventory.render_sales_setup(tmp_path)
    lines = _text(_sales(source)).splitlines(keepends=True)
    (tmp_path / _sales(source)).write_text(
        "".join(x for x in lines if not x.startswith(drop)), encoding="utf-8"
    )
    assert skill_inventory.render_sales_setup(tmp_path) != before


def test_sales_setup_blocks_hold_the_halt_rule_every_key_and_both_files():
    blocks = skill_inventory.render_sales_setup(ROOT)
    assert "`+HALT: configuration <key> missing+`" in blocks["sales-config"]
    keys = [
        x.split("|")[1].strip().strip("`")
        for x in _text(_sales("configuration.md")).splitlines()
        if x.startswith("| `")
    ]
    rows = [
        x.strip("|+` ")
        for x in blocks["sales-config"].splitlines()
        if x.startswith("| `") and " " not in x[2:]
    ]
    assert rows == keys
    assert (
        f"[,yaml]\n----\n{_text(_sales('sales-config.example.yaml'))}----\n"
        in blocks["sales-config"]
    )
    assert (
        blocks["offer-catalogue"]
        == f"[,markdown]\n----\n{_text(_sales('offer-catalogue.example.md'))}----\n"
    )
    assert "references/" not in blocks["sales-config"]


def test_the_openspec_register_and_install_commands_name_the_pinned_version():
    pin = _text("openspec/openspec-version.txt").strip()
    entry = next(d for d in yaml.safe_load(_text("dependencies.yaml")) if d["name"] == "OpenSpec")
    assert entry["pin"] == pin
    pages = (_page(f"meaningfy-{b}") for b in ("building", "devops", "navigator"))
    for path in ("dependencies.yaml", *pages):
        found = re.findall(r"npm i -g @fission-ai/openspec(\S*?)[`+\n]", _text(path))
        assert found, path
        assert set(found) == {f"@{pin}"}, path


def _page(bundle: str) -> str:
    return f"{skill_inventory.BUNDLES_DIR}/{bundle}/index.adoc"


def _block(bundle: str, key: str) -> str:
    return _text(_page(bundle)).split(f"// GENERATED:bundle:{key}\n")[1].split("// /GENERATED")[0]


BUNDLES = [b["name"] for b in yaml.safe_load(_text("bundles.yaml"))["bundles"]]


@pytest.mark.parametrize("bundle", BUNDLES)
def test_every_bundle_page_links_the_glossary_and_verifies_after_its_last_command(bundle):
    assert "xref:bundles/glossary.adoc[" in _block(bundle, "summary")
    assert (
        _block(bundle, "verify")
        .rstrip()
        .endswith("setup.adoc#step-6-verify[`setup.adoc`, Step 6].")
    )
    after = _text(_page(bundle)).split("// GENERATED:bundle:verify\n")[1]
    assert not re.search(r"^\[,bash\]|npm i -g |^/plugin ", after, re.MULTILINE)


def test_a_bundle_page_lists_the_external_skills_of_the_bundles_it_needs():
    install = _block("meaningfy-building", "install")
    for entry in yaml.safe_load(_text("dependencies.yaml")):
        if entry.get("bundle") in (
            "meaningfy-core",
            "meaningfy-architecture",
            "meaningfy-building",
        ):
            assert entry["claude_install"].strip("`") in install, entry["name"]
    assert "Node 22.20" in install


def test_the_architecture_install_says_decision_records_need_the_building_bundle():
    assert "meaningfy-building" in _block("meaningfy-architecture", "install")


def test_every_glossary_entry_links_its_source_and_the_readme_links_the_glossary():
    glossary = f"{skill_inventory.PAGES_DIR}/bundles/glossary.adoc"
    rows = [x for x in re.split(r"\n\n+", _text(glossary)) if x.startswith("| *")]
    assert rows
    assert all(re.search(r"(?:link:|xref:|https?://)\S*\[", x) for x in rows)
    assert f"]({glossary})" in _text("README.md")
