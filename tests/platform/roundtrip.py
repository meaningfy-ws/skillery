"""`make platform-roundtrip`: capture instance A, load it into the empty B and compare, per platform (D-5).

Run on freshly started instances of `compose.yaml` with PLATFORM_SECRET set. It builds the fixture,
then works only through the command line, in a throwaway repository. PLATFORM_COMPOSE names the
compose command of the instances, so another project name and other ports can be used.
"""

import json
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
CLI = HERE.parents[1] / "skills/platform-realisation/scripts/platform_state/cli.py"
COMPOSE = shlex.split(
    os.environ.get("PLATFORM_COMPOSE", f"docker compose -f {HERE / 'compose.yaml'}")
)
PORTS = {"appsmith": 80, "nocodb": 8080, "n8n": 5678}  # inside the containers
VERSIONS = {"appsmith": "v2.8.3", "nocodb": "2026.12.0", "n8n": "3.6.8"}
DEMO = {
    "key": "Name",
    "rows": [{"Name": "L-01", "Category": "laptop"}, {"Name": "P-01", "Category": "projector"}],
}


def compose(*args: str) -> str:
    return subprocess.run(
        [*COMPOSE, *args], check=True, capture_output=True, text=True
    ).stdout.strip()


def published(service: str, platform: str) -> int:
    return int(compose("port", service, str(PORTS[platform])).rsplit(":", 1)[1])


def settings(fixtures, instance: str) -> str:
    """The target of one instance in `platform.toml`."""
    lines = [f'[[target]]\nname = "{instance}"\nkind = "test"']
    for platform in ("nocodb", "n8n", "appsmith"):
        service = f"{platform}-{instance}"
        lines.append(
            f"[target.{platform}]\n"
            f'url = "http://127.0.0.1:{fixtures.PORTS[instance][platform]}"\n'
            f'internal_url = "http://{service}:{PORTS[platform]}"\n'
            f'version = "{VERSIONS[platform]}"\n'
            f'key_env = "{platform.upper()}_{instance.upper()}_KEY"'
        )
        if platform == "n8n":
            lines.append(f'cli = "docker exec {compose("ps", "-q", service)} n8n"')
        if platform == "appsmith":
            lines.append('user_env = "APPSMITH_EMAIL"')
    return "\n".join(lines) + "\n"


class Repository:
    """The throwaway repository the command line runs in."""

    def __init__(self, root: Path, environment: dict) -> None:
        self.root, self.environment = root, environment

    def git(self, *args: str) -> str:
        command = [
            "git",
            "-C",
            str(self.root),
            "-c",
            "user.name=roundtrip",
            "-c",
            "user.email=r@example.org",
            *args,
        ]
        return subprocess.run(command, check=True, capture_output=True, text=True).stdout

    def commit(self, message: str) -> None:
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)

    def run(self, *args: str) -> tuple[int, str]:
        done = subprocess.run(
            [sys.executable, str(CLI), *args],
            cwd=self.root,
            env=self.environment,
            capture_output=True,
            text=True,
        )
        print(
            f"$ platform_state {' '.join(args)}  -> {done.returncode}\n{done.stdout}{done.stderr}",
            end="",
        )
        return done.returncode, done.stdout


def empty_appsmith(fixtures, instance: str) -> None:
    """Delete the sample application a new Appsmith account holds: with it, the target is not empty (D-8)."""
    client = fixtures.Client(instance, "appsmith")
    client.headers.update({"X-Requested-By": "Appsmith", "Origin": client.url})
    client.call("GET", "/api/v1/users/me")  # sets the XSRF cookie the sign-in needs
    client.call(
        "POST",
        "/api/v1/login",
        {"username": fixtures.EMAIL, "password": fixtures.password()},
        form=True,
    )
    for workspace in client.call("GET", "/api/v1/workspaces/home")["data"]:
        for application in client.call(
            "GET", f"/api/v1/applications/home?workspaceId={workspace['id']}"
        )["data"]:
            client.call("DELETE", f"/api/v1/applications/{application['id']}")


def round_trip(fixtures, scratch: Path) -> list[str]:
    """What failed; empty when every platform came back equal."""
    fixtures.main()
    state = json.loads(fixtures.STATE.read_text())
    environment = {**os.environ, "APPSMITH_EMAIL": fixtures.EMAIL}
    for instance in ("a", "b"):
        suffix = f"{instance.upper()}_KEY"
        environment[f"NOCODB_{suffix}"] = state[instance]["nocodb_token"]
        environment[f"N8N_{suffix}"] = state[instance]["n8n_key"]
        environment[f"APPSMITH_{suffix}"] = fixtures.password()

    # What the person does on a new instance before a load: empty it, and create the n8n connection
    # with this instance's secret.
    empty_appsmith(fixtures, "b")
    n8n = fixtures.Client("b", "n8n")
    n8n.headers["X-N8N-API-KEY"] = state["b"]["n8n_key"]
    n8n.call(
        "POST",
        "/api/v1/credentials",
        {
            "name": "nocodb",
            "type": "nocoDbApiToken",
            "data": {"apiToken": state["b"]["nocodb_token"], "host": "http://nocodb-b:8080"},
        },
    )

    root = scratch / "repo"
    (root / "platform").mkdir(parents=True)
    repo = Repository(root, environment)
    repo.git("init", "-q")
    (root / "platform/platform.toml").write_text(settings(fixtures, "a") + settings(fixtures, "b"))
    repo.commit("config")

    if repo.run("capture", "--target", "a")[0]:
        return ["capture of A"]
    repo.commit("capture of A")
    captured = [path for path in repo.git("ls-files", "platform").split() if "/demo/" not in path]
    for platform in PORTS:
        if not any(path.startswith(f"platform/{platform}/") for path in captured):
            return [f"the capture of A holds nothing of {platform}"]

    # `load` captures B after applying, so what git then shows as changed is what did not come back.
    loaded = repo.run("load", "--target", "b", "--activate", "record-loan")[0]
    changed = [line[3:] for line in repo.git("status", "--porcelain", "-uall").splitlines()]
    if loaded and not changed:
        return [
            "load into B was refused or failed"
        ]  # nothing was captured, so there is nothing to compare
    changed = [path for path in changed if path != "platform/seen.toml"]
    failures = []
    for platform in PORTS:
        differing = [path for path in changed if path.startswith(f"platform/{platform}/")]
        print(f"{platform}: {'differs in ' + ', '.join(differing) if differing else 'equal'}")
        failures += differing
    failures += [path for path in changed if path not in failures]
    if loaded:
        failures.append("load into B")
    repo.commit("loaded into B")
    if repo.run("drift", "--target", "b")[0]:
        failures.append("drift of B")

    (root / "platform/demo").mkdir()
    (root / "platform/demo/Items.json").write_text(json.dumps(DEMO))
    for expected in (len(DEMO["rows"]), 0):
        code, out = repo.run("demo", "--target", "b")
        if code or f"Items: {expected} rows added" not in out:
            failures.append(f"demo did not add {expected} rows")
    return failures


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="platform-roundtrip-") as scratch:
        # The keys of the instances stay in this folder and leave with it.
        os.environ["PLATFORM_STATE"] = str(Path(scratch) / "state.json")
        sys.path.insert(0, str(HERE))
        import fixtures

        fixtures.PORTS = {
            instance: {
                platform: published(f"{platform}-{instance}", platform) for platform in PORTS
            }
            for instance in ("a", "b")
        }
        failures = round_trip(fixtures, Path(scratch))
    print(f"round trip FAILED: {'; '.join(failures)}" if failures else "round trip passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
