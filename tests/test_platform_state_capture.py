"""`capture` and `drift` on fake platforms and a real git repository (D-3, DEC-2, DEC-3, INV-2)."""

import json
from pathlib import Path

import pytest
from platform_fake import (
    FakeTool,
    commit,
    connections_table,
    fake_gate,
    files_of,
    git,
    make_repository,
)
from platform_state import models, services
from platform_state.adapters.repository import Repository

WORKFLOW = "n8n/workflows/record-loan.json"


class World:
    """A repository and the three platforms of one application."""

    def __init__(self, root):
        self.root = make_repository(root)
        self.repo = Repository(self.root)
        self.tools = {name: FakeTool(name) for name in ("nocodb", "n8n", "appsmith")}
        self.target = self.make_target("main")
        self.n8n.on("main").objects["workflows/record-loan.json"] = {
            "name": "record-loan",
            "nodes": 1,
        }
        self.n8n.on("main").active = {"record-loan"}
        self.n8n.on("main").connections = {"nocodb": "nocoDbApiToken"}
        self.tools["nocodb"].on("main").objects["schema.json"] = {"tables": ["loans"]}
        self.tools["appsmith"].on("main").objects["equipment.json"] = {"pages": 1}
        self.tools["appsmith"].on("main").connections = {"nocodb": "restapi"}

    n8n = property(lambda self: self.tools["n8n"])

    def make_target(self, name, kind="live", version=None):
        platform = models.Platform(url="http://x", key_env="KEY", version=version)
        return models.Target(name, kind, {tool: platform for tool in self.tools})

    def capture(self, target=None, **options):
        options.setdefault("gate", fake_gate())
        return services.capture(self.repo, self.tools, target or self.target, **options)

    def drift(self, target=None):
        return services.drift(self.repo, self.tools, target or self.target)

    def captured(self):
        self.capture()
        commit(self.root)
        return self


@pytest.fixture
def world(tmp_path):
    return World(tmp_path / "repo")


def test_first_capture_equals_export(world):
    world.capture()

    files = files_of(world.root)
    seen = files.pop("seen.toml").decode()
    assert set(files) == {
        WORKFLOW,
        "n8n/active.json",
        "nocodb/schema.json",
        "appsmith/equipment.json",
        "connections.md",
    }
    assert files[WORKFLOW] == world.n8n.export(world.target).files[WORKFLOW]
    assert git(world.root, "rev-parse", "HEAD").strip() in seen
    commit(world.root)
    assert (world.drift().code, world.drift().paths) == (0, ())


def test_the_connections_of_all_platforms_are_merged_into_one_table(world):
    world.tools["appsmith"].on("main").connections = {"smtp": "smtp", "nocodb": "restapi"}

    world.capture()

    assert files_of(world.root)["connections.md"] == connections_table(
        ("appsmith", "nocodb", "restapi"),
        ("appsmith", "smtp", "smtp"),
        ("n8n", "nocodb", "nocoDbApiToken"),
    )


def test_a_bar_in_a_name_stays_escaped_and_in_its_cell(world):
    world.n8n.on("main").connections = {r"a\|b": "smtp"}
    world.tools["appsmith"].on("main").connections = {}

    world.capture()

    assert files_of(world.root)["connections.md"] == connections_table(("n8n", r"a\|b", "smtp"))


def test_a_table_with_no_rows_is_kept_so_the_last_connection_needs_no_removal(world):
    world.captured()
    export = world.n8n.export
    world.n8n.export = lambda target: models.Snapshot(
        {**export(target).files, "connections.md": connections_table()}
    )
    world.n8n.on("main").connections = {}
    world.tools["appsmith"].on("main").connections = {}

    world.capture()

    assert files_of(world.root)["connections.md"] == connections_table()


def test_a_connections_row_that_is_not_three_cells_is_a_setup_error(world):
    export = world.n8n.export
    world.n8n.export = lambda target: models.Snapshot(
        {**export(target).files, "connections.md": b"| n8n | x |\n"}
    )

    with pytest.raises(models.PlatformError, match="connections.md"):
        world.capture()


def test_the_active_names_are_one_list(world):
    world.capture()

    assert json.loads(files_of(world.root)["n8n/active.json"]) == ["record-loan"]


def test_a_capture_of_an_unchanged_target_changes_no_object_file(world):
    before = files_of(world.captured().root)

    world.capture()

    after = files_of(world.root)
    assert {k: v for k, v in after.items() if k != "seen.toml"} == {
        k: v for k, v in before.items() if k != "seen.toml"
    }


def test_capture_leaves_the_other_files_of_the_folder_alone(world):
    (world.root / "platform/demo").mkdir(parents=True)
    (world.root / "platform/demo/loans.json").write_text("{}")
    (world.root / "platform/limits.md").write_text("gaps\n")
    commit(world.root)

    world.capture()

    files = files_of(world.root)
    assert (files["demo/loans.json"], files["limits.md"]) == (b"{}", b"gaps\n")
    assert [p.name for p in world.root.iterdir() if p.name.startswith(".platform")] == []


def test_hand_change_is_drift(world):
    world.captured().n8n.on("main").objects["workflows/record-loan.json"]["nodes"] = 2
    before = files_of(world.root)

    drift = world.drift()

    assert (drift.code, drift.paths) == (1, (WORKFLOW,))
    assert files_of(world.root) == before


def test_a_target_that_only_lags_behind_head_is_to_be_loaded_not_captured(world):
    world.captured()
    (world.root / "platform" / WORKFLOW).write_bytes(
        models.normalise({"name": "record-loan", "nodes": 3})
    )
    commit(world.root)

    drift = world.drift()

    assert (drift.code, drift.paths) == (3, (WORKFLOW,))
    with pytest.raises(models.Refused, match="load"):
        world.capture()
    assert b'"nodes": 3' in files_of(world.root)[WORKFLOW]


def test_an_empty_target_never_seen_is_to_be_loaded(world):
    world.captured()

    assert world.drift(world.make_target("test", "test")).code == 3


def test_the_first_capture_of_empty_instances_is_written(world):
    # SKILL.md, Setup step 4: the export still holds `connections.md` and `active.json`.
    for tool in world.tools.values():
        tool.targets.clear()

    world.capture()

    assert set(files_of(world.root)) == {"n8n/active.json", "seen.toml"}
    commit(world.root)
    assert world.drift().code == 0


def test_an_empty_target_is_not_captured_over_the_committed_files(world):
    world.captured()

    with pytest.raises(models.Refused, match="load"):
        world.capture(world.make_target("test", "test"))


def test_an_uncommitted_capture_still_shows_as_not_in_git(world):
    world.capture()

    assert world.drift().code != 0


@pytest.mark.parametrize("path", [WORKFLOW, "connections.md", "nocodb/extra.json"])
def test_capture_refuses_uncommitted_changes_in_the_captured_folders(world, path):
    world.captured()
    (world.root / "platform" / path).write_text("edited\n")

    with pytest.raises(models.Refused, match=path):
        world.capture()

    assert files_of(world.root)[path] == b"edited\n"


def test_one_failing_platform_replaces_nothing_for_any(world):
    before = files_of(world.captured().root)
    world.n8n.on("main").objects["workflows/record-loan.json"]["nodes"] = 2
    world.tools["appsmith"].export_error = models.PlatformError("appsmith is down")

    with pytest.raises(models.PlatformError, match="appsmith"):
        world.capture()

    assert files_of(world.root) == before


def test_removed_object_removes_file(world):
    before = files_of(world.captured().root)
    del world.n8n.on("main").objects["workflows/record-loan.json"]

    with pytest.raises(models.Refused, match=f"--allow-removal {WORKFLOW}"):
        world.capture()
    assert files_of(world.root) == before

    world.capture(allow_removal={WORKFLOW})

    assert WORKFLOW not in files_of(world.root)
    commit(world.root)
    assert world.drift().code == 0


def test_renamed_object_replaces_file(world):
    objects = world.captured().n8n.on("main").objects
    objects["workflows/lend.json"] = objects.pop("workflows/record-loan.json")

    world.capture(allow_removal={WORKFLOW})

    files = files_of(world.root)
    assert WORKFLOW not in files
    assert "n8n/workflows/lend.json" in files
    commit(world.root)
    assert world.drift().code == 0


def test_two_platforms_writing_one_path_are_refused(world):
    world.tools["appsmith"].platform = "nocodb"
    world.tools["appsmith"].on("main").objects = {"schema.json": {}}

    with pytest.raises(models.PlatformError, match="nocodb/schema.json"):
        world.capture()


def test_another_version_than_declared_warns_and_continues(world):
    target = world.make_target("main", version="2")

    report = world.capture(target)

    assert any("n8n" in note and "2" in note for note in report.notes)
    assert WORKFLOW in files_of(world.root)
    assert world.drift(target).notes


def test_a_folder_that_is_not_a_git_repository_is_a_setup_error(tmp_path, world):
    with pytest.raises(models.PlatformError, match="git"):
        services.capture(Repository(tmp_path), world.tools, world.target, fake_gate())


def test_an_interrupt_while_the_folders_are_swapped_keeps_platform(tmp_path, monkeypatch):
    world = World(tmp_path / "repo").captured()
    before = files_of(world.root)
    rename = Path.rename

    def interrupted(path, target):
        if path.name == "new":
            raise KeyboardInterrupt
        return rename(path, target)

    monkeypatch.setattr(Path, "rename", interrupted)

    with pytest.raises(KeyboardInterrupt):
        world.repo.write({}, {})
    assert files_of(world.root) == before
