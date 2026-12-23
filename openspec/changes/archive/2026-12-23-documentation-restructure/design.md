# Design: documentation restructure

Written after delivery; it describes what is on `develop`. The EPIC is [`proposal.md`](proposal.md).

## Records touched

None.

## Decisions

### D-1 Generated blocks inside hand-written pages
`tools/skill_inventory.py` rewrites only the text between `GENERATED` markers; a missing page is
expected from a skeleton, so the drift check fails it. So the prose stays hand-written (DEC-2).

### D-2 What a bundle page reads
Bundles from `bundles.yaml`; skills, agents and workflows from their own files; dependencies from
`dependencies.yaml`, by the entry's `bundle` key or else by the names in `used_by`. An entry that
names no bundle, skill or agent appears on no page (#918).

### D-3 Publish `docs/` as it is
MkDocs with mike; a hook (`tools/docs_site/hook.py`) turns links that leave the published pages into
GitHub links at the built commit (DEC-5, DEC-6).

### D-4 A version is built from its release's sources with today's tooling
`releases.yml` takes the release's source commit and copies `main`'s `mkdocs.yml` and
`tools/docs_site/` over it. `tools/docs_site/publish.py` moves `latest` only for the newest tag.

### D-5 Docs packages are pinned apart
`requirements-docs.txt`, not installed by the `publish` job.

## Invariants

None was stated before delivery. The one the tests hold: a generated block equals the generator's
output (`tests/test_skill_inventory.py`, the drift check).

## Error matrix

| Case | What happens |
|---|---|
| Broken link or anchor in `docs/` | The strict build fails `make validate` |
| Bundle with no page, or a page without its markers | Generation or the drift check fails |
| The `docs` or `pages` job fails | The release stands; re-run the failed jobs, or rebuild with `docs_version` |

## Risks

Recorded at delivery (#928), none accepted through a decision round:

- **RISK-1** Material for MkDocs reaches end of life on 5 May 2027.
- **RISK-2** `mdx_truly_sane_lists` has had no recent release.
- **RISK-3** The `validate` workflow is disabled, so the gates ran locally only.
