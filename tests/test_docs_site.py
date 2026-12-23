"""The docs site: links that leave docs/ and the choice of `latest`."""

import pytest

from tools.docs_site import hook, publish

BLOB = "https://github.com/o/r/blob/abc"
TREE = "https://github.com/o/r/tree/abc"


@pytest.fixture
def repo(tmp_path):
    for name in ("README.md", "AGENTS.md", "skills/a/SKILL.md", "docs/guide/page.md",
                 "docs/guide/other.md", "docs/bundles/core/README.md", "docs/raw/data.json"):
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x")
    return tmp_path


def rewrite(repo, text, source="docs/guide/page.md", page="docs/guide/page.md"):
    return hook.rewrite_links(text, source, page, repo, "https://github.com/o/r", "abc")


@pytest.mark.parametrize(("link", "expected"), [
    ("other.md#s", "other.md#s"),
    ("#local", "#local"),
    ("https://example.org/x.md", "https://example.org/x.md"),
    ("../../skills/a/SKILL.md#top", f"{BLOB}/skills/a/SKILL.md#top"),
    ("../../AGENTS.md", f"{BLOB}/AGENTS.md"),
    ("../../skills/a/", f"{TREE}/skills/a"),
    ("../bundles/core/", "../bundles/core/README.md"),
    ("../raw/", f"{TREE}/docs/raw"),
    ("../../README.md", "../index.md"),
    ("missing.md", "missing.md"),
    ("../../skills/none.md", "../../skills/none.md"),
])
def test_page_links(repo, link, expected):
    assert rewrite(repo, f"see [t]({link}) now") == f"see [t]({expected}) now"


def test_reference_definitions_are_rewritten(repo):
    assert rewrite(repo, "[a]: ../../AGENTS.md\n") == f"[a]: {BLOB}/AGENTS.md\n"


@pytest.mark.parametrize("text", [
    "`[t](../../AGENTS.md)`",
    "```md\n[t](../../AGENTS.md)\n```\n",
    "  ~~~~\n[t](../../AGENTS.md)\n  ~~~~\n",
])
def test_code_is_left_alone(repo, text):
    assert rewrite(repo, text) == text


def test_link_text_in_backticks_is_still_a_link(repo):
    assert rewrite(repo, "[`AGENTS.md`](../../AGENTS.md)") == f"[`AGENTS.md`]({BLOB}/AGENTS.md)"


def test_home_page_is_the_repository_readme(repo):
    text = "[p](docs/guide/page.md) [a](AGENTS.md)"
    assert rewrite(repo, text, "README.md", "docs/index.md") == f"[p](guide/page.md) [a]({BLOB}/AGENTS.md)"


@pytest.mark.parametrize(("link", "expected"), [
    ("other.md#s", f"{BLOB}/docs/guide/other.md#s"),
    ("../raw/data.json", f"{BLOB}/docs/raw/data.json"),
    ("../bundles/core/", f"{TREE}/docs/bundles/core"),
])
def test_a_link_to_an_unpublished_page_leads_to_github(repo, link, expected):
    unpublished = {"guide/other.md", "raw/data.json", "bundles/core/"}
    text = hook.rewrite_links(f"[t]({link})", "docs/guide/page.md", "docs/guide/page.md", repo,
                              "https://github.com/o/r", "abc", unpublished.__contains__)
    assert text == f"[t]({expected})"


@pytest.mark.parametrize(("version", "tags", "expected"), [
    ("5.0.0", [], True),
    ("5.0.0", ["v5.0.0", "v4.6.0"], True),
    ("5.10.0", ["v5.9.0", "v5.10.0"], True),
    ("4.6.0", ["v5.0.0", "v4.6.0"], False),
    ("5.0.0", ["v5.0.0", "nightly", "v6.0.0-rc1"], True),
])
def test_only_the_newest_release_takes_latest(version, tags, expected):
    assert publish.is_newest(version, tags) is expected


def test_mike_commands_for_the_newest_release():
    assert publish.mike_commands("5.0.0", newest=True, push=True) == [
        ["mike", "deploy", "--push", "--alias-type=copy", "--update-aliases", "5.0.0", "latest"],
        ["mike", "set-default", "--push", "latest"],
    ]


def test_mike_commands_for_an_older_release_leave_latest():
    assert publish.mike_commands("4.6.0", newest=False, push=False) == [
        ["mike", "deploy", "--alias-type=copy", "4.6.0"],
    ]


@pytest.mark.parametrize(("subject", "expected"), [
    ("release: v5.0.0 (main 0ceb90db1234)", "0ceb90db1234"),
    ("chore: release 3.3.0", "v5.0.0"),
])
def test_docs_are_built_from_the_sources_of_the_release(subject, expected):
    assert publish.source_ref("v5.0.0", subject) == expected


@pytest.mark.parametrize("version", ["v5.0.0", "latest", "5.0", "5.0.0; rm -rf /"])
def test_a_version_is_three_numbers(version):
    with pytest.raises(ValueError):
        publish.mike_commands(version, newest=True, push=False)
