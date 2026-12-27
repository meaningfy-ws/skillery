"""Attacks on the docs publishing path: the publisher, the release job and the version list."""

import json
import re
import shutil
import subprocess

import pytest
import yaml

from tests.test_docs_site import (
    ROOT,
    aliases,
    commit,
    deploy,
    git,
    object_id,
    publish_cli,
    published_fixture,  # noqa: F401  (published is a fixture)
    show,
    write,
)
from tools.docs_site import publish

HOSTILE = [
    "",
    "..",
    "../5.1.0",
    "5.1.0/..",
    "5.1.0/../../x",
    "/5.1.0",
    "5.1.0\n",
    "5.1.0 ",
    "-5.1.0",
    "--push",
    "--upload-pack=touch PWNED",
    "$(touch PWNED)",
    "5.1.0;touch PWNED",
    "refs/heads/main",
    "HEAD",
    "5.1.0:docs",
    "5.1.0^{commit}",
    "latest",
    ".git",
]


def refs(repo):
    return subprocess.run(
        ["git", "for-each-ref"], cwd=repo, check=True, capture_output=True, text=True
    ).stdout


def workflow():
    return yaml.safe_load((ROOT / ".github/workflows/releases.yml").read_text())


def playbook():
    return yaml.safe_load((ROOT / "docs/antora-playbook.local.yml").read_text())


def site_in(tmp_path):
    write(tmp_path / "site", {"index.html": "antora"})
    return tmp_path / "site"


@pytest.mark.parametrize("version", HOSTILE)
@pytest.mark.parametrize("action", ["source-ref", "deploy"])
def test_a_hostile_version_changes_nothing(published, tmp_path, action, version):
    before = refs(published)
    extra = [str(site_in(tmp_path))] if action == "deploy" else []
    done = publish_cli(published, action, version, *extra)
    assert done.returncode != 0
    assert done.stdout == ""
    assert refs(published) == before
    assert not list(tmp_path.rglob("PWNED"))


@pytest.mark.parametrize("version", ["5.1.\u0660", "5.1.\uff10", "\u0669.0.0"])
def test_a_version_holds_ascii_digits_only(version):
    """A lookalike of 5.1.0 would get its own folder and, comparing equal, take `latest`."""
    with pytest.raises(ValueError):
        publish.is_newest(version, ["v5.1.0"])


def test_hostile_tag_names_do_not_decide_latest():
    tags = ["v9.0.0;touch", "v9.0.0/../x", "v--force", "v", "v9.0", "x9.0.0"]
    assert publish.is_newest("1.0.0", tags)


@pytest.mark.parametrize(
    "subject",
    [
        "release: (main --output=PWNED)",
        "release: (main HEAD)",
        "release: (main ../../etc)",
        "release: (main 0ceb90db; id)",
        "release: (main 0ceb90db) trailing",
    ],
)
def test_a_commit_subject_cannot_choose_an_arbitrary_ref(subject):
    assert publish.source_ref("v5.0.0", subject) == "v5.0.0"


def test_deploy_touches_only_gh_pages(published, tmp_path):
    main = object_id(published, "main")
    deploy(published, tmp_path, "5.2.0", "antora")
    assert object_id(published, "main") == main
    status = subprocess.run(
        ["git", "status", "--porcelain"], cwd=published, check=True, capture_output=True, text=True
    ).stdout
    assert status == ""
    worktrees = subprocess.run(
        ["git", "worktree", "list"], cwd=published, check=True, capture_output=True, text=True
    ).stdout
    assert len(worktrees.splitlines()) == 1


@pytest.mark.parametrize("name", ["../../escaped", "/tmp/escaped", "<img src=x>"])
def test_a_poisoned_versions_json_is_not_committed(published, tmp_path, name):
    git(published, "checkout", "-q", "gh-pages")
    write(
        published, {"versions.json": json.dumps([{"version": name, "title": name, "aliases": []}])}
    )
    commit(published, "poison")
    git(published, "checkout", "-q", "main")
    before = object_id(published, "gh-pages")
    done = publish_cli(published, "deploy", "5.1.0", str(site_in(tmp_path)))
    assert done.returncode != 0
    assert object_id(published, "gh-pages") == before


def test_a_stale_gh_pages_never_overwrites_the_remote(published, tmp_path):
    clone = tmp_path / "clone"
    git(tmp_path, "clone", "-q", "--branch", "main", str(published), str(clone))
    git(clone, "branch", "gh-pages", "origin/gh-pages")
    for setting in (("core.hooksPath", "/dev/null"), ("commit.gpgsign", "false")):
        git(clone, "config", *setting)
    deploy(published, tmp_path, "5.2.0", "theirs")
    remote = object_id(published, "gh-pages")
    done = publish_cli(clone, "deploy", "5.1.0", str(site_in(tmp_path)), "--push")
    assert done.returncode != 0
    assert object_id(published, "gh-pages") == remote
    assert show(published, "gh-pages:5.2.0/index.html") == "theirs"
    assert aliases(published)[0] == ("5.2.0", ["latest"])


def test_no_workflow_expression_is_pasted_into_a_script():
    scripts = [
        step["run"] for job in workflow()["jobs"].values() for step in job["steps"] if "run" in step
    ]
    assert not [script for script in scripts if "${{" in script]


def test_the_write_token_is_not_left_on_disk_while_third_party_code_runs():
    """checkout stores the token in .git/config; npm packages, Antora and the UI bundle run next."""
    steps = workflow()["jobs"]["docs"]["steps"]
    assert any("npm ci" in step.get("run", "") for step in steps)
    checkout = next(s for s in steps if s.get("uses", "").startswith("actions/checkout@"))
    assert checkout.get("with", {}).get("persist-credentials") is False


@pytest.mark.xfail(strict=True, reason="D-46")
def test_the_ui_bundle_run_by_the_build_is_pinned():
    """A UI bundle carries JavaScript helpers that Antora executes in the job that can push."""
    bundle = playbook()["ui"]["bundle"]
    assert "/HEAD/" not in bundle["url"]
    assert not bundle.get("snapshot")


def test_the_script_published_to_readers_is_pinned():
    mermaid = next(e for e in playbook()["antora"]["extensions"] if "mermaid" in e["require"])
    assert re.search(r"mermaid@\d+\.\d+\.\d+/", mermaid["mermaid_library_url"])


FAKE_DOM = """
const made = []
const element = (tag) => {
  const node = { tag, children: [], appendChild (c) { this.children.push(c); return c },
    set innerHTML (value) { throw new Error('innerHTML used') } }
  made.push(node)
  return node
}
const list = element('ul')
const box = { hidden: true, querySelector: () => list, getAttribute: () => '../..' }
global.document = { querySelector: () => box, createElement: element }
global.fetch = async () => ({ json: async () => JSON.parse(process.argv[2]) })
eval(process.argv[1])
setTimeout(() => console.log(JSON.stringify(made.filter((n) => n.tag !== 'ul'))), 20)
"""


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
def test_the_version_list_puts_data_in_as_text_under_the_site():
    header = (ROOT / "docs/supplemental-ui/partials/header-content.hbs").read_text()
    found = re.search(r"<script>(.*?)</script>", header, re.S)
    assert found
    script = found[1]
    bad = ["<img src=x onerror=alert(1)>", "javascript:alert(1)", "//evil.example"]
    data = json.dumps([{"version": value, "title": value} for value in bad])
    done = subprocess.run(["node", "-e", FAKE_DOM, script, data], capture_output=True, text=True)
    assert done.returncode == 0, done.stderr
    nodes = json.loads(done.stdout)
    assert {node["tag"] for node in nodes} == {"a", "li"}
    links = [node for node in nodes if node["tag"] == "a"]
    assert [link["textContent"] for link in links] == bad
    assert all(link["href"].startswith("../../") for link in links)
