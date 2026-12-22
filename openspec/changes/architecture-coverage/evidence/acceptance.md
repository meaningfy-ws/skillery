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
