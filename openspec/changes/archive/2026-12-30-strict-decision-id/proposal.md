# EPIC: A lowered check needs a real decision id

**Parents:** `assurance-profile`

This is the note of the change, archived in the pull request that makes it.

## Why

The skill `assurance-profile` says that lowering a level needs a decision id (`DEC-n`, `D-n`, `ADR-n`).
`check_profile.py` accepts any value that is not empty, so `decision = "yes"` passes `make check-profile`.

## What changes

`check_profile.py` imports the pattern of `check_test_integrity.py`, the other check that judges an override, and
applies it in the same way: the id may stand inside a longer text (`see ADR-12`). An override that lowers a level without such
an id is a finding, whether `decision` is absent or has another form:
`skillery-conf.toml:3: layers: lowered without a decision id (DEC-n, D-n or ADR-n)`.

## What a project does

Updating the plugin changes nothing in a project. When the project takes the newer files of `scripts/quality/`,
`make check-profile`, and so `make check-all`, fails and names each override to correct: record the decision where the project keeps its decisions,
and write its id in `decision`. A project that numbers its decisions in another way (`MFY-12`, `#123`, `dec-4`)
gives this one an id of the form.

The files go together: without `check_test_integrity.py` beside it, `check_profile.py` stops with exit code 2 and
names the missing file, and so does `make check-setup`. This holds at the Script tier too, where
`check-integrity` itself is off.

## Decision of the owner, 2026-12-30

- **DEC-1** The check requires the form, from now on.

## Left out

- The check does not look whether the id exists in the project's records.
- The `decision` of a style's gate entry keeps its own rule.
