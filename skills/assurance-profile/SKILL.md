---
name: assurance-profile
description: "Use to choose or change a project's assurance tier (Script, Standard, Critical) and its overrides in skillery-conf.toml: which checks block, report or are off. Not scaffolding (project-setup)."
license: Apache 2.0
metadata:
  purpose: software-development
  area: coding
  subject: python
  type: policy
  stage: build
  maturity: experimental
---

# Assurance Profile

A project takes one tier, and the tier decides, per check, whether it is off, advisory (runs,
reports, never blocks) or enforced (blocks). The tier sits beside the archetype (product, library,
doc-only), which decides the file layout.

## Where the facts live

- Levels per tier and per check: `assets/tiers.tsv`, one row per concept. Nowhere else.
- The five questions and the tier they give: `assets/questions.tsv`.
- The profile: the `tier`, `archetype` and `[[override]]` keys of `skillery-conf.toml` at the
  repository root (`quality-profile.toml` in a repository not yet moved). An absent key means its
  default; write `tier` only when it differs from the style's, `archetype` only for `library`. An
  override has `check` (an id of `scripts/quality/assurance-tiers.tsv`), `level`, `reason` and, when
  it lowers, `decision`.

Never copy a level or a question into another file; point here.

## Orders

Levels: `off < advisory < enforced`. Tiers: `script < standard < critical`. The default tier is the
`default_tier` of the repository's development style (`development-style`, `assets/styles.tsv`);
`engineered`, also the reading with no recorded style, gives Standard.

## Rules

1. Raising a level is always allowed; lowering one needs a decision id (`DEC-n`, `D-n`, `ADR-n`).
2. A Script project is re-assessed at its second EPIC, its first dependant or its first deployment.
3. No tier skips the done statement: in Script the person states one `Done when:` line before the
   agent starts, and the agent repeats it in its first reply and in the pull request body.
4. Overrides are for single checks; a project with more than three is in the wrong tier.

## Effective level

A check's level is its override's `level` in `skillery-conf.toml`, else the tier's column in
`tiers.tsv`.

## Changing a level

Edit the override in `skillery-conf.toml`, or in `quality-profile.toml` in a repository not yet moved
(with `reason`, and `decision` when it lowers), then move the target between `CHECKS` and `ADVISORY` in the `Makefile` by hand; `check-profile` catches
drift between the two.

## Adding a check

One row in `tiers.tsv`, one target in `Makefile.tmpl` and, when the check ships a script, one
install line in `scaffold.sh`. Row order is list order, so place the row where it should run.

The integrity guard's rules are `scripts/quality/check_test_integrity.py`'s constants; lowering a
level needs a decision id.

## Conformance and setup drift

Two targets in a scaffolded project read this skill's data; neither restates a row:

- `make check-profile` runs `scripts/quality/check_profile.py`: it compares the effective levels
  (`tiers.tsv`) and the config floors (`limits.tsv`) with `CHECKS` and the config files, one
  `file:line: what: reason` line per finding. It is in `CHECKS` at every tier.
- `make check-setup` compares the repository with the release manifest and prints one line per
  drift; it gates nothing. `RUBRIC=1` prints the gap rubric, `assets/setup-rubric.tsv`.

## Common mistakes

- Lowering a level without a decision id.
- Copying levels into prose, a template or a test, instead of reading `tiers.tsv`.
- Taking `--minimal` for the Script tier: it is a different thing and gets no tier.

## Boundary & Related Skills

**Owns:** the tiers, their levels per check, the five questions, the profile's rules.
**Delegates:** scaffolding, the flag, the interview and the templates → `project-setup`; the stage
loop and its gates → `epic-delivery`; what a test must prove → `test-strategy`; the stage verdict →
`stage-check`; the plan's readiness → `clarity-gate`.
**Owns also:** the gap-assessment rubric, as data. **Delegates:** the modernisation sequence → `project-setup`.
**Related:** `project-setup`, `epic-delivery`, `test-strategy`, `stage-check`, `clarity-gate`.
