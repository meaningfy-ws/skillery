"""In-memory platforms and a throwaway repository for the service tests of `platform_state`."""

import json
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/platform-realisation/scripts"))

from platform_state import models, port, secrets  # noqa: E402

KINDS = {"appsmith": "application", "n8n": "workflow", "nocodb": "table"}


class _NoScanner:
    """Stands in for `gitleaks`: it finds nothing, or cannot run when `error` is given."""

    def __init__(self, error=None):
        self.error = error

    def require(self):
        if self.error:
            raise self.error

    def scan(self, folder):
        self.require()


def FakeGate(error=None):
    """The real name and URL rules, with the scanner stood in."""
    return secrets.Gate(_NoScanner(error))


def connections_table(*rows):
    """`connections.md` as D-12 writes it; `rows` holds (platform, name, type)."""
    head = "# Connections\n\n| platform | name | type |\n| --- | --- | --- |\n"
    return (
        head + "".join(f"| {platform} | {name} | {kind} |\n" for platform, name, kind in rows)
    ).encode()


@dataclass
class State:
    """What one target holds on one platform."""

    objects: dict = field(default_factory=dict)  # path under the platform's folder -> data
    connections: dict = field(default_factory=dict)  # name -> type
    active: set = field(default_factory=set)


class FakeTool(port.PlatformTool):
    """One platform that keeps what is applied, unless a test tells it to misbehave."""

    def __init__(self, platform, version="1"):
        self.platform = platform
        self.running = version
        self.targets: dict[str, State] = {}
        self.applies: list[tuple] = []
        self.export_error = None
        self.apply_error = None
        self.rewrite = None  # change to the data of each applied object, as a platform would
        self.loses_activity = False

    def on(self, target_name):
        return self.targets.setdefault(target_name, State())

    def export(self, target):
        if self.export_error:
            raise self.export_error
        state = self.on(target.name)
        files = {
            f"{self.platform}/{path}": models.normalise(data)
            for path, data in state.objects.items()
        }
        if state.connections:
            files["connections.md"] = connections_table(
                *((self.platform, name, kind) for name, kind in sorted(state.connections.items()))
            )
        if self.platform == "n8n":
            files["n8n/active.json"] = models.normalise(sorted(state.active))
        return models.Snapshot(files)

    def _wanted(self, snapshot):
        return {
            path.removeprefix(f"{self.platform}/"): json.loads(content)
            for path, content in snapshot.files.items()
            if path not in ("n8n/active.json", "connections.md")
        }

    def destructive(self, target, snapshot):
        gone = set(self.on(target.name).objects) - set(self._wanted(snapshot))
        return {f"{KINDS[self.platform]}/{Path(path).stem}" for path in gone}

    def apply(self, target, snapshot, destroy, activate):
        self.applies.append((target.name, snapshot, set(destroy), set(activate)))
        if self.apply_error:
            raise self.apply_error
        state = self.on(target.name)
        wanted = self._wanted(snapshot)
        if self.rewrite:
            wanted = {path: self.rewrite(data) for path, data in wanted.items()}
        state.objects = wanted
        names = {Path(path).stem for path in wanted}
        kept = set() if self.loses_activity else state.active
        state.active = (kept | set(activate)) & names
        return models.Report(tuple(f"{KINDS[self.platform]}/{name}" for name in sorted(names)))

    def version(self, target):
        return self.running


def git(root, *args):
    command = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.org", *args]
    return subprocess.run(command, check=True, capture_output=True, text=True).stdout


def make_repository(root):
    root.mkdir(exist_ok=True)
    git(root, "init", "-q")
    (root / "README.md").write_text("fixture\n")
    commit(root)
    return root


def commit(root):
    git(root, "add", "-A")
    git(root, "commit", "-q", "--allow-empty", "-m", "test: state")


def files_of(root):
    """Every file under `platform/`, by its path relative to that folder."""
    folder = root / "platform"
    return {
        p.relative_to(folder).as_posix(): p.read_bytes()
        for p in sorted(folder.rglob("*"))
        if p.is_file()
    }
