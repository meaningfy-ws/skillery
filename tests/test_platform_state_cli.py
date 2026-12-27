"""The command line: each command's exit codes on the fake platforms (D-3)."""

import subprocess
import sys
import types
from pathlib import Path

import pytest
from platform_fake import commit, fake_gate, files_of
from platform_state import cli, models
from test_platform_state_capture import WORKFLOW, World

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills/platform-realisation/scripts/platform_state/cli.py"
)
LOAN = "workflows/record-loan.json"
CONFIG = """
[[target]]
name = "main"

[target.nocodb]
url = "http://127.0.0.1:8081"
key_env = "NOCODB_TOKEN"

[target.n8n]
url = "http://127.0.0.1:5678"
key_env = "N8N_API_KEY"
cli = "docker exec 'my n8n' n8n"

[target.appsmith]
url = "http://127.0.0.1:8080"
user_env = "APPSMITH_EMAIL"
key_env = "APPSMITH_PASSWORD"
workspace = "My workspace"
"""


class Shell(World):
    """The command line run in the repository, on the fake platforms."""

    def __init__(self, root, capsys):
        super().__init__(root)
        self.capsys = capsys
        self.built_for = []
        (self.root / "platform").mkdir()
        (self.root / "platform/platform.toml").write_text(CONFIG)
        commit(self.root)

    def run(self, *argv, gate=None):
        def build(target):
            self.built_for.append(target)
            return self.tools

        code = cli.main(list(argv), build=build, gate=gate or fake_gate())
        out, err = self.capsys.readouterr()
        return code, out, err

    def captured(self):
        assert self.run("capture", "--target", "main")[0] == 0
        commit(self.root)
        return self

    def change(self, **data):
        (self.root / "platform" / WORKFLOW).write_bytes(
            models.normalise({"name": "record-loan", **data})
        )
        commit(self.root)


@pytest.fixture
def shell(tmp_path, capsys, monkeypatch):
    shell = Shell(tmp_path / "repo", capsys)
    monkeypatch.chdir(shell.root)
    return shell


def test_the_target_is_read_from_platform_toml(shell):
    shell.run("drift", "--target", "main")

    target = shell.built_for[0]
    assert (target.name, target.kind) == ("main", "live")
    assert target.platforms["n8n"].cli == ("docker", "exec", "my n8n", "n8n")
    assert target.platforms["appsmith"].workspace == "My workspace"


def test_capture_exits_0_and_lists_what_changed(shell):
    code, out, _ = shell.run("capture", "--target", "main")

    assert code == 0
    assert WORKFLOW in out


def test_a_refused_capture_exits_1_with_the_reason(shell):
    shell.captured()
    del shell.n8n.on("main").objects[LOAN]

    code, _, err = shell.run("capture", "--target", "main")

    assert code == 1
    assert f"--allow-removal {WORKFLOW}" in err
    assert shell.run("capture", "--target", "main", "--allow-removal", WORKFLOW)[0] == 0


def test_a_platform_error_exits_2(shell):
    shell.n8n.export_error = models.PlatformError("n8n is down")

    code, _, err = shell.run("capture", "--target", "main")

    assert (code, "n8n is down" in err) == (2, True)


def test_an_unexpected_error_exits_2_so_that_it_is_not_read_as_drift(shell):
    shell.n8n.export_error = KeyError("data")

    code, _, err = shell.run("drift", "--target", "main")

    assert (code, "KeyError" in err) == (2, True)


def test_drift_exits_0_on_an_equal_target(shell):
    shell.captured()

    assert shell.run("drift", "--target", "main")[0] == 0


def test_drift_exits_1_on_a_changed_platform_and_lists_the_paths(shell):
    shell.captured().n8n.on("main").objects[LOAN]["nodes"] = 5

    code, out, _ = shell.run("drift", "--target", "main")

    assert (code, WORKFLOW in out, "capture" in out) == (1, True, True)


def test_drift_exits_3_on_a_target_behind_head(shell):
    shell.captured().change(nodes=4)

    code, out, _ = shell.run("drift", "--target", "main")

    assert (code, WORKFLOW in out, "load" in out) == (3, True, True)


def test_load_exits_0_and_passes_the_persons_yes_on(shell):
    shell.captured().change(nodes=4)

    code, out, _ = shell.run(
        "load", "--target", "main", "--yes-live", "main", "--activate", "record-loan"
    )

    assert (code, "workflow/record-loan" in out) == (0, True)
    assert shell.n8n.applies[-1][3] == {"record-loan"}


def test_a_refused_load_exits_1(shell):
    shell.captured().change(nodes=4)

    code, _, err = shell.run("load", "--target", "main")

    assert (code, "--yes-live main" in err) == (1, True)


def test_load_passes_the_named_removals_on(shell):
    shell.captured()
    (shell.root / "platform" / WORKFLOW).unlink()
    commit(shell.root)

    code, *_ = shell.run(
        "load", "--target", "main", "--yes-live", "main", "--destroy", "workflow/record-loan"
    )

    assert (code, shell.n8n.on("main").objects) == (0, {})


def test_a_load_that_did_not_keep_a_setting_exits_1_and_names_the_file(shell):
    shell.captured().change(nodes=4)
    shell.n8n.rewrite = lambda data: {**data, "nodes": 1}

    code, out, _ = shell.run("load", "--target", "main", "--yes-live", "main")

    assert (code, f"not kept: {WORKFLOW}" in out) == (1, True)


def test_a_load_that_left_a_workflow_inactive_exits_1_and_names_it(shell):
    shell.captured().change(nodes=4)
    shell.n8n.loses_activity = True

    code, out, _ = shell.run("load", "--target", "main", "--yes-live", "main")

    assert (code, "left inactive: record-loan" in out) == (1, True)


def test_load_prints_the_notes_of_an_adapter(shell, monkeypatch):
    shell.captured().change(nodes=4)
    apply = shell.n8n.apply
    note = "workflow record-loan could not be activated: n8n answered 400"
    monkeypatch.setattr(
        shell.n8n, "apply", lambda *args: models.Report(apply(*args).applied, (note,))
    )

    code, out, _ = shell.run("load", "--target", "main", "--yes-live", "main")

    assert (code, note in out) == (0, True)


def test_a_missing_gitleaks_exits_2(shell):
    code, *_ = shell.run(
        "capture", "--target", "main", gate=fake_gate(models.PlatformError("install gitleaks"))
    )

    assert code == 2


@pytest.mark.parametrize(
    "config",
    [
        None,
        "[[target]\n",
        "",
        "target = 3",
        '[[target]]\nkind = "test"\n',
        '[[target]]\nname = "main"\nkind = "tset"\n',
        '[[target]]\nname = "main"\n[[target]]\nname = "main"\n',
        '[[target]]\nname = "main"\n[target.appsmit]\nurl = "u"\nkey_env = "K"\n',
        '[[target]]\nname = "main"\n[target.n8n]\nurl = "u"\n',
        '[[target]]\nname = "main"\n[target.n8n]\nurl = "u"\nkey_env = "K"\nverison = "1"\n',
        '[[target]]\nname = "main"\n[target.n8n]\nurl = 5\nkey_env = "K"\n',
        '[[target]]\nname = "other"\n',
    ],
)
@pytest.mark.parametrize("command", ["capture", "drift", "load"])
def test_a_missing_or_malformed_platform_toml_exits_2_with_one_line(shell, config, command):
    file = shell.root / "platform/platform.toml"
    file.unlink() if config is None else file.write_text(config)

    code, out, err = shell.run(command, "--target", "main")

    assert (code, out, len(err.splitlines())) == (2, "", 1)
    assert "platform.toml" in err
    assert shell.built_for == []
    assert list(files_of(shell.root)) in ([], ["platform.toml"])


def test_the_adapters_of_the_targets_platforms_are_built(monkeypatch):
    class Nocodb:
        pass

    monkeypatch.setitem(
        sys.modules, "platform_state.adapters.nocodb", types.SimpleNamespace(NocodbTool=Nocodb)
    )
    platform = models.Platform(url="u", key_env="K")

    tools = cli.build_tools(models.Target("main", platforms={"n8n": platform, "nocodb": platform}))

    assert set(tools) == {"nocodb", "n8n"}
    assert isinstance(tools["nocodb"], Nocodb)
    assert set(cli.build_tools(models.Target("main", platforms={"appsmith": platform}))) == {
        "appsmith"
    }


def test_a_platform_whose_adapter_is_not_there_is_a_setup_error(monkeypatch):
    monkeypatch.setitem(sys.modules, "platform_state.adapters.nocodb", None)
    platform = models.Platform(url="u", key_env="K")

    with pytest.raises(models.PlatformError, match="NocoDB"):
        cli.build_tools(models.Target("main", platforms={"nocodb": platform}))


def test_the_script_runs_by_its_path(tmp_path):
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "drift", "--target", "main"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
    )

    assert (done.returncode, done.stdout, len(done.stderr.splitlines())) == (2, "", 1)
    assert "platform.toml" in done.stderr
