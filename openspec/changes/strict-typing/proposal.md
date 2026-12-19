# EPIC: Strict types as a gate, one checker, one line per error

**Parents:** seed `inputs/seeds/handover.md` G1, WP 1, WP 9; capabilities `lean-project-templates`, `quality-checks`
**Starts after:** none

## Why

A scaffolded project accepts a function with no annotations: `mypy.ini.tmpl` has no `strict` and
no Pydantic plugin, `make typecheck` skips `tests/`, and the builder meets a type error only at the
task gate (G1, DEC-10). Errors print over several lines; pyright at `basic` gives a second answer.

## Appetite

**SMALL.** The scaffold's type check, in four templates, a ratchet asset, two `project-setup`
references (net -7 bytes, D-8) and one Semgrep rule; a spike and a measurement beside it.

## Solution outline

The outcomes are the decisions below. Reading load: the builder gains one narrow-check command,
silent when green; the reviewer loses type defects; checker and lead unchanged.

| Success measure | Inputs | Baseline | Not reached by |
|---|---|---|---|
| Fresh skeleton passes `make check-all` | product, library | passes, loose config | relaxing a strict flag |
| Unannotated function fails `make typecheck`, one error line | one-function module | passes today | counting other output |
| Spike names the checker to pin | two repositories | none | speed alone |
| Tokens per delivery stage | `session-retrospective`, one EPIC | taken here; after by `rules-to-checks` | dropping a check or review |

## Key decisions

- **DEC-1** The mypy template is the seed's WP 1 block plus the no-src lines (`design.md` D-1).
  Because: G1; one line per error is the cheapest signal.
- **DEC-2** `make typecheck` covers the package and `tests/`; test functions may stay unannotated.
- **DEC-3** Pyright stays only for Serena, at `off`. Because: the implementer reads Serena after each
  edit; without the table pyright runs at `standard`. Not: `strict`, two checkers disagreeing (Q1, adopted).
- **DEC-4** The type check reaches the builder through the `AGENTS.md.tmpl` Narrow checks row only.
  Because: briefs take narrow checks from it; the `test-strategy` ladder is core (Q2, adopted; RISK-6 accepted).
- **DEC-5** Ruff selects `PGH003`, `ANN401`; `mfy-suppression-without-reason` covers `type: ignore`.
- **DEC-6** Generated Python is typed by its generator or excluded by an override citing a decision
  id (a `mypy.ini.tmpl` comment; none is generated today).
- **DEC-7** Existing repositories adopt by ratchet; the list only shrinks (`design.md` D-7); the
  shrink check is `integrity-guard`'s.
- **DEC-8** The ty spike reports only; mypy is pinned here either way; a switch is a later change
  the owner decides (Q3).
- **DEC-9** The token baseline is taken first, numbers only; stage 2 does not merge without it (Q4).
- **DEC-10** The failure case is seed gap G1 (brief decision 7).

## Rabbit-holes

- Typing every third-party test package; a ratchet guard script; a migration to ty.
- Shared files, the second to land rebases: `Makefile.tmpl` (only the `typecheck` recipe; `CHECKS`
  is `assurance-profile`'s), `modernizing-existing-projects.md` (`conformance-and-drift`),
  `AGENTS.md.tmpl` (`assurance-profile`), `pyproject.toml.tmpl`
  (`contracts-in-code`, `mutation-on-changed-code`), skeleton `tests/conftest.py` (`test-setup-lanes`).

## No-gos

- mypy in pre-commit; a second type verdict; a switch to ty; a tier rule; a paid scenario run.
- Edits to `meaningfy-core`, to the bodies of `cosmic-python/SKILL.md` and `epic-delivery/SKILL.md`,
  or to the builder brief template; `beartype` and CrossHair.
- TypeScript; CI changes; a new lens or role; formal verification; bundle moves.

---

## What Changes

- Files: `tasks.md`.

## Capabilities

### New Capabilities

### Modified Capabilities
- `lean-project-templates`: strict types, one checker, the narrow-check row, the ratchet.
- `quality-checks`: a `type: ignore` names its code and a reason.

## Impact

- Repositories scaffolded or upgraded after the release.
