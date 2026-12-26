# Comparison: stage 1

## Mutation runs (D-3)

Where coverage sees none of a script's lines, the mutation run takes its place.

| Task | Script under `skills/` | Command | Mutants | Killed | Survived | Skipped | Errored | Time |
|---|---|---|---|---|---|---|---|---|
| 1.3 | `product-discovery/assets/template/scripts/prepare_model.py` | D-3's (D-11), `--tests tests/test_prepare_model.py`, before the cleaning | 488 | 273 | 51 | 159 (`ty`) | 5 | 1,733 s |

Task 1.3: coverage with `tests/test_prepare_model.py` reported 171 of 171 lines missed with 47
tests passing, since the tests start the script as a child process. Of the 51 surviving mutants
one is in a line the task changes: line 25, the text of the reserved domain names, changed at its
two ends. `tests/test_prepare_model_present.py` kills it. The other 50 are in lines 56 to 269 that
the task does not change, and are left.
