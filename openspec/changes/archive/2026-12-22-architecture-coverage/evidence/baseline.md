# Baseline, 2026-12-22, at `7d75a703`, before any change

Run once from the worktree by the planner, with `.venv` (Python 3.14.3, LinkML 1.11.1). CI pins
LinkML 1.12.1; the eight states below were run on 1.12.1 (`spike.md#environment`).

## The check and its tests as they are

```text
$ .venv/bin/python -m pytest tests/test_check_records.py tests/test_render_records.py -q -n auto
42 passed in 10.19s
$ .venv/bin/python skills/project-setup/assets/templates/quality/check_records.py \
    tests/fixtures/sample-project/architecture quality/architecture-records/records.yaml
(no output)
exit 0
```

`make lint` passes; the `architecture` skill's prose (body plus references) is 24,120 bytes of
24,576.

## Eight states

The states of the proposal's Success measure, on the unchanged check. The set used is the fixture plus the new columns, one node row, one stakeholder row and filled
cells: the set that must pass after the change.

| Input | What the unchanged check prints |
|---|---|
| The fixture as it is (RK-1 present, with no priority and no measure) | nothing, exit 0 |
| The valid extended set | nine lines, exit 1: `Additional properties are not allowed`, for `owned_by`, `priority` (DR-5), `guarded_by` (CT-1), `runs_on` (C-1), `concerns`, `kind`, `measure`, `mitigated_by`, `priority` (RK-1) |
| Each invalid state that fills the seeded cell (`runs_on` naming no node, and so on) | the same nine lines, exit 1 |
| `nodes.csv` or `stakeholders.csv` with a bad row | nothing about them: the check skips a file it does not know |
| `render_records.py` on the valid extended set | exit 1, nothing written |

So the unchanged check tells none of the eight states from the valid set: **0 of 8**. A count of
"lines that name the table, the record and the field" would mislead: the old check names them for
the valid set too. The measure therefore asks for exactly one line, and for a silent valid set.
