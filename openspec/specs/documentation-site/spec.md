# documentation-site Specification

## Purpose
The documentation of each release is readable on the web: `docs/` published as it is, one version per
release.

## Requirements

### Requirement: The docs folder is published as it is
The documentation site SHALL be built by Antora from `docs/`, with its pages under
`docs/modules/ROOT/pages/`, and `architecture/`. Its menu, `docs/modules/ROOT/nav.adoc`, SHALL be
generated, never hand-written. A link to a file outside these folders, or to a page left out of the
site, SHALL lead to that file on GitHub at the built commit. The home page SHALL be
`docs/modules/ROOT/pages/index.adoc`, whose role list is generated from `bundles.yaml`.

#### Scenario: A link leaves the docs folder
- **WHEN** a published page links to an existing file under `skills/`
- **THEN** the site's link leads to that file on GitHub at the built commit

#### Scenario: A page is added and the menu is not regenerated
- **WHEN** a page is added under `docs/modules/ROOT/pages/` and `nav.adoc` is not regenerated
- **THEN** the drift test fails

### Requirement: Usage reports and rules are not published
The site SHALL leave out `docs/development/usage-reports/` and `docs/rules/`, which stay outside the
pages that Antora reads.

#### Scenario: A link to an unpublished page
- **WHEN** a published page links to a page under `docs/rules/`
- **THEN** the site's link leads to that page on GitHub

### Requirement: Each release publishes its own version
The `releases` workflow SHALL, after it publishes a release, build that release's sources with Antora,
copy the output to the `gh-pages` branch as the folder `<version>/`, add the version to
`versions.json` and deploy the branch to GitHub Pages. `latest` SHALL move only when the version is the
newest release tag. A run with `docs_version` set SHALL rebuild that version and publish no release.

#### Scenario: A new release
- **WHEN** a release that is the newest tag is published
- **THEN** its version is added to the site and `latest` points to it

#### Scenario: An older version is rebuilt
- **WHEN** the workflow runs with `docs_version` set to a version older than the newest tag
- **THEN** that version is rebuilt, `latest` stays, and no release is published

#### Scenario: The 5.1.0 site is kept
- **WHEN** a release is published to a `gh-pages` branch that holds the folder `5.1.0/`
- **THEN** the folder `5.1.0/` is unchanged, and no redirect is written for its page addresses

#### Scenario: A tag without Antora sources
- **WHEN** the version to build is a tag that holds no Antora sources
- **THEN** the documentation job exits 1 and names the tag, and the release stays published

### Requirement: The site build is strict and part of validation
`make build-docs` SHALL build the site with Antora, SHALL fail on a broken link between pages and
SHALL be part of `make validate`. `make lint` SHALL fail on a broken anchor, because Antora passes
one.

#### Scenario: A broken link
- **WHEN** a page under `docs/` holds an `xref` to a missing page
- **THEN** `make build-docs` fails

#### Scenario: A broken anchor
- **WHEN** a page under `docs/` holds an `xref` to an anchor that its target page lacks
- **THEN** `make lint` fails and names the page and the anchor
