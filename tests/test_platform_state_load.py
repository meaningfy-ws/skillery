"""`load` and its refusals on fake platforms (D-7, DEC-3, DEC-6, INV-2)."""

import pytest
from platform_fake import commit, connections_table, fake_gate, files_of
from platform_state import models, services
from test_platform_state_capture import WORKFLOW, World

LOAN = "workflows/record-loan.json"


class Loading(World):
    def load(self, target=None, **options):
        target = target or self.target
        options.setdefault("gate", fake_gate())
        options.setdefault("yes_live", target.name)
        return services.load(self.repo, self.tools, target, **options)

    def change(self, path=WORKFLOW, **data):
        """A committed edit of a file of `platform/`."""
        file = self.root / "platform" / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(models.normalise(data or {"name": "record-loan", "nodes": 2}))
        commit(self.root)

    def applied(self):
        return [apply for tool in self.tools.values() for apply in tool.applies]

    def refused(self, match, **options):
        before = files_of(self.root)
        with pytest.raises(models.Refused, match=match) as refused:
            self.load(**options)
        assert self.applied() == []
        assert files_of(self.root) == before
        return str(refused.value)


@pytest.fixture
def world(tmp_path):
    return Loading(tmp_path / "repo").captured()


def test_load_then_files_equal_export(world):
    world.change()

    loaded = world.load()
    commit(world.root)

    assert world.n8n.on("main").objects[LOAN]["nodes"] == 2
    assert (loaded.not_kept, loaded.deactivated) == ((), ())
    assert "workflow/record-loan" in loaded.applied
    assert world.drift().code == 0


def test_the_platforms_are_loaded_in_the_order_their_references_need(world):
    order = []
    for name, tool in world.tools.items():
        tool.apply = lambda *args, name=name: order.append(name) or models.Report()
    world.tools = dict(reversed(world.tools.items()))

    world.load()

    assert order == ["nocodb", "n8n", "appsmith"]


def test_load_into_empty_target(world):
    test = world.make_target("test", "test")
    world.n8n.on("test").connections = {"nocodb": "nocoDbApiToken"}

    loaded = world.load(test, yes_live=None)
    commit(world.root)

    assert world.n8n.on("test").objects == world.n8n.on("main").objects
    assert world.drift(test).code == 0
    assert any("record-loan" in note and "--activate" in note for note in loaded.notes)


def test_a_target_with_an_uncaptured_change_is_refused_first(world):
    world.n8n.on("main").objects[LOAN]["nodes"] = 9
    (world.root / "platform" / WORKFLOW).write_text("also uncommitted\n")

    world.refused("capture and commit", yes_live=None)


def test_a_target_never_seen_and_not_empty_is_refused(world):
    world.n8n.on("other").objects[LOAN] = {"name": "record-loan"}

    world.refused("capture and commit", target=world.make_target("other", "test"))


@pytest.mark.parametrize("path", [WORKFLOW, "limits.md", "demo/loans.json"])
def test_uncommitted_files_of_the_folder_are_refused(world, path):
    file = world.root / "platform" / path
    file.parent.mkdir(exist_ok=True)
    file.write_text("edited\n")

    world.refused(f"{path}.*commit")


@pytest.mark.parametrize("yes", [None, "test"])
def test_a_target_of_no_declared_kind_is_live_and_needs_its_name(world, yes):
    world.target = models.Target("main", platforms=world.target.platforms)
    world.change()

    world.refused("--yes-live main", yes_live=yes)


def test_a_removal_is_refused_until_named_and_a_rename_is_one(world):
    (world.root / "platform" / WORKFLOW).rename(world.root / "platform/n8n/workflows/lend.json")
    commit(world.root)

    world.refused("--destroy workflow/record-loan")
    world.load(destroy={"workflow/record-loan"})

    assert list(world.n8n.on("main").objects) == ["workflows/lend.json"]
    assert world.n8n.applies[-1][2] == {"workflow/record-loan"}
    assert WORKFLOW not in files_of(world.root)


def test_a_missing_connection_is_refused_and_listed_with_its_type(world):
    (world.root / "platform/connections.md").write_bytes(
        connections_table(("nocodb", r"a\|b", "smtp"))
    )
    commit(world.root)

    assert world.refused("create").endswith("first: a|b (smtp, nocodb)")


def test_an_n8n_connection_is_left_to_its_adapter(world):
    # The export lists only the credentials a workflow uses, so an empty target never shows one.
    world.change(name="record-loan", credentials={"id": "${connection:nocodb}"})
    (world.root / "platform/connections.md").write_bytes(
        connections_table(("n8n", "nocodb", "nocoDbApiToken"))
    )
    commit(world.root)

    world.load(world.make_target("test", "test"), yes_live=None)

    assert world.n8n.applies


def test_an_appsmith_data_source_is_not_asked_for_before_the_load(world):
    # The import creates it by name, so it cannot exist on an empty target.
    world.n8n.on("test").connections = {"nocodb": "nocoDbApiToken"}

    world.load(world.make_target("test", "test"), yes_live=None)


def test_every_adapter_is_given_the_merged_connections_with_its_own_files(world):
    world.load()

    for name, tool in world.tools.items():
        files = tool.applies[-1][1].files
        assert files["connections.md"] == files_of(world.root)["connections.md"]
        assert {path.split("/")[0] for path in files} == {name, "connections.md"}


def test_another_version_than_declared_refuses_the_load(world):
    world.refused("platform.toml", target=world.make_target("main", version="2"))


def test_a_committed_folder_without_a_platform_in_the_target_is_a_setup_error(world):
    del world.tools["appsmith"]

    with pytest.raises(models.PlatformError, match="appsmith"):
        world.load()

    assert world.applied() == []


@pytest.mark.parametrize(
    "error", [models.PlatformError("n8n is down"), models.Refused("nothing resolves x")]
)
def test_a_load_that_fails_part_way_says_what_was_applied_and_runs_again(world, error):
    world.change()
    world.change("nocodb/schema.json", tables=["loans", "items"])
    before = {path: data for path, data in files_of(world.root).items() if path != "seen.toml"}
    world.n8n.apply_error = error

    with pytest.raises(type(error), match="table/schema") as failed:
        world.load()

    after = files_of(world.root)
    assert after.pop("seen.toml")
    assert after == before
    assert world.tools["appsmith"].applies == []
    if isinstance(error, models.PlatformError):
        assert failed.value.applied == ("table/schema",)

    world.n8n.apply_error = None
    world.load()

    assert world.n8n.on("main").objects[LOAN]["nodes"] == 2


def test_an_active_workflow_stays_active(world):
    world.change()

    world.load()

    assert world.n8n.on("main").active == {"record-loan"}


def test_an_active_workflow_left_inactive_is_named(world):
    world.change()
    world.n8n.loses_activity = True

    assert world.load().deactivated == ("record-loan",)


def test_a_new_workflow_stays_inactive_and_is_listed_unless_named(world):
    world.change("n8n/workflows/remind.json", name="remind")
    assert any("remind" in note for note in world.load().notes)
    assert "remind" not in world.n8n.on("main").active
    commit(world.root)

    world.change("n8n/workflows/chase.json", name="chase")
    loaded = world.load(activate={"chase"})

    assert "chase" in world.n8n.on("main").active
    assert not any("chase" in note for note in loaded.notes)


def test_a_setting_the_platform_does_not_keep_is_written_as_it_is_there_and_named(world):
    world.change()
    world.n8n.rewrite = lambda data: {**data, "nodes": 1}

    loaded = world.load()

    assert loaded.not_kept == (WORKFLOW,)
    assert b'"nodes": 1' in files_of(world.root)[WORKFLOW]


def test_an_object_the_platform_drops_keeps_its_file_and_is_named(world):
    world.change("n8n/workflows/remind.json", name="remind")
    apply = world.n8n.apply

    def drops_it(*args):
        report = apply(*args)
        del world.n8n.on("main").objects["workflows/remind.json"]
        return report

    world.n8n.apply = drops_it

    with pytest.raises(models.Refused, match="n8n/workflows/remind.json"):
        world.load()

    assert "n8n/workflows/remind.json" in files_of(world.root)
    assert world.drift().code == 3


def test_a_secret_the_platform_writes_during_a_load_does_not_reach_git(world):
    world.change()
    world.n8n.rewrite = lambda data: {**data, "token": "s3cr3t"}

    with pytest.raises(models.Refused, match="secret-like name"):
        world.load()

    assert b"s3cr3t" not in files_of(world.root)[WORKFLOW]


def test_load_stops_before_the_platforms_when_the_gate_cannot_run(world):
    with pytest.raises(models.PlatformError, match="gitleaks"):
        world.load(gate=fake_gate(models.PlatformError("gitleaks is not installed")))

    assert world.applied() == []


def test_an_unreadable_target_after_a_load_names_what_was_applied(world):
    world.change()
    apply = world.tools["appsmith"].apply

    def apply_then_stop_answering(*args):
        report = apply(*args)
        world.n8n.export_error = models.PlatformError("n8n is down")
        return report

    world.tools["appsmith"].apply = apply_then_stop_answering

    with pytest.raises(
        models.PlatformError, match="workflow/record-loan.*capture before"
    ) as failure:
        world.load()
    assert "workflow/record-loan" in failure.value.applied


@pytest.mark.parametrize(
    "error", [models.PlatformError("appsmith is down"), models.Refused("appsmith says no")]
)
def test_a_note_of_an_earlier_platform_is_kept_when_a_later_one_fails(world, error):
    world.change()
    apply = world.tools["n8n"].apply

    def apply_with_a_note(*args):
        report = apply(*args)
        return models.Report(
            report.applied, ("could not reactivate; add --activate record-loan to the next load",)
        )

    world.tools["n8n"].apply = apply_with_a_note
    world.tools["appsmith"].apply_error = error

    with pytest.raises(type(error), match="add --activate record-loan to the next load"):
        world.load()


def test_an_unknown_activate_name_is_refused_before_any_platform_is_written(world):
    world.refused("nothing-like-it", activate={"nothing-like-it"})


def test_activate_takes_the_name_of_a_workflow_whose_file_name_is_escaped(world):
    world.change("n8n/workflows/a%2Fb.json", name="a/b")

    world.load(destroy={"workflow/record-loan"}, activate={"a/b"})

    assert world.applied()
