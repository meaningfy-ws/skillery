# Docs owed: harden-checks-and-tests

**No docs owed.** Decided by the lead at acceptance, 2026-12-05, on `develop` at `5d636db`.

The EPIC changed user-facing behaviour (new checks in scaffolded projects, a new artifact type,
the tester's brief), but D-13 put every page it needed inside the build stages, and each landed
with its stage:

| D-13 docs item | Where it is on `develop` |
|---|---|
| Six artifact types | `docs/development/governance.md`, `AGENTS.md` (type table) |
| How to add a rule, a source, a tool | `docs/development/quality.md`, linked from `docs/development/README.md` |
| The list of checks and their owners | `quality/README.md` (task 1.16) |
| README entry point | `README.md`, the row *Find or add an executable check* |
| The import-contract check and its adoption | `project-setup`: `architecture-guardrails.md`, `modernizing-existing-projects.md` (*Adopting the shared checks*, step 3) |
| One `CHANGELOG.md` line per stage | `CHANGELOG.md`, Unreleased (tasks 1.13, 2.7, 3.10) |

`check_contracts.py` is not listed in `quality/README.md` on purpose: that file lists the checks a
project fetches through `make check-quality`, while `check_contracts.py` is rendered by
`scaffold.sh` and runs in `make check-architecture`; `project-setup` documents it.
