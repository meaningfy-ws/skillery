# documentation-site Specification

## Purpose
The documentation of each release is readable on the web: `docs/` published as it is, one version per
release.
## Requirements
### Requirement: The docs folder is published as it is
The documentation site SHALL be built from `docs/` by MkDocs as configured in `mkdocs.yml`, with no
hand-written navigation. A link to a file outside `docs/`, or to a page left out of the site, SHALL
lead to that file on GitHub at the built commit. The home page SHALL be `docs/modules/ROOT/pages/index.adoc`, whose role
list is generated from `bundles.yaml`.

#### Scenario: A link leaves the docs folder
- **WHEN** a published page links to an existing file under `skills/`
- **THEN** the site's link leads to that file on GitHub at the built commit

### Requirement: Usage reports and rules are not published
The site SHALL leave out `docs/development/usage-reports/` and `docs/rules/`, listed once in
`exclude_docs` of `mkdocs.yml`.

#### Scenario: A link to an unpublished page
- **WHEN** a published page links to a page under `docs/rules/`
- **THEN** the site's link leads to that page on GitHub

### Requirement: Each release publishes its own version
The `releases` workflow SHALL, after it publishes a release, build that release's sources with the
site configuration and tooling of `main`, add the version to the `gh-pages` branch with mike and deploy
the branch to GitHub Pages. `latest` SHALL move only when the version is the newest release tag. A run
with `docs_version` set SHALL rebuild that version and publish no release.

#### Scenario: A new release
- **WHEN** a release that is the newest tag is published
- **THEN** its version is added to the site and `latest` points to it

#### Scenario: An older version is rebuilt
- **WHEN** the workflow runs with `docs_version` set to a version older than the newest tag
- **THEN** that version is rebuilt, `latest` stays, and no release is published

### Requirement: The site build is strict and part of validation
`make build-docs` SHALL fail on a broken link or anchor and SHALL be part of `make validate`.

#### Scenario: A broken link
- **WHEN** a page under `docs/` links to a missing file
- **THEN** `make build-docs` fails

