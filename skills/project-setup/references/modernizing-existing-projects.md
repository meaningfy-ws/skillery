# Modernizing an existing project

The upgrade is a shaped change in the repo's own spine: audit; imagine this repo's ideal target; propose the EPIC (`proposal.md`, in slices)
and the PLAN (the order below), gated by `clarity-gate`; the human approves before any slice lands;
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
2. Additive files (configs, a permissive `.importlinter`, `LICENSE`,
   `CHANGELOG.md`, `.claude/`, CI): one `--skip-existing` run.
3. The spine; the modernization is then a change.
4. Agent files: a symlink becomes a regular file, repo content merges into `AGENTS.md`, `CLAUDE.md`
   becomes the pointer, the standard stays global. `.claude/memory/epics/` moves to
   `openspec/changes/` (in flight), `architecture/use-cases/` (use cases), `openspec/specs/` (other
   specs), `config.yaml`'s `context:`.
5. pyproject normalization, Poetry → uv.
6. Ruff replaces the old linters (lint debt in its own commits); add strict mypy by ratchet (`assets/templates/root/mypy-ratchet.ini`).
7. Tests into tiers with the marker hook and the coverage gate.
8. The `/src` lift alone, never with a tooling swap, with `git mv`: the highest blast radius.
9. Tighten `.importlinter` to the real contracts until `make check-architecture` passes; violations fixed in their own commits.
10. Pillars: docs, `infra/`, `architecture/model/`, the CD stub, if wanted.

## 3. Apply

`--dry-run` before every apply. The default mode prompts per collision, `--skip-existing` only
adds, `--force` only for files you chose to regenerate (with `--public` for a public repository, or `ci.yaml`
loses its job `artefacts`). Migrations are deliberate edits, one
concern per commit (`meaningfy-git-workflow`).

## CI of a private repository

The rule is `ci-and-infra.md`'s; `--skip-existing` keeps the old workflows, so apply it by hand, in
one pull request:

1. Sort every job in `.github/workflows/`, on every trigger: keep deployments and quick lint, remove
   the rest. A test only CI ran becomes a target of `make check-all` first.
2. Keep deployments working: drop a removed job from each `needs:`, and give a deployment triggered
   by a removed workflow (`workflow_run`) its own trigger. Keep the build or publish step it needs,
   and move there any artifact or output it took from a removed job.
3. A required check that no longer runs blocks every merge. List them for the default branch with
   `gh api repos/<org>/<repo>/rules/branches/<branch>` and
   `gh api repos/<org>/<repo>/branches/<branch>/protection/required_status_checks`; the owner removes
   the ones that go, before the merge.
4. Write the rule in `AGENTS.md`: copy the line *CI of a private repository* from
   `assets/templates/agentic/AGENTS.md.tmpl`.

## Adopting the shared checks

One target per pull request; a target joins `check-quality` in the pull request that makes it
green.

1. Ruff's wider selection in three pull requests, quietest first: `S113`, `DTZ`, `BLE001`; then
   `PT018`, `TID251`; then `PLR0912`, `PLR0913`, `PLR0915`, `PLR2004`. Where one code has over 50
   findings, list the failing files in `[lint.per-file-ignores]` with a comment naming the tracking
   issue, and drop each file when clean. Never `ruff check --add-noqa`: its comments carry
   no reason.
2. `check-makefile`, then `check-layout` (rename the banned files first), then `check-semgrep`: set
   `EXTRA_PACKAGES` and `SPARQL_BUILDER_PATHS` as the comments of the `Makefile` template say. An older `Makefile` takes the variables from `EXTRA_PACKAGES` to `SPARQL_RULE` and
   the `check-semgrep` recipe from the template.
3. The import contracts: fix any contract naming a module that no longer exists (import-linter 2.16
   refuses it), move to the container form, give each `ignore_imports` entry its decision comment
   (a new ADR where none exists).

To upgrade, raise `QUALITY_VERSION` and copy the newer `scripts/quality/` templates in one commit.

`check-setup` reports a model in a root `model` folder: move it to `architecture/model/`, or set
`MODEL_DIR=model` in the `Makefile`. It compares no target, so copy three `Makefile` edits from the
template: add `check-fit` and `records-flip`, and pass `openspec/changes` to `check-records`.

## Moving to `skillery-conf.toml`

`skillery-conf.toml` replaces `development-style.toml` and `quality-profile.toml`. The move is
recommended, not required: without the new file, the checks read the old ones. Two pull requests, in
this order. A documentation-only repository has no `check-integrity`, `check-profile` or
`setup-rubric.tsv`: skip what concerns them.

1. Bring in the newer scripts:
   - Replace each `*.py` file in `scripts/quality/` with the one of the same name in this skill's
     `assets/templates/quality/`.
   - For a library whose settings have no `archetype` line, add `archetype = "library"` at the top of
     `quality-profile.toml`: without it, the project is read as a product.
   - From the project root, run this skill's `scripts/scaffold.sh -p <package> -n "<project name>"
     --dry-run`, with `-a doc-only` for a documentation-only repository. Copy only the files it lists
     as `+ create scripts/quality/…`, each from the file of the same name in
     `assets/templates/quality/`. Four have another source: `development-styles.tsv` is
     `assets/styles.tsv` and `style-gate.tsv` is `assets/gate.tsv` of the skill `development-style`;
     `assurance-tiers.tsv` is `assets/tiers.tsv` and `assurance-limits.tsv` is `assets/limits.tsv` of
     `assurance-profile`. Leave out the other files it lists: they are the samples, pages and
     workflows of a new project, and in an existing one they can break a check.
   - Replace `scripts/quality/setup-rubric.tsv` with the one of the skill `assurance-profile`
     (`assets/setup-rubric.tsv`), and set `QUALITY_VERSION` in the `Makefile` to the release of
     skillery that the new files come from, for example `v5.6.0`.
   - `check-integrity` reports "gate config changed" for each new or changed file under
     `scripts/quality/`, until a commit message of the branch holds one line per file with a decision
     id (`DEC-n`, `D-n` or `ADR-n`) and the file's whole path, for example
     `DEC-4: scripts/quality/check_style.py`. The id is that of the decision to make this move,
     recorded where the project keeps its decisions.
   - Where the tier is not the style's default and `AGENTS.md` has no `- **Assurance tier:** <tier>`
     line, add it; where the style is not `engineered` and there is no
     `- **Development style:** <style>` line, add that one. The new checks report a missing line.
   - Where an `[[override]]` lowers a level, its `decision` holds an id of the form `DEC-n`, `D-n` or
     `ADR-n`: `check-profile` refuses any other value.
2. Once the first is merged, run `python3 scripts/quality/skillery_conf.py move` and correct each line
   of `AGENTS.md` it names. When every setting is its default, it writes no new file and says so. It
   also names each comment it leaves out: copy those worth keeping.
   In an existing `Makefile` the help texts (after `##`) of `check-port-contracts`, `check-profile`,
   `check-style` and `check-all` can still name the old files, and neither the move nor a check
   reports them: write `skillery-conf.toml` there instead. A `Makefile` from before 5.2.0 has no
   `check-style` target, and the scaffold keeps it so: copy the target from
   `assets/templates/root/Makefile.tmpl` and make `check-all` depend on it.

Do not join the two in one pull request: the skill `stage-check`, the check of a finished delivery
stage, would fail there, because the older guard of the base branch reports the profile as deleted.

## 4. Verify

After each commit, `make check-all`; never go on while red.
