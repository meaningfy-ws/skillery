"""tools.bundle_gen — the one renderer of bundles.yaml (single-source-distribution D2–D6).

TC ids refer to design.md "Test case specifications".
"""

import json
import os
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

from tools.bundle_gen import gen

REPO = Path(__file__).resolve().parents[1]


def _doc(**over):
    doc = {
        "name": "mkt",
        "owner": {"name": "Meaningfy", "email": "info@meaningfy.ws"},
        "description": "Catalogue",
        "bundles": [
            {
                "name": "b-one",
                "description": "First — café",
                "audience": "all",
                "skills": ["s1"],
                "agents": ["ag"],
            },
            {
                "name": "b-two",
                "description": "Second",
                "audience": "business",
                "skills": ["s2"],
                "agents": [],
            },
        ],
    }
    doc.update(over)
    return doc


def _repo(tmp_path: Path, doc: dict | None = None, version: str = "1.2.3") -> Path:
    (tmp_path / "VERSION").write_text(version + "\n", encoding="utf-8")
    (tmp_path / "bundles.yaml").write_text(
        yaml.safe_dump(doc or _doc(), sort_keys=False, allow_unicode=True), encoding="utf-8"
    )
    for s in ("s1", "s2"):
        (tmp_path / "skills" / s).mkdir(parents=True)
        (tmp_path / "skills" / s / "SKILL.md").write_text(
            f"---\nname: {s}\ndescription: x\n---\n", encoding="utf-8"
        )
    (tmp_path / "agents").mkdir()
    (tmp_path / "agents" / "ag.md").write_text(
        "---\nname: ag\ndescription: Agent\nmodel: opus\ncolor: blue\ntools: [Read]\n---\nBody\n",
        encoding="utf-8",
    )
    (tmp_path / "package.json").write_text(
        json.dumps({"name": "p", "version": "0.0.0"}) + "\n", encoding="utf-8"
    )
    return tmp_path


# ---------------------------------------------------------------- render
def test_tc01_marketplace_entries(tmp_path):
    market, _ = gen.render(_repo(tmp_path))
    data = json.loads(market)
    assert list(data) == ["name", "owner", "metadata", "plugins"]
    assert data["metadata"] == {"description": "Catalogue", "version": "1.2.3"}
    assert data["plugins"] == [
        # VERSION lives in each bundle's plugin.json (it wins over the entry; both would warn)
        {"name": "b-one", "description": "First — café", "source": "./bundles/b-one"},
        {"name": "b-two", "description": "Second", "source": "./bundles/b-two"},
    ]
    assert "café".encode() in market  # ensure_ascii=False
    assert market.endswith(b"}\n")


def test_tc02_links(tmp_path):
    _, links = gen.render(_repo(tmp_path))
    assert links == {
        "bundles/b-one/skills/s1": "../../../skills/s1",
        "bundles/b-one/agents/ag.md": "../../../agents/ag.md",
        "bundles/b-two/skills/s2": "../../../skills/s2",
    }


def test_plugin_manifests(tmp_path):
    # fix-desktop-marketplace-install: claude.ai's sync needs a plugin.json in every bundle.
    manifests = gen.plugin_manifests(_repo(tmp_path))
    assert set(manifests) == {
        "bundles/b-one/.claude-plugin/plugin.json",
        "bundles/b-two/.claude-plugin/plugin.json",
    }
    assert json.loads(manifests["bundles/b-one/.claude-plugin/plugin.json"]) == {
        "name": "b-one",
        "version": "1.2.3",
        "description": "First — café",
        "author": {"name": "Meaningfy"},
    }


def _bundle(name: str, **over) -> dict:
    return {
        "name": name,
        "description": name,
        "audience": "technical",
        "skills": [],
        "agents": [],
        **over,
    }


def _deps(tmp_path: Path, bundles: list[dict]) -> dict:
    """bundle name -> its manifest `dependencies` (None when the key is absent)."""
    repo = _repo(tmp_path, _doc(bundles=bundles))
    return {
        b["name"]: json.loads(
            gen.plugin_manifests(repo)[f"bundles/{b['name']}/.claude-plugin/plugin.json"]
        ).get("dependencies")
        for b in bundles
    }


CORE = "meaningfy-core"


# INV-6 (workflow-contract D-15): non-core manifests list core, then `requires` in order.
def test_dependencies_core_bundle_has_no_key(tmp_path):
    # holds: core has none (breaks: a core manifest with the key)
    assert _deps(tmp_path, [_bundle(CORE), _bundle("b-x", requires=[CORE])])[CORE] is None


def test_dependencies_create_bundle_with_core_only(tmp_path):
    deps = _deps(tmp_path, [_bundle(CORE), _bundle("b-new")])
    assert deps["b-new"] == [f"{CORE}@mkt"]


def test_dependencies_update_core_then_requires_in_order(tmp_path):
    deps = _deps(
        tmp_path,
        [_bundle(CORE), _bundle("b-a"), _bundle("b-b"), _bundle("b-x", requires=["b-b", "b-a"])],
    )
    assert deps["b-x"] == [f"{CORE}@mkt", "b-b@mkt", "b-a@mkt"]


def test_dependencies_replace_unknown_requires_name_skipped(tmp_path):
    deps = _deps(
        tmp_path, [_bundle(CORE), _bundle("b-a"), _bundle("b-x", requires=["gone", "b-a"])]
    )
    assert deps["b-x"] == [f"{CORE}@mkt", "b-a@mkt"]


def test_dependencies_delete_requires_emptied_leaves_core_only(tmp_path):
    deps = _deps(tmp_path, [_bundle(CORE), _bundle("b-x", requires=[])])
    assert deps["b-x"] == [f"{CORE}@mkt"]


def test_dependencies_without_core_bundle_in_tree(tmp_path):
    deps = _deps(tmp_path, [_bundle("b-a"), _bundle("b-x", requires=["b-a"]), _bundle("b-y")])
    assert deps == {"b-a": None, "b-x": ["b-a@mkt"], "b-y": None}


def test_dependencies_core_in_requires_not_written_twice(tmp_path):
    deps = _deps(tmp_path, [_bundle(CORE), _bundle("b-a"), _bundle("b-x", requires=[CORE, "b-a"])])
    assert deps["b-x"] == [f"{CORE}@mkt", "b-a@mkt"]


def test_dependencies_key_follows_author_before_hooks(tmp_path):
    repo = _repo(tmp_path, _doc(bundles=[_bundle(CORE), _bundle("b-x")]))
    manifest = json.loads(gen.plugin_manifests(repo)["bundles/b-x/.claude-plugin/plugin.json"])
    assert list(manifest) == ["name", "version", "description", "author", "dependencies"]


def test_dependencies_devops_needs_no_consulting_on_the_repository():
    # architecture-as-docs DEC-2: the one skill devops used now ships in core
    manifests = gen.plugin_manifests(REPO)
    devops = json.loads(manifests["bundles/meaningfy-devops/.claude-plugin/plugin.json"])
    assert not [d for d in devops["dependencies"] if d.startswith("meaningfy-consulting@")]
    core = next(b for b in gen.load(REPO)["bundles"] if b["name"] == CORE)
    assert "executive-communication" in core["skills"]


def test_dependencies_bulk_gate_errors_empty_on_the_repository():
    # bulk: after `make bundles` the committed manifests equal the rendering
    assert gen.gate_errors(REPO) == []


def test_dependencies_internal_stale_manifest_caught(tmp_path):
    repo = _repo(tmp_path, _doc(bundles=[_bundle(CORE), _bundle("b-x")]))
    gen.write(repo)
    path = repo / "bundles/b-x/.claude-plugin/plugin.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    del manifest["dependencies"]  # a hand edit
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    assert any(
        "bundles/b-x/.claude-plugin/plugin.json is stale" in e for e in gen.gate_errors(repo)
    )


def _snapshot(repo: Path) -> dict:
    out = {p: (repo / p).read_bytes() for p in (gen.MARKETPLACE, gen.PACKAGE_JSON)}
    for dirpath, dirnames, filenames in os.walk(repo / "bundles"):
        for n in dirnames + filenames:
            p = Path(dirpath) / n
            rel = p.relative_to(repo).as_posix()
            if p.is_symlink():
                out[rel] = os.readlink(p)
            elif p.is_file():
                out[rel] = p.read_bytes()
    return out


def test_tc03_write_is_deterministic(tmp_path):
    repo = _repo(tmp_path)
    assert not (repo / "bundles").exists()
    gen.write(repo)
    first = _snapshot(repo)
    gen.write(repo)
    assert _snapshot(repo) == first
    assert gen.gate_errors(repo) == []
    assert json.loads((repo / "package.json").read_text())["version"] == "1.2.3"


def test_tc04_stale_marketplace(tmp_path):
    repo = _repo(tmp_path)
    gen.write(repo)
    doc = _doc()
    doc["bundles"][1]["description"] = "Changed"
    (repo / "bundles.yaml").write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")
    assert any("marketplace.json is stale" in e for e in gen.gate_errors(repo))


def test_tc05_link_gate(tmp_path):
    repo = _repo(tmp_path)
    gen.write(repo)
    assert os.readlink(repo / "bundles/b-two/skills/s2") == "../../../skills/s2"
    (repo / "bundles/b-one/agents/ag.md").unlink()  # missing
    link = repo / "bundles/b-two/skills/s2"
    link.unlink()
    shutil.copytree(repo / "skills/s2", link)  # copy instead of symlink
    (repo / "bundles/b-one/stray.txt").write_text("x")  # orphan
    s1 = repo / "bundles/b-one/skills/s1"
    s1.unlink()
    s1.symlink_to("../../../skills/s2")  # wrong target
    (repo / "bundles/b-one/.claude-plugin/plugin.json").write_text("{}")  # hand edit
    errs = gen.gate_errors(repo)
    assert any(e.startswith("missing link") and "b-one/agents/ag.md" in e for e in errs)
    assert any(e.startswith("copy, not a symlink") and "b-two/skills/s2" in e for e in errs)
    assert any(e.startswith("orphan") and "stray.txt" in e for e in errs)
    assert any(e.startswith("wrong link target") and "b-one/skills/s1" in e for e in errs)
    assert any("b-one/.claude-plugin/plugin.json is stale" in e for e in errs)
    assert len(errs) == 5  # a copied dir's contents are not reported again as orphans


def test_tc06_version_sync_package(tmp_path):
    repo = _repo(tmp_path)
    gen.write(repo)
    (repo / "package.json").write_text(json.dumps({"name": "p", "version": "0.0.1"}) + "\n")
    errs = gen.gate_errors(repo)
    assert any("package.json" in e and "VERSION" in e for e in errs)


def test_unknown_model_alias_fails_the_bundle_gate_and_the_render(tmp_path):
    # D-2: render() still calls agent_frontmatter for every bundled agent, so an unknown alias
    # fails `make bundles` (write) and the gate, with no catalogue to carry the check.
    repo = _repo(tmp_path)
    p = repo / "agents" / "ag.md"
    p.write_text(p.read_text().replace("model: opus", "model: gpt"), encoding="utf-8")
    assert gen.gate_errors(repo) == ["agent 'ag': unknown model alias 'gpt'"]
    with pytest.raises(ValueError, match="unknown model alias 'gpt'"):
        gen.write(repo)


def test_vocabularies_are_two_constants():
    assert gen.MODEL_ALIASES == ("fable", "opus", "sonnet", "haiku")
    assert gen.AGENT_TYPES == ("delegated", "lead", "scheduled")


# ------------------------------------------------------------------ load
@pytest.mark.parametrize(
    "mutate, needle",
    [
        (lambda d: d["bundles"][0].update(provides=["x"]), "provides"),
        (lambda d: d["bundles"][0].update(requires=["Not_Kebab"]), "Not_Kebab"),
        (lambda d: d["bundles"][0].pop("description"), "description"),
        (lambda d: d["bundles"][1].update(name="b-one"), "duplicate"),
        (lambda d: d["bundles"][1].pop("agents"), "agents"),
        (lambda d: d["bundles"][1].update(name="B-Two"), "B-Two"),
        (lambda d: d.update(extra=1), "extra"),
        (lambda d: d["bundles"][0]["skills"].append("../../../../escape-me"), "escape-me"),
        (lambda d: d["bundles"][0]["agents"].append("Bad_Agent"), "Bad_Agent"),
        (lambda d: d["bundles"][0].pop("audience"), "audience"),
        (lambda d: d["bundles"][0].update(audience="operations"), "audience 'operations'"),
        (lambda d: d["bundles"][0].update(description="x" * 501), "501 characters.*500"),
    ],
)
def test_tc07_load_rejects(tmp_path, mutate, needle):
    doc = _doc()
    mutate(doc)
    repo = _repo(tmp_path, doc)
    with pytest.raises(ValueError, match=needle) as exc:
        gen.load(repo)
    if needle != "extra":
        assert "bundle" in str(exc.value)


def test_load_accepts_a_description_at_the_marketplace_limit(tmp_path):
    doc = _doc()
    doc["bundles"][0]["description"] = "x" * 500
    assert gen.load(_repo(tmp_path, doc)) == doc


def test_tc07b_load_shape(tmp_path):
    assert gen.load(_repo(tmp_path)) == _doc()


def test_requires_is_optional_and_kept(tmp_path):
    doc = _doc()
    doc["bundles"][1]["requires"] = [doc["bundles"][0]["name"]]
    assert gen.load(_repo(tmp_path, doc))["bundles"][1]["requires"] == [doc["bundles"][0]["name"]]


def test_load_bad_yaml_raises_value_error(tmp_path):
    repo = _repo(tmp_path)
    (repo / "bundles.yaml").write_text("bundles: [\n", encoding="utf-8")
    with pytest.raises(ValueError, match="bundles.yaml"):
        gen.load(repo)


def test_gate_reports_load_error_instead_of_raising(tmp_path):
    doc = _doc()
    doc["bundles"][0]["provides"] = []
    assert any("provides" in e for e in gen.gate_errors(_repo(tmp_path, doc)))


# ------------------------------------------------------- agent_frontmatter
def test_tc23_agent_invalid_yaml(tmp_path):
    repo = _repo(tmp_path)
    (repo / "agents" / "ag.md").write_text("---\nname: ag\ndescription: a: b\n---\nB\n")
    with pytest.raises(ValueError, match="agent 'ag': frontmatter is not valid YAML"):
        gen.agent_frontmatter(repo, "ag")


def test_tc23_agent_unknown_model(tmp_path):
    repo = _repo(tmp_path)
    (repo / "agents" / "ag.md").write_text("---\nname: ag\nmodel: zzz\n---\nB\n")
    with pytest.raises(ValueError, match="agent 'ag': unknown model alias 'zzz'"):
        gen.agent_frontmatter(repo, "ag")


def test_tc23_folded_description_parses(tmp_path):
    repo = _repo(tmp_path)
    (repo / "agents" / "ag.md").write_text(
        "---\nname: ag\ndescription: >\n  a: b\n  c\n---\nBody\n"
    )
    fm, body = gen.agent_frontmatter(repo, "ag")
    assert fm["description"].strip() == "a: b c"
    assert body == "Body\n"


# ------------------------------------------------------------- live repo
def test_tc22_live_repo_renderings_in_sync():
    assert gen.gate_errors(REPO) == []


def test_link_gate_flags_a_missing_bundles_tree(tmp_path):
    # bundles/ is committed: a checkout without it is stale.
    repo = _repo(tmp_path)
    gen.write(repo)
    shutil.rmtree(repo / "bundles")
    assert any(e.startswith("missing link:") for e in gen.gate_errors(repo))


def test_unreleased_lists_the_wip_paths(tmp_path):
    # rebundle-by-activity D-14: what releases.yml drops from the published tree.
    repo = _repo(tmp_path)
    (repo / "skills" / "s3").mkdir()
    (repo / "skills" / "s3" / "SKILL.md").write_text(
        "---\nname: s3\ndescription: x\n---\n", encoding="utf-8"
    )
    (repo / "agents" / "ag2.md").write_text(
        "---\nname: ag2\ndescription: x\n---\n", encoding="utf-8"
    )
    assert gen.unreleased(repo) == ["agents/ag2.md", "skills/s3"]


def test_releases_workflow_publishes_real_files_not_symlinks():
    # #176: a symlink on `releases` checks out as a text file on Windows, and the bundle loads no skill.
    wf = (Path(__file__).resolve().parents[1] / ".github/workflows/releases.yml").read_text(
        encoding="utf-8"
    )
    deref = wf.index("Replace the bundle symlinks with real files")
    assert deref < wf.index("git add -A -f bundles"), "the copy must run before the tree is staged"
    assert 'readlink -f "$link"' in wf
    assert 'cp -R "$target" "$link"' in wf
    assert "grep -q '^120000'" in wf, (
        "the publish step must refuse a tree with symlinks under bundles/"
    )


def test_schema_copy_is_written_and_gated(tmp_path):
    repo = _repo(tmp_path)
    src = repo / "skills/project-setup/assets/openspec-schema/meaningfy"
    src.mkdir(parents=True)
    (src / "schema.yaml").write_text("name: meaningfy\n", encoding="utf-8")
    (repo / "openspec/schemas").mkdir(parents=True)
    gen.write(repo)
    copy = repo / "openspec/schemas/meaningfy"
    assert not copy.is_symlink()
    assert (copy / "schema.yaml").read_text() == "name: meaningfy\n"
    (copy / "schema.yaml").write_text("edited", encoding="utf-8")
    assert any(
        e.startswith("stale copy") and "openspec/schemas/meaningfy" in e
        for e in gen.gate_errors(repo)
    )


def test_python_cache_is_neither_copied_nor_compared(tmp_path):
    repo = _repo(tmp_path)
    gen.write(repo)
    (repo / "skills/s1/__pycache__").mkdir()
    (repo / "skills/s1/__pycache__/x.cpython-311.pyc").write_bytes(b"\0")
    assert gen.gate_errors(repo) == []


# ------------------------------------------------------------------ mods (navigator DD-4..DD-6)
def _mod_repo(tmp_path: Path, mods=("nav",)) -> Path:
    doc = _doc()
    doc["bundles"].append(
        {
            "name": "b-mod",
            "description": "Mod",
            "audience": "technical",
            "skills": [],
            "agents": [],
            "mods": list(mods),
        }
    )
    repo = _repo(tmp_path, doc)
    for m in mods:
        d = repo / "mods" / m
        d.mkdir(parents=True)
        for f in gen.MOD_FILES:
            (d / f).write_text("{}\n", encoding="utf-8")
        (d / "hooks.json").write_text(
            '{"hooks": {}, "modules": ["./register.tsx"]}\n', encoding="utf-8"
        )
        (d / "config.json").write_text(
            '{"band": {"type": "boolean", "default": true}}\n', encoding="utf-8"
        )
    (repo / "skills/s1/assets/workflows").mkdir(parents=True)
    (repo / "skills/s1/assets/workflows/build.workflow.json").write_text("{}\n", encoding="utf-8")
    (repo / "skills/guardrails/assets").mkdir(parents=True)
    (repo / "skills/guardrails/assets/session-thresholds.json").write_text("{}\n", encoding="utf-8")
    (repo / "skills/guardrails/assets/role-inventory.json").write_text("{}\n", encoding="utf-8")
    return repo


def test_mod_links_data_links_and_manifest(tmp_path):
    repo = _mod_repo(tmp_path)
    gen.write(repo)
    b = repo / "bundles/b-mod"
    assert not (b / "mods/nav").is_symlink()
    assert (b / "mods/nav/types.d.ts").read_text() == "{}\n"
    assert (
        os.readlink(b / "data/workflows/build.workflow.json")
        == "../../../../skills/s1/assets/workflows/build.workflow.json"
    )
    assert (
        os.readlink(b / "data/session-thresholds.json")
        == "../../../skills/guardrails/assets/session-thresholds.json"
    )
    assert (
        os.readlink(b / "data/role-inventory.json")
        == "../../../skills/guardrails/assets/role-inventory.json"
    )  # bundles/meaningfy-navigator/data/role-inventory.json
    assert (b / "data/workflows/build.workflow.json").read_text() == "{}\n"  # resolves
    manifest = json.loads((b / ".claude-plugin/plugin.json").read_text())
    assert manifest["hooks"] == ["./mods/nav/hooks.json"]
    assert manifest["types"] == "./mods/nav/types.d.ts"
    assert manifest["userConfig"] == {"band": {"type": "boolean", "default": True}}
    assert "hooks" not in json.loads(
        (repo / "bundles/b-one/.claude-plugin/plugin.json").read_text()
    )
    assert gen.gate_errors(repo) == []
    (repo / "mods/nav/register.tsx").write_text("edited", encoding="utf-8")
    assert any(
        e.startswith("stale copy") and "bundles/b-mod/mods/nav" in e for e in gen.gate_errors(repo)
    )


def test_mod_only_bundle_is_in_marketplace_and_has_a_manifest(tmp_path):
    repo = _mod_repo(tmp_path)
    market, _ = gen.render(repo)
    assert "b-mod" in [p["name"] for p in json.loads(market)["plugins"]]
    assert "bundles/b-mod/.claude-plugin/plugin.json" in gen.plugin_manifests(repo)


def test_mod_missing_files_is_rejected(tmp_path):
    repo = _mod_repo(tmp_path)
    (repo / "mods/nav/types.d.ts").unlink()
    with pytest.raises(
        ValueError, match=r"mod 'nav' of bundle 'b-mod' is missing mods/nav/types.d.ts"
    ):
        gen.load(repo)


def test_two_modules_mods_in_one_bundle_are_rejected(tmp_path):
    with pytest.raises(
        ValueError, match=r"bundle 'b-mod'.*'nav'.*'other'|bundle 'b-mod'.*'other'.*'nav'"
    ):
        gen.load(_mod_repo(tmp_path, mods=("nav", "other")))


def test_the_error_for_several_modules_mods_names_all_of_them(tmp_path):
    with pytest.raises(ValueError, match=r"'nav', 'other' and 'third'"):
        gen.load(_mod_repo(tmp_path, mods=("nav", "other", "third")))


def test_mod_in_two_bundles_is_rejected(tmp_path):
    repo = _mod_repo(tmp_path)
    doc = yaml.safe_load((repo / "bundles.yaml").read_text())
    doc["bundles"][0]["mods"] = ["nav"]
    (repo / "bundles.yaml").write_text(yaml.safe_dump(doc), encoding="utf-8")
    with pytest.raises(ValueError, match="mod 'nav' is in bundles 'b-one' and 'b-mod'"):
        gen.load(repo)


def test_unreleased_lists_a_mod_in_no_bundle(tmp_path):
    repo = _mod_repo(tmp_path)
    (repo / "mods/wip").mkdir()
    assert gen.unreleased(repo) == ["mods/wip"]


def test_files_the_engine_writes_while_developing_are_not_orphans(tmp_path):
    repo = _mod_repo(tmp_path)
    gen.write(repo)
    (repo / "bundles/b-mod/.claude-plugin/types/claude-code").mkdir(parents=True)
    (repo / "bundles/b-mod/tsconfig.json").write_text("{}", encoding="utf-8")
    assert gen.gate_errors(repo) == []


# ------------------------------------------------------------------ mods: adversarial (stage 1)
def _set_mods(repo: Path, value) -> None:
    doc = yaml.safe_load((repo / "bundles.yaml").read_text())
    doc["bundles"][-1]["mods"] = value
    (repo / "bundles.yaml").write_text(yaml.safe_dump(doc), encoding="utf-8")


@pytest.mark.parametrize(
    "value", ["nav", {"a": 1}, None, 7, [1], [None], ["Nav"], ["a/b"], ["../x"], [""], ["a_b"]]
)
def test_malformed_mods_value_is_rejected(tmp_path, value):
    repo = _mod_repo(tmp_path)
    _set_mods(repo, value)
    with pytest.raises(ValueError):
        gen.load(repo)


def test_empty_mods_list_is_accepted_and_adds_no_hooks(tmp_path):
    repo = _mod_repo(tmp_path)
    _set_mods(repo, [])
    assert "hooks" not in json.loads(
        gen.plugin_manifests(repo)["bundles/b-mod/.claude-plugin/plugin.json"]
    )


def test_same_mod_twice_in_one_bundle_is_rejected(tmp_path):
    repo = _mod_repo(tmp_path)
    _set_mods(repo, ["nav", "nav"])
    with pytest.raises(ValueError):
        gen.load(repo)


def test_mod_missing_config_json_is_rejected_naming_it(tmp_path):
    repo = _mod_repo(tmp_path)
    (repo / "mods/nav/config.json").unlink()
    with pytest.raises(ValueError, match="config.json"):
        gen.load(repo)


def test_mod_folder_absent_is_rejected_naming_hooks_json(tmp_path):
    repo = _mod_repo(tmp_path)
    shutil.rmtree(repo / "mods/nav")
    with pytest.raises(ValueError, match="nav") as e:
        gen.load(repo)
    assert "hooks.json" in str(e.value)


# ------------------------------------------------------------------ hooks-only mods (lean-delivery D-5)
def _plain_repo(tmp_path: Path, mods=("plain",)) -> Path:
    """A bundle with hooks-only mods: hooks.json, a script and its test, nothing else."""
    repo = _mod_repo(tmp_path, mods=mods)
    for m in mods:
        d = repo / "mods" / m
        for f in ("types.d.ts", "config.json", "register.tsx"):
            (d / f).unlink()
        (d / "hooks.json").write_text('{"hooks": {}}\n', encoding="utf-8")
        (d / f"{m}.mjs").write_text("export {};\n", encoding="utf-8")
        (d / f"{m}.test.mjs").write_text("// test\n", encoding="utf-8")
    return repo


def test_two_plain_mods_in_one_bundle_render_both_hooks_files_in_bundles_yaml_order(tmp_path):
    repo = _plain_repo(tmp_path, mods=("zeta", "alpha"))
    gen.write(repo)
    manifest = json.loads((repo / "bundles/b-mod/.claude-plugin/plugin.json").read_text())
    assert manifest["hooks"] == ["./mods/zeta/hooks.json", "./mods/alpha/hooks.json"]
    assert "types" not in manifest
    assert "userConfig" not in manifest
    assert gen.gate_errors(repo) == []


def test_a_modules_mod_beside_plain_mods_keeps_types_and_user_config(tmp_path):
    repo = _plain_repo(tmp_path, mods=("plain",))
    nav = repo / "mods/nav"
    nav.mkdir()
    for f in gen.MOD_FILES:
        (nav / f).write_text("{}\n", encoding="utf-8")
    (nav / "hooks.json").write_text(
        '{"hooks": {}, "modules": ["./register.tsx"]}\n', encoding="utf-8"
    )
    (nav / "config.json").write_text(
        '{"band": {"type": "boolean", "default": true}}\n', encoding="utf-8"
    )
    _set_mods(repo, ["plain", "nav"])
    manifest = json.loads(gen.plugin_manifests(repo)["bundles/b-mod/.claude-plugin/plugin.json"])
    assert manifest["hooks"] == ["./mods/plain/hooks.json", "./mods/nav/hooks.json"]
    assert manifest["types"] == "./mods/nav/types.d.ts"
    assert manifest["userConfig"]


def test_a_plain_mod_with_a_config_json_does_not_override_the_modules_mods_settings(tmp_path):
    repo = _plain_repo(tmp_path, mods=("plain",))
    (repo / "mods/plain/config.json").write_text(
        '{"other": {"type": "string"}}\n', encoding="utf-8"
    )
    (repo / "mods/plain/types.d.ts").write_text("{}\n", encoding="utf-8")
    nav = repo / "mods/nav"
    nav.mkdir()
    for f in gen.MOD_FILES:
        (nav / f).write_text("{}\n", encoding="utf-8")
    (nav / "hooks.json").write_text(
        '{"hooks": {}, "modules": ["./register.tsx"]}\n', encoding="utf-8"
    )
    (nav / "config.json").write_text(
        '{"band": {"type": "boolean", "default": true}}\n', encoding="utf-8"
    )
    _set_mods(repo, ["nav", "plain"])
    manifest = json.loads(gen.plugin_manifests(repo)["bundles/b-mod/.claude-plugin/plugin.json"])
    assert manifest["userConfig"] == {"band": {"type": "boolean", "default": True}}
    assert manifest["types"] == "./mods/nav/types.d.ts"


def test_hooks_only_mod_needs_only_hooks_json(tmp_path):
    repo = _plain_repo(tmp_path)
    assert gen.load(repo)
    gen.write(repo)
    b = repo / "bundles/b-mod"
    manifest = json.loads((b / ".claude-plugin/plugin.json").read_text())
    assert manifest["hooks"] == ["./mods/plain/hooks.json"]
    assert "types" not in manifest
    assert "userConfig" not in manifest
    assert not (b / "data").exists()  # data is a modules mod's, not a hooks-only mod's
    assert (b / "mods/plain/plain.mjs").is_file()
    assert not (b / "mods/plain/plain.test.mjs").exists()  # a test does not ship
    assert gen.gate_errors(repo) == []


def test_real_core_plugin_names_the_hooks_file_and_no_types_and_navigator_keeps_its_own():
    manifests = gen.plugin_manifests(REPO)
    core = json.loads(manifests["bundles/meaningfy-core/.claude-plugin/plugin.json"])
    assert core["hooks"] == [
        "./mods/no-poll-loops/hooks.json",
        "./mods/no-shell-edits/hooks.json",
        "./mods/quiet-tools/hooks.json",
        "./mods/rules-first/hooks.json",
        "./mods/trace-tag/hooks.json",
    ]
    assert "types" not in core
    assert "userConfig" not in core
    nav = json.loads(manifests["bundles/meaningfy-navigator/.claude-plugin/plugin.json"])
    assert nav["hooks"] == ["./mods/navigator/hooks.json"]
    assert nav["types"] == "./mods/navigator/types.d.ts"
    assert "userConfig" not in nav  # no settings left once the band went (D-13)


def test_rules_first_routing_file_resolves_from_the_rendered_core_bundle(tmp_path):
    # Node resolves import.meta.url through symlinks; the mod is a real file in the bundle, so ROOT is
    # the bundle and skills/rulebook is a symlink into the repo's skills/.
    mod = REPO / "bundles/meaningfy-core/mods/rules-first/rules-first.mjs"
    assert mod.is_file()
    assert (REPO / "bundles/meaningfy-core/skills/rulebook/assets/routing.md").is_file()
    script = f'import("{mod}").then(m => process.stdout.write(m.sessionBlock(process.argv[1], undefined, {{}})))'
    out = subprocess.run(
        ["node", "-e", script, str(tmp_path)], capture_output=True, text=True, check=True
    ).stdout
    routing = (
        (REPO / "skills/rulebook/assets/routing.md")
        .read_text(encoding="utf-8")
        .strip()
        .splitlines()[0]
    )
    assert routing in out


def test_hooks_only_mod_missing_hooks_json_is_rejected(tmp_path):
    repo = _plain_repo(tmp_path)
    (repo / "mods/plain/hooks.json").unlink()
    with pytest.raises(
        ValueError, match=r"mod 'plain' of bundle 'b-mod' is missing mods/plain/hooks.json"
    ):
        gen.load(repo)


def test_hooks_only_mod_with_a_config_json_still_checks_it(tmp_path):
    repo = _plain_repo(tmp_path)
    (repo / "mods/plain/config.json").write_text("[1]", encoding="utf-8")
    with pytest.raises(ValueError, match="config.json"):
        gen.load(repo)


@pytest.mark.parametrize("text", ["{not json", "[1]"])
def test_malformed_hooks_json_is_an_error_naming_the_file(tmp_path, text):
    repo = _plain_repo(tmp_path)
    (repo / "mods/plain/hooks.json").write_text(text, encoding="utf-8")
    with pytest.raises(ValueError, match="mods/plain/hooks.json"):
        gen.load(repo)


def test_mod_with_a_directory_in_place_of_a_required_file_is_rejected(tmp_path):
    repo = _mod_repo(tmp_path)
    (repo / "mods/nav/hooks.json").unlink()
    (repo / "mods/nav/hooks.json").mkdir()
    with pytest.raises(ValueError, match="hooks.json"):
        gen.load(repo)


def test_mod_with_invalid_json_config_names_the_file(tmp_path):
    # The gate reports, never raises (test_gate_reports_load_error_instead_of_raising).
    repo = _mod_repo(tmp_path)
    (repo / "mods/nav/config.json").write_text("{not json", encoding="utf-8")
    assert any("mods/nav/config.json: cannot be read as JSON" in e for e in gen.gate_errors(repo))
    with pytest.raises(ValueError, match="mods/nav/config.json"):
        gen.load(repo)


def test_mod_config_that_is_not_an_object_is_rejected(tmp_path):
    repo = _mod_repo(tmp_path)
    (repo / "mods/nav/config.json").write_text("[1, 2]", encoding="utf-8")
    with pytest.raises(ValueError, match="config"):
        gen.plugin_manifests(repo)


def test_mod_named_like_a_skill_does_not_collide(tmp_path):
    repo = _mod_repo(tmp_path, mods=("s1",))
    gen.write(repo)
    assert (repo / "bundles/b-mod/mods/s1/hooks.json").is_file()
    assert gen.gate_errors(repo) == []


def test_edited_copy_deleted_file_extra_file_and_symlinked_copy_are_all_stale(tmp_path):
    repo = _mod_repo(tmp_path)
    gen.write(repo)
    copy = repo / "bundles/b-mod/mods/nav"
    (copy / "hooks.json").write_text("x", encoding="utf-8")
    assert gen.gate_errors(repo)
    gen.write(repo)
    (copy / "types.d.ts").unlink()
    assert gen.gate_errors(repo)
    gen.write(repo)
    (copy / "extra.ts").write_text("x", encoding="utf-8")
    assert gen.gate_errors(repo)
    gen.write(repo)
    assert gen.gate_errors(repo) == []
    shutil.rmtree(copy)
    copy.symlink_to("../../../../mods/nav")  # DD-31: the engine refuses a linked mod
    assert any("bundles/b-mod/mods/nav" in e for e in gen.gate_errors(repo))


def test_a_dot_folder_in_a_source_mod_is_not_copied_nor_compared(tmp_path):
    """The engine's declaration lands in mods/<m>/.claude-plugin/types (git-ignored, DD-34)."""
    repo = _mod_repo(tmp_path)
    decl = repo / "mods/nav/.claude-plugin/types/claude-code/index.d.ts"
    decl.parent.mkdir(parents=True)
    decl.write_text("declare module 'claude-code' {}\n", encoding="utf-8")
    gen.write(repo)
    assert not (repo / "bundles/b-mod/mods/nav/.claude-plugin").exists()
    assert gen.gate_errors(repo) == []


def test_write_drops_a_file_removed_from_the_source_mod(tmp_path):
    repo = _mod_repo(tmp_path)
    (repo / "mods/nav/old.ts").write_text("x", encoding="utf-8")
    gen.write(repo)
    (repo / "mods/nav/old.ts").unlink()
    gen.write(repo)
    assert not (repo / "bundles/b-mod/mods/nav/old.ts").exists()
    assert gen.gate_errors(repo) == []


def test_write_is_idempotent_with_a_mod(tmp_path):
    repo = _mod_repo(tmp_path)
    gen.write(repo)
    assert gen.write(repo) is not None
    assert gen.gate_errors(repo) == []


def test_mod_copy_without_the_data_assets_has_no_data_links_and_no_error(tmp_path):
    repo = _mod_repo(tmp_path)
    shutil.rmtree(repo / "skills/s1/assets")
    shutil.rmtree(repo / "skills/guardrails")
    gen.write(repo)
    assert not (repo / "bundles/b-mod/data").exists()
    assert gen.gate_errors(repo) == []


def test_two_skills_with_the_same_workflow_file_name_are_not_silently_merged(tmp_path):
    repo = _mod_repo(tmp_path)
    (repo / "skills/s2/assets/workflows").mkdir(parents=True)
    (repo / "skills/s2/assets/workflows/build.workflow.json").write_text(
        '{"b": 1}\n', encoding="utf-8"
    )
    with pytest.raises(ValueError, match="build.workflow.json"):
        gen.render(repo)


def test_mod_only_bundle_with_requires_loads_and_is_in_the_marketplace(tmp_path):
    repo = _mod_repo(tmp_path)
    doc = yaml.safe_load((repo / "bundles.yaml").read_text())
    doc["bundles"][-1]["requires"] = ["b-one"]
    (repo / "bundles.yaml").write_text(yaml.safe_dump(doc), encoding="utf-8")
    assert gen.load(repo)["bundles"][-1]["requires"] == ["b-one"]
    market, _ = gen.render(repo)
    assert [p["name"] for p in json.loads(market)["plugins"]] == ["b-one", "b-two", "b-mod"]


def test_bundle_with_skills_and_a_mod_is_in_the_marketplace_and_bundles_tree(tmp_path):
    repo = _mod_repo(tmp_path)
    doc = yaml.safe_load((repo / "bundles.yaml").read_text())
    doc["bundles"][-1]["skills"] = []
    doc["bundles"][0]["mods"] = []
    doc["bundles"][1]["mods"] = ["nav"]
    doc["bundles"][-1]["mods"] = []
    (repo / "bundles.yaml").write_text(yaml.safe_dump(doc), encoding="utf-8")
    market, links = gen.render(repo)
    assert "b-two" in [p["name"] for p in json.loads(market)["plugins"]]
    assert "bundles/b-two/skills/s2" in links
    assert json.loads(gen.plugin_manifests(repo)["bundles/b-two/.claude-plugin/plugin.json"])[
        "hooks"
    ] == ["./mods/nav/hooks.json"]


def test_unreleased_ignores_files_under_mods_and_works_without_a_mods_folder(tmp_path):
    repo = _mod_repo(tmp_path)
    (repo / "mods/README.md").write_text("x", encoding="utf-8")
    assert gen.unreleased(repo) == []
    shutil.rmtree(repo / "mods")
    _set_mods(repo, [])
    assert gen.unreleased(repo) == []


def test_unreleased_lists_a_mod_folder_even_when_empty_and_skips_node_modules_inside_mods(tmp_path):
    repo = _mod_repo(tmp_path)
    (repo / "mods/empty").mkdir()
    (repo / "mods/node_modules").mkdir()
    assert gen.unreleased(repo) == ["mods/empty"]


def test_unit_tests_inside_a_mod_folder_do_not_make_the_shipped_copy_stale_or_ship(tmp_path):
    repo = _mod_repo(tmp_path)
    (repo / "mods/nav/lib").mkdir()
    (repo / "mods/nav/lib/x.test.ts").write_text("t", encoding="utf-8")
    gen.write(repo)
    assert not (repo / "bundles/b-mod/mods/nav/lib/x.test.ts").exists()


def test_a_mod_with_modules_and_command_hooks_loads_renders_and_keeps_its_manifest(tmp_path):
    """The navigator declares command hooks beside its modules (workflow-engine D-1)."""
    repo = _mod_repo(tmp_path)
    hooks = {
        "hooks": {
            "PreToolUse": [
                {
                    "matcher": "Bash",
                    "hooks": [
                        {
                            "type": "command",
                            "command": "node ${CLAUDE_PLUGIN_ROOT}/mods/nav/hook.mjs",
                            "timeout": 30,
                        }
                    ],
                }
            ]
        },
        "modules": ["./register.tsx"],
    }
    (repo / "mods/nav/hooks.json").write_text(json.dumps(hooks), encoding="utf-8")
    assert gen.load(repo)["bundles"][-1]["mods"] == ["nav"]
    _, links = gen.render(repo)
    assert any("/data/" in k for k in links)  # still a modules mod
    manifest = json.loads(gen.plugin_manifests(repo)["bundles/b-mod/.claude-plugin/plugin.json"])
    assert manifest["hooks"] == ["./mods/nav/hooks.json"]
    assert manifest["types"] == "./mods/nav/types.d.ts"
    assert "userConfig" in manifest
    gen.write(repo)
    assert gen.gate_errors(repo) == []


def test_a_modules_mod_with_an_empty_config_json_declares_no_user_config(tmp_path):
    repo = _mod_repo(tmp_path)
    (repo / "mods/nav/config.json").write_text("{}\n", encoding="utf-8")
    manifest = json.loads(gen.plugin_manifests(repo)["bundles/b-mod/.claude-plugin/plugin.json"])
    assert "userConfig" not in manifest
    assert manifest["types"] == "./mods/nav/types.d.ts"


def test_fixtures_inside_a_mod_are_not_copied_nor_compared(tmp_path):
    repo = _mod_repo(tmp_path)
    (repo / "mods/nav/lib/fixtures/orca").mkdir(parents=True)
    (repo / "mods/nav/lib/fixtures/orca/a.jsonl").write_text("{}", encoding="utf-8")
    (repo / "mods/nav/lib/keep.ts").write_text("x", encoding="utf-8")
    gen.write(repo)
    assert not (repo / "bundles/b-mod/mods/nav/lib/fixtures").exists()
    assert (repo / "bundles/b-mod/mods/nav/lib/keep.ts").is_file()
    (repo / "mods/nav/lib/fixtures/orca/b.jsonl").write_text("{}", encoding="utf-8")
    assert gen.gate_errors(repo) == []


def test_a_mod_copy_never_takes_dotfiles_and_a_symlink_fails(tmp_path):
    repo = _mod_repo(tmp_path)
    (repo / "mods/nav/.env").write_text("TOKEN=secret", encoding="utf-8")
    gen.write(repo)
    assert not (repo / "bundles/b-mod/mods/nav/.env").exists()
    assert gen.gate_errors(repo) == []
    (repo / "mods/nav/secret.json").symlink_to(repo / "VERSION")
    with pytest.raises(ValueError, match="mods/nav/secret.json is a symlink"):
        gen.load(repo)


# ------------------------------------------------------------------ project Makefile pin (TC-11)
def _pin_repo(tmp_path: Path, pin: str = "v0.0.0") -> Path:
    repo = _repo(tmp_path)
    mk = repo / gen.PROJECT_MAKEFILE
    mk.parent.mkdir(parents=True)
    mk.write_text(
        f"SHELL = /bin/bash\nQUALITY_VERSION   = {pin}\nQUALITY_DIR = x\n", encoding="utf-8"
    )
    return repo


def test_tc11_write_sets_the_makefile_pin_from_version(tmp_path):
    repo = _pin_repo(tmp_path)
    gen.write(repo)
    assert "QUALITY_VERSION   = v1.2.3\n" in (repo / gen.PROJECT_MAKEFILE).read_text()
    assert gen.gate_errors(repo) == []


def test_tc11_stale_makefile_pin_fails_the_gate(tmp_path):
    repo = _pin_repo(tmp_path)
    gen.write(repo)
    (repo / "VERSION").write_text("1.2.4\n")
    errs = gen.gate_errors(repo)
    assert any("Makefile.tmpl" in e and "QUALITY_VERSION" in e for e in errs)


@pytest.mark.parametrize("pin", ["xv1.2.3", "release-v1.2.3", "v1.2.3-rc.1"])
def test_tc11_pin_must_equal_v_plus_version_exactly(tmp_path, pin):
    repo = _pin_repo(tmp_path, pin)
    assert any("QUALITY_VERSION" in e for e in gen.gate_errors(repo))


def test_tc11_makefile_without_the_pin_line_fails_the_gate(tmp_path):
    repo = _pin_repo(tmp_path)
    (repo / gen.PROJECT_MAKEFILE).write_text("SHELL = /bin/bash\n")
    assert any("QUALITY_VERSION" in e for e in gen.gate_errors(repo))


# ------------------------------------------------ model pins, copied from the role inventory (D-4)
_SETTINGS = "skills/concept-classification/scripts/classifier/domain/settings.py"
_LEAD = "skills/epic-delivery/scripts/lead-automation.py"
_EVAL = ".github/workflows/plugin-eval.yml"


def _model_repo(tmp_path: Path) -> Path:
    repo = _repo(tmp_path)
    inventory = {
        "models": {"opus": "claude-opus-9", "sonnet": "claude-sonnet-9"},
        "runs": {
            "classification": "sonnet",
            "classification-second-look": "opus",
            "roadmap-lead": "opus",
            "catalogue-eval": "sonnet",
        },
        "roles": {"r": {"model": "sonnet", "agents": ["ag", "Explore"]}},
    }
    for rel, text in {
        gen.ROLE_INVENTORY: json.dumps(inventory),
        _SETTINGS: 'DEFAULT_MODEL = "old"\nDEFAULT_SECOND_MODEL = "old"\nOTHER = "old"\n',
        _LEAD: 'p.add_argument("--model", default="old")\np.add_argument("--bot", default="old")\n',
        _EVAL: 'case:\n        default: "*"\nmodel:\n        default: claude-old-1\n',
    }.items():
        (repo / rel).parent.mkdir(parents=True, exist_ok=True)
        (repo / rel).write_text(text, encoding="utf-8")
    return repo


def test_write_copies_each_model_from_the_role_inventory(tmp_path):
    repo = _model_repo(tmp_path)
    gen.write(repo)
    assert (repo / _SETTINGS).read_text() == (
        'DEFAULT_MODEL = "sonnet"\nDEFAULT_SECOND_MODEL = "opus"\nOTHER = "old"\n'
    )
    assert (repo / _LEAD).read_text() == (
        'p.add_argument("--model", default="claude-opus-9")\n'
        'p.add_argument("--bot", default="old")\n'
    )
    assert (repo / _EVAL).read_text() == (
        'case:\n        default: "*"\nmodel:\n        default: claude-sonnet-9\n'
    )
    assert "\nmodel: sonnet\n" in (repo / "agents/ag.md").read_text()
    assert gen.gate_errors(repo) == []


@pytest.mark.parametrize("rel", [_SETTINGS, _LEAD, _EVAL, "agents/ag.md"])
def test_a_model_that_differs_from_the_role_inventory_fails_the_gate(tmp_path, rel):
    repo = _model_repo(tmp_path)
    gen.write(repo)
    text = (repo / rel).read_text()
    (repo / rel).write_text(re.sub(r"claude-\w+-9|\bsonnet\b", "fable", text, count=1))
    [error] = gen.gate_errors(repo)
    assert rel in error
    assert gen.ROLE_INVENTORY in error


def test_a_pinned_file_without_its_model_line_fails_the_gate(tmp_path):
    repo = _model_repo(tmp_path)
    gen.write(repo)
    (repo / _LEAD).write_text("nothing here\n")
    [error] = gen.gate_errors(repo)
    assert _LEAD in error


def test_a_pinned_run_the_inventory_lacks_is_named(tmp_path):
    repo = _model_repo(tmp_path)
    inventory = json.loads((repo / gen.ROLE_INVENTORY).read_text())
    del inventory["runs"]["roadmap-lead"]
    (repo / gen.ROLE_INVENTORY).write_text(json.dumps(inventory))
    with pytest.raises(ValueError, match="roadmap-lead"):
        gen.write(repo)
    assert any("roadmap-lead" in e for e in gen.gate_errors(repo))
