# Modernizing an existing project

The upgrade is a shaped change in the repo's own spine: audit; imagine this repo's ideal target; propose the EPIC (`proposal.md`: appetite, slices,
key decisions, rabbit-holes, no-gos) and the PLAN (`design.md` +
`tasks.md`, the order below), gated by `clarity-gate`; the human approves before any slice lands;
apply in slices; archive into `openspec/specs/`.

## 1. Assess

`scripts/scaffold.sh -p <pkg> -n "<Name>" -a <archetype> --dry-run` writes nothing, prints
`+ create` per missing standard file and `= keep` per present one, and flags an `AGENTS.md` or
`CLAUDE.md` symlink and a `.claude/settings.json` that leaves AI attribution on. Then rate each dimension of `assurance-profile`'s gap rubric as conformant,
partial or missing; a scaffolded repository prints it with `make check-setup RUBRIC=1`.

Carry only detected gaps into the EPIC: a conformant dimension named as a no-go, decision or
finding reads as a constraint.

## 2. Plan: least risk first

1. Pin behaviour: golden files of each public entrypoint's output in `tests/characterisation/`;
   at close each becomes a scenario test or is deleted with a decision id.
2. Additive files that touch nothing (configs, a permissive `.importlinter`, `LICENSE`,
   `CHANGELOG.md`, `.claude/`, CI): one `--skip-existing` run.
3. The spine; the modernization itself is then a change.
4. Agent files: a symlink becomes a regular file, repo content merges into `AGENTS.md`, `CLAUDE.md`
   becomes the pointer, the standard stays global (DEC-12). `.claude/memory/epics/` moves to
   `openspec/changes/` (in flight), `openspec/specs/` (kept truth), `config.yaml`'s `context:`.
5. pyproject normalization, Poetry → uv.
6. Ruff replaces the old linters (lint debt in its own commits); add strict mypy by ratchet (`assets/templates/root/mypy-ratchet.ini`).
7. Tests into tiers with the marker hook and the coverage gate.
8. The `/src` lift, alone, with `git mv`: the highest blast radius.
9. Tighten `.importlinter` to the real contracts until `make check-architecture` passes; violations fixed in their own commits.
10. Pillars: docs, `infra/`, `architecture/model/`, the CD stub, if wanted.

Never mix the `/src` lift with a tooling swap.

## 3. Apply

`--dry-run` before every apply. The default mode prompts per collision, `--skip-existing` only
adds, `--force` only for files you chose to regenerate. Migrations are deliberate edits, one
concern per commit (`meaningfy-git-workflow`).

## Adopting the shared checks

One target per pull request; a target joins `check-quality` in the pull request that makes it
green.

1. Ruff's wider selection in three pull requests, quietest first: `S113`, `DTZ`, `BLE001`; then
   `PT018`, `TID251`; then `PLR0912`, `PLR0913`, `PLR0915`, `PLR2004`. Where one code has over 50
   findings, list the failing files in `[lint.per-file-ignores]` with a comment naming the tracking
   issue, and drop each file when clean. Never `ruff check --add-noqa`: its comments carry
   no reason.
2. `check-makefile`, then `check-layout` (rename the banned files first), then `check-semgrep`. It
   scans every top-level folder with an `__init__.py`; list any other package in `EXTRA_PACKAGES`.
   Where building SPARQL is a folder's job (a query builder, a persistence layer), name the folder in
   `SPARQL_BUILDER_PATHS` with a comment giving the reason: `mfy-sparql-built-from-strings` then only
   reports there. An older `Makefile` takes the variables from `EXTRA_PACKAGES` to `SPARQL_RULE` and
   the `check-semgrep` recipe from the template.
3. The import contracts: fix any contract naming a module that no longer exists (import-linter 2.16
   refuses it), move to the container form, give each `ignore_imports` entry its decision comment
   (a new ADR where none exists).

To upgrade, raise `QUALITY_VERSION` and copy the newer `scripts/quality/` templates in one commit.

`check-setup` reports a model in a root `model` folder: move it to `architecture/model/`, or set
`MODEL_DIR=model` in the `Makefile`. It compares no target, so copy three `Makefile` edits from the
template: add `check-fit` and `records-flip`, and pass `openspec/changes` to `check-records`.

## 4. Verify

After each commit, `make check-all`; never go on while it is red.
