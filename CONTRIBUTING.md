# Contributing to Meaningfy Agent Skills

Thank you for contributing. This page is the entry point; the detail lives in the pages it links to.

## First steps

Clone the repository; if you are external, fork it first and clone your fork:

```bash
git clone https://github.com/meaningfy-ws/skillery        # maintainers
git clone https://github.com/<your-account>/skillery      # external, your fork
```

In the clone, with Python 3.11 or later and Node 23.6 or later (or 22.18 or later in the 22 line) on your machine:

1. `make install`: creates `.venv`, installs the Python requirements and runs `npm ci`.
2. `make lint`: the repository guardrail; run it while editing.
3. `make validate`: lint, the test suite, the mods' tests and the docs build; run it before every PR.
   It leaves out the two tests that install a full environment in a scaffolded project; after a
   change to `scaffold.sh`, the `project-setup` templates, `mutate_changed.py` or the `mutate-changed`
   and `beartype-tests` Make targets run `pytest -m mutation tests/test_mutate_changed.py`.
4. `make bundles`: after a bundle membership, agent frontmatter or `VERSION` change, renders the
   marketplace, `bundles/` and the package version. Commit what it writes; never edit it by hand.
5. `make skill-inventory`: after you add, rename, re-bundle or re-describe a skill, or change its
   facets, rewrites the generated map and tables. Every change also gets its user docs and a line in
   [`CHANGELOG.md`](CHANGELOG.md).
6. To try unreleased work, from your fork or a branch: run `make bundles`, push a throwaway branch,
   install it with `#<branch>` in a scratch config, then delete the branch. Never install from a
   local path ([testing unreleased work](docs/modules/ROOT/pages/development/releasing.adoc#testing-unreleased-work)).
7. Releases are cut by a maintainer, as [`releasing.md`](docs/modules/ROOT/pages/development/releasing.adoc#cutting-a-release)
   describes.

Then read the method, [`docs/development/README.md`](docs/modules/ROOT/pages/development/index.adoc).

## How a change gets in

1. **Raise or pick an issue.** Use the templates in [`.github/ISSUE_TEMPLATE/`](.github/ISSUE_TEMPLATE/):
   **Defect** for a skill or agent that misbehaved, fired wrongly or failed to install; **Request**
   for a new skill or agent. The loop they feed is
   [§7 of the development method](docs/modules/ROOT/pages/development/index.adoc#7-feedback-and-improvement-loop).
2. **Choose the path**, EPIC or direct PR, by the change-path rule in
   [§3 of the development method](docs/modules/ROOT/pages/development/index.adoc#3-lifecycle-skills).
3. **Branch from `develop`** (fork first if you are external) and follow the authoring guide,
   [`docs/development/creating-skills.md`](docs/modules/ROOT/pages/development/creating-skills.adoc). Agents follow
   [`docs/development/agent-template.md`](docs/modules/ROOT/pages/development/agent-template.adoc).
4. **Run `make validate`** until it is green. This local run is the gate: the CI workflow `validate`
   is switched off.
5. **Open a pull request into `develop`** with a conventional-commit title, what changed and why,
   the linked issue, and the before/after on the failure case. Branch naming and PR mechanics are
   in [`meaningfy-git-workflow`](skills/meaningfy-git-workflow).
6. **Review.** A maintainer checks the change against the Definition of Done and merges it.

## When is it done?

When every line of the [Definition of Done](docs/modules/ROOT/pages/development/index.adoc#9-definition-of-done) is true
and `make validate` is green. That is the only checklist; this page has none of its own.

## Tools for the tests of `quality/`

See [`docs/development/quality.md`](docs/modules/ROOT/pages/development/quality.adoc#how-skillery-tests-the-checks):
without the tools (Semgrep, Ruff, ls-lint, checkmake, Vale), their tests skip. Vale is the release
binary on `PATH`; its test fetches the pinned styles into a temporary folder.

## The gate on our own Python

`make validate` runs `make check-own-code`: `ruff check`, then `ruff format --check`, on `tools/`,
`skills/` and `tests/`, then `mypy`, the type check of `tools/`, then the guard on the settings
files. `make install` installs Ruff and mypy; `make format` reformats. Files with known findings are
listed in `ruff.toml`, one key per file. When you clean a listed file, remove its key in the same
change, and give a line that holds a decision id and `ruff.toml`, in a commit message or in the open
change your branch edits. Modules of `tools/` with known type errors are listed in `mypy.ini`, one
section per module: when you clean one, remove its section in the same change, and the decision line
names `mypy.ini`. The detail is in
[`docs/development/quality.md`](docs/modules/ROOT/pages/development/quality.adoc#how-a-file-leaves-the-list).

## Licence

By contributing you agree that your contribution is licensed under the repository's licence
(Apache 2.0), unless your skill carries its own `LICENSE.txt`. Third-party material is attributed in
[`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md).

Be respectful, give constructive feedback, and respect licensing and attribution.
