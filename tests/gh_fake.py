"""A recording fake `gh` executable for the hook and check-script tests (INV-3).

`install(tmp_path, scenario)` writes an executable `gh` into `tmp_path/bin` and returns a `GhFake`:
its `env()` puts that folder alone on PATH, its `calls()` lists every argv the fake was run with, so a
test can assert that only reads happened. The fake answers the five calls of `check-handover.py --pr`:

  gh pr view <n> --repo R --json baseRefName,headRefOid,state   -> scenario["pr"]
  gh api --paginate repos/R/pulls/<n>/files          -> scenario["files"] (filename, status)
  gh api -H 'Accept: ...raw' repos/R/contents/<path>?ref=<sha>
                                                     -> scenario["contents"][path], else HTTP 404; on the
                                                        base branch scenario["base_contents"], when given
  gh api repos/R/commits/<sha>                       -> {"parents": [...], "files": [{"filename": f}, ...]}
                                                        from scenario["commits"][sha]; two parents when
                                                        scenario["merges"] lists the sha
  gh api --paginate repos/R/pulls/<n>/commits        -> scenario["commits"] in order (sha, parents)

`scenario["fail"]` true makes every call fail with exit 1 (GitHub unreachable); a text is the error printed.
`scenario["pages"]` true prints the files as `gh --paginate` does, one array per page, one file a page.
"""

import json
from dataclasses import dataclass
from pathlib import Path

import stubs

_FAKE = """
import json, os, sys

scenario = json.loads(open(os.environ["GH_FAKE_SCENARIO"]).read())
with open(os.environ["GH_FAKE_LOG"], "a") as log:
    log.write(json.dumps(sys.argv[1:]) + "\\n")
args = sys.argv[1:]
if scenario.get("fail"):
    print(scenario["fail"] if isinstance(scenario["fail"], str) else "gh: network unreachable", file=sys.stderr)
    sys.exit(1)
if args[:2] == ["pr", "view"]:
    print(json.dumps(scenario["pr"]))
    sys.exit(0)
if args[:1] == ["api"]:
    endpoint = [a for a in args[1:] if a.startswith("repos/")][0]
    if "/pulls/" in endpoint and endpoint.endswith("/files"):
        pages = [[f] for f in scenario["files"]] if scenario.get("pages") else [scenario["files"]]
        print("".join(json.dumps(page) for page in pages))
        sys.exit(0)
    if "/contents/" in endpoint:
        path, ref = endpoint.split("/contents/", 1)[1].split("?ref=", 1)
        contents = scenario["contents"]
        if ref == scenario["pr"]["baseRefName"]:
            contents = scenario.get("base_contents", contents)
        if path in contents:
            sys.stdout.write(contents[path])
            sys.exit(0)
        print("gh: Not Found (HTTP 404)", file=sys.stderr)
        sys.exit(1)
    parents = lambda sha: [{}, {}] if sha in scenario.get("merges", []) else [{}]
    if "/pulls/" in endpoint and endpoint.endswith("/commits"):
        print(json.dumps([{"sha": sha, "parents": parents(sha)} for sha in scenario["commits"]]))
        sys.exit(0)
    if "/commits/" in endpoint:
        sha = endpoint.rsplit("/", 1)[1]
        files = scenario["commits"][sha]
        print(json.dumps({"parents": parents(sha), "files": [{"filename": f} for f in files]}))
        sys.exit(0)
print("gh: unexpected call " + " ".join(args), file=sys.stderr)
sys.exit(1)
"""


@dataclass
class GhFake:
    bin_dir: Path
    log: Path
    scenario: Path

    def env(self) -> dict[str, str]:
        """An environment with the fake `gh` alone on PATH."""
        return stubs.bare_env(
            PATH=str(self.bin_dir), GH_FAKE_SCENARIO=str(self.scenario), GH_FAKE_LOG=str(self.log)
        )

    def calls(self) -> list[list[str]]:
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text().splitlines()]


def install(tmp_path: Path, scenario: dict) -> GhFake:
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    stubs.install(bin_dir, "gh", _FAKE)
    scenario_file = tmp_path / "gh-scenario.json"
    scenario_file.write_text(json.dumps(scenario))
    return GhFake(bin_dir=bin_dir, log=tmp_path / "gh-calls.log", scenario=scenario_file)


def stage_scenario(
    change: str, sha: str, note: str, tasks: str, design: str, last_commit_files=None
) -> dict:
    """A stage PR: ticks tasks.md, adds the note; the head commit changes `last_commit_files`."""
    base = f"openspec/changes/{change}"
    return {
        "pr": {"baseRefName": "develop", "headRefOid": sha, "state": "OPEN"},
        "files": [
            {"filename": f"{base}/tasks.md", "status": "modified"},
            {"filename": f"{base}/handover.md", "status": "added"},
            {"filename": "skills/x/SKILL.md", "status": "modified"},
        ],
        "contents": {
            f"{base}/tasks.md": tasks,
            f"{base}/design.md": design,
            f"{base}/handover.md": note,
        },
        "commits": {
            sha: last_commit_files if last_commit_files is not None else [f"{base}/handover.md"]
        },
    }
