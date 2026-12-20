# EPIC: Hypothesis profiles per lane and a characterisation lane

**Parents:** seed `inputs/seeds/handover.md` WP 5, WP 7, gaps G5, G7; initiative coding-contracts, EPIC 2 of 9
**Starts after:** none

## Why

G5: the scaffold's `tests/conftest.py` registers no Hypothesis profile, so every run uses 100
random examples: a full gate can fail once and pass on re-run with no change, and the builder's
loop pays 100 examples per property. Rule 10 asks for derandomised runs; nothing gives them.

G7: a modernisation pins no behaviour beyond a smoke harness for a repository without tests; a
refactor slice can change an entrypoint's output where the old suite never looked.

## Appetite

`SMALL`: the scaffold's test setup, in a few templates and two references; lanes, marker hook and
gate ladder reused as they are.

## Kind

general

## Solution outline

- Profiles in `tests/conftest.py`: `dev` (25, default), `gate` (100, derandomised) passed by
  `make test`, `tester` (1000) passed by the tester; by flag, never by environment.
- A `characterisation` marker from `tests/characterisation/` and a lane `make test-characterisation`;
  `make test` runs the pins, the fast lanes do not.
- A modernisation pins first: golden files (recorded outputs a test compares with) of each public
  entrypoint on fixed inputs; at the close each becomes a scenario test or is deleted with a
  decision id.

| Measure (fresh scaffold, one property) | Today | Target | Not reached by |
|---|---|---|---|
| Examples of two `make test` runs | differ | the same 100 | an environment seed, fewer properties |
| Examples per property, bare and `test-fast` | 100 | 25 | lowering `gate` |
| A modernisation's first step | smoke harness, repos without tests | the pin, every repo | skipping an entrypoint |

Reading (economy rule 5): the tester's brief gains one clause and a modernisation one plan step;
builder, reviewer, checker and lead read nothing new.

## Key decisions

- **DEC-1** The failure case is G5 and G7 (brief, decision 7).
- **DEC-2** The seed's three profiles, each `deadline=None`. Because: a deadline fails a slow,
  correct property on a loaded machine.
- **DEC-3** The conftest loads `dev`; only `make test` passes a flag; the tester passes `tester`.
  Because: the narrow check is a bare run with no lane flag (`inputs/qa.md` F-7). So: `test-fast`,
  `test-changed`, `test-control.mk` unchanged.
- **DEC-4** The marker follows the folder; `make test` runs the pins; `CHECKS` unchanged. So: the
  scaffold creates no `tests/characterisation/`.
- **DEC-5** The pin is step 1 of the modernisation plan, replacing the smoke-harness sentence.
  Because: the Poetry-to-uv step can move dependency versions, and so behaviour.
- **DEC-6** Golden files are plain files and asserts; no snapshot library. Because: an update mode
  rewrites every pin in one command (G2's gaming case).
- **DEC-7** No budget exemption: each skill's edits delete at least what they add (brief, 10, 11).
  So: the profiles are explained in the conftest; net bytes in `design.md` D-4, D-5.
- **DEC-8** Rule 10 names `make test` for derandomised runs; CHK-5 of `test-strategy` is not
  edited (brief, 12).
- **DEC-9** The tester's brief names `--hypothesis-profile=tester`; no `SKILL.md` body grows.
- **DEC-10** Proof by pytest probes that scaffold a repository; no scenario run, no `.feature`.
  Because: templates and a brief clause change, no agent decision.

## Rabbit-holes

- A recording harness per kind of entrypoint; health-check settings per profile.

## No-gos

- Migrating earlier scaffolds (`conformance-and-drift`); a snapshot library; a profile chosen by
  environment.
- Edits to `CHECKS`, CI templates, `test-control.mk`, `scaffold.sh`, `test-strategy`, any `SKILL.md`.
- The brief's initiative no-gos.

---

## What Changes

- `project-setup`: templates `tests/conftest.py`, `root/pytest.ini`, `root/Makefile.tmpl`;
  references `modernizing-existing-projects.md`, `testing-setup.md`.
- `cosmic-python` testing checklist rule 10; `epic-delivery` tester brief.
- `tests/test_project_setup_templates.py` and its lane fixture.

## Capabilities

### New Capabilities

### Modified Capabilities

- `lean-project-templates`: the profile per lane; the characterisation lane.

## Impact

Shared files and the prose budget: `design.md` RISK-1, RISK-2.
