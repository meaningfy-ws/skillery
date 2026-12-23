# Releasing skillery

How this repository releases, and where people install from. The general release method (SemVer,
GitFlow release branches, changelog) is the `meaningfy-release` skill's; this page is skillery's own
convention on top of it.

## The convention

| Branch | Holds | Who writes it | Installable? |
|---|---|---|---|
| `develop` | the sources: `skills/`, `agents/`, `bundles.yaml`, docs, tools; work in progress included | feature PRs | **no**: unreleased work, though claude.ai reads it (below) |
| `release/X.Y.Z` | the release being stabilised (version bump, dated CHANGELOG) | the maintainer | no |
| `main` | the released sources, one merge per release | release PRs | no |
| **`releases`** | each released tree with its generated `bundles/`, minus work in progress; one commit per release, tagged `vX.Y.Z` | only `.github/workflows/releases.yml` | **yes, the only install source** |

- **Install only from `releases`.** Claude Code and `npx skills add` both read
  `meaningfy-ws/skillery#releases`. A marketplace added without `#releases` tracks `develop` and
  picks up unreleased work: re-add it. claude.ai (Claude Desktop) has no branch field and reads the
  default branch, `develop`, so `develop` must always carry a valid `bundles/` tree.
- **`bundles/` is committed everywhere and never hand-edited.** `make bundles` generates it as
  relative symlinks into `skills/` and `agents/` plus one `.claude-plugin/plugin.json` per bundle
  (claude.ai's sync, used by Claude Desktop, needs the `plugin.json`); commit the result. On
  `releases` the workflow replaces each symlink with a real copy and refuses a tree that still holds
  one, so an install works on Windows with default git settings (#176).
- **Release tags live on `releases`.** `vX.Y.Z` points at the release commit on `releases`, the tree
  people install, so `meaningfy-ws/skillery#vX.Y.Z` pins one exact release. The workflow creates the
  tag; nobody tags by hand. (Releases up to `v3.3.0` were tagged on `main`.)
- **Only released items ship.** A skill or agent listed in no bundle is work in progress and is
  left out of the `releases` tree (`python -m tools.bundle_gen unreleased`).
- **The version is visible.** Each bundle's `plugin.json` carries `VERSION`, so `/plugin` shows the
  release number, and a release is a new version for every installed bundle.
- **`releases` is append-only.** Never edit, rebase or force-push it; installed marketplaces update
  with `/plugin marketplace update`.

## Cutting a release

1. From an up-to-date `develop`, branch `release/X.Y.Z` (MINOR for additions, MAJOR when users must
   act, PATCH for fixes).
2. Set `VERSION` to `X.Y.Z`, set `version:` in `hooks.yaml` to match, run `make bundles` (it writes
   the version into `.claude-plugin/marketplace.json`,
   `package.json` and the `QUALITY_VERSION` pin of
   `skills/project-setup/assets/templates/root/Makefile.tmpl`), and turn `## [Unreleased]` into `## [X.Y.Z] - <date>` under a fresh empty
   `## [Unreleased]`.
3. `make validate`; open the PR `release/X.Y.Z` → `main`; merge it when CI is green.
4. The merge runs `releases.yml`: it appends the release commit to `releases`, tags it `vX.Y.Z` and
   publishes the GitHub Release from the CHANGELOG section. Check the run is green.
5. Check the install: in a scratch `CLAUDE_CONFIG_DIR`, `claude plugin marketplace add
   meaningfy-ws/skillery#releases`, install each bundle, and `claude plugin details` lists exactly
   its `bundles.yaml` members.
6. Back-merge `main` → `develop` by PR; delete `release/X.Y.Z`.

If the `publish` job fails, fix the cause on `main` and re-run it by hand (`workflow_dispatch`, with
`docs_version` empty); it skips a version whose tag already exists. For a failed docs job, see
[The documentation site](#the-documentation-site).

## The documentation site

`docs/` is published as it is to <https://meaningfy-ws.github.io/skillery/>, one version per release,
with a version switcher and `latest` on the newest release. The home page is `docs/index.md`, whose
role list is generated (`make skill-inventory`); a link to a file outside `docs/` leads to that file
on GitHub at the released commit.
`mkdocs.yml` holds the site config and no navigation: the folders give it.

- **Left out of the site:** `docs/development/usage-reports/` (they name a machine) and `docs/rules/`.
  A link to them leads to GitHub. To change the list, edit `exclude_docs` in `mkdocs.yml`, the one
  place that decides it, and this line.
- **Publishing** is part of `releases.yml`: after a release, the `docs` job builds that release's
  sources with [MkDocs](https://www.mkdocs.org/) and adds the version to the `gh-pages` branch with
  [mike](https://github.com/jimporter/mike); the `pages` job deploys the branch. If either fails,
  the release itself stands: use *Re-run failed jobs* on that run, or rebuild the version. A plain
  *Run workflow* finds the version released and builds no docs.
- **Rebuild a version:** Actions → `releases` → *Run workflow* on `main`, with `docs_version` set to
  `X.Y.Z`. It publishes no release. It uses that release's pages with `main`'s site config; `latest` moves only for the newest
  release. A release made before the site existed may fail the strict build on its own links.
- **Locally:** `make build-docs` writes `.gates/site/`; `mkdocs serve` previews it. The build is strict (a
  broken link or anchor fails) and is part of `make validate`.
- **Repository settings, once:** Pages → *Build and deployment* → Source = **GitHub Actions**;
  Environments → `github-pages` → allow deployment from the `main` branch (only the default branch,
  `develop`, is allowed at first).

## Testing unreleased work

Run `make bundles`, push a throwaway branch, install it with `#<branch>` in a scratch config, then delete
the branch. Never install from a local path: a local marketplace does not load the bundles' agents.
