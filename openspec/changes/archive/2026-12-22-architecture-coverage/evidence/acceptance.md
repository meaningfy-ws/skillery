# Acceptance: architecture-coverage

## Task 2.11, the measure on a fresh scaffold

Run on 2026-12-22 at `50c70107`, steps of `acceptance-steps.md`, Antora 3.1.14, on a scaffold in a
new temporary folder.

One step is not in `acceptance-steps.md`: after the scaffold, `git init` and one commit in the
temporary project. Without it Antora stops with "Local content source must be a git repository".

| Check | Result |
|---|---|
| Build with headers only, `--log-failure-level=warn` | exit 0, no message |
| Build with the sample rows | exit 0, no message |
| "Unresolved" on the built architecture page | 0 |
| The page shows `DN-1`, `SH-1`, RK-1's measure, and `XC-1` under "Cross-cutting rules" | yes |
| `check_records.py` on the valid set | nothing printed, exit 0 |
| The eight states, one cell changed on a copy each | 8 of 8: the line given, exit 1 |
| The five relations as triples | 5 of 5: `runs_on` `DN-1`, `guarded_by` `XC-1`, `owned_by` `SH-1`, `concerns` `C-1`, `mitigated_by` `XC-1` |

The owner's scenarios, `tests/manual/architecture-coverage.feature`, are not run here.

## Run for the acceptance report

2026-12-22, at `3d104b5c`, run by the lead (agent) on a new scaffold in a temporary folder, steps of
`acceptance-steps.md`. The four scenarios of `tests/manual/architecture-coverage.feature` pass, with
the sample project's rows (RK-1 set to `threat`) and the script run against this repository's schema.
`make check-records` in the scaffold exits 2: the pin v4.6.0 has no schema. The measure is in
`acceptance-report.md`, section 5.

## Verdict

**ACCEPTED** by the owner ("accept architecture-coverage", item 178), 2026-12-22, on close PR #871.

Shown, as in `acceptance-report.md` section 5: 8 of 8 faulty states rejected with the valid set
passing, the 5 new links exported, both site builds with the four new sections and their rows, and
the four scenarios passing.

One demo criterion fails and is accepted with the verdict: `make check-records` in a new project
exits 2 until a release holds the schema (the pin is v4.6.0). The first criterion is accepted as
measured by the script.
