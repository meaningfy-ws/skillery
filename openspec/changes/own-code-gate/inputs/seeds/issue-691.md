# Issue 691: [request] test and refactor the existing scripts to Meaningfy coding practice and clean architecture

https://github.com/meaningfy-ws/skillery/issues/691

## The job

Bring the repository's existing scripts (`tools/` and the skills' `scripts/`) up to Meaningfy coding practice and the layering of `cosmic-python`.

## The failure case

New scripts are now required to follow Meaningfy coding practice and clean architecture. The existing ones were written before that rule and are not known to meet it, and their tests are not known to cover their logic.

## Scope

1. Survey: for each script, record whether it has tests for logic that can break, and whether its layers (models, adapters, services, entrypoints) are separated.
2. Test first: add the missing tests, characterising current behaviour before any change.
3. Refactor: change structure only, behaviour unchanged, one script per PR.

## Not in scope

New features, behaviour changes, and the scripts of any EPIC in flight (those follow the rule from the start).

## Method

Shape as an EPIC (it moves no skill boundary but touches many files); reuse `working-effectively-with-legacy-code` and `refactoring` for the characterisation and refactor steps.
