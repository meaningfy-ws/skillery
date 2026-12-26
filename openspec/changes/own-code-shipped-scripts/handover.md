# Hand-over: own-code-shipped-scripts, after stage 5

## Done
Stage 5 (tasks 5.1 to 5.3), PR #1129 (merged by the merge command after this note).
Merged PRs of this EPIC: #1118 (stage 1), #1121 (stage 2), #1124 (stage 3), #1125 (stage 4), #1129 (stage 5). Gate: make validate and make validate-spine PASS on 142f9a0. One code stays in the keys of the stage's nine files: `TID251` in `check_fit.py`. `Refused` of `flip_records.py` stays importable as an alias of `RefusedError`. A builder's own test run on a scaffold check is red on `tests/test_project_setup_templates.py` and `tests/test_conformance.py` until the lead runs `make bundles`: the brief should say so (D-27). Coverage with `patch = subprocess` in its settings file sees a script that the tests start with `sys.executable`, and took the place of the mutation run (D-27).

## Decided since the PLAN
D-27, D-28, D-29 (evidence/decisions-log.md, Delivery decisions).

## Open
none

## Next
Stage 6, task 6.1 (the scaffold's other checks and templates; the stage is tasks 6.1 to 6.3). Read first: tasks.md preamble and §6; in design.md the decisions headed "A task removes its codes from the list first, then fixes", "A changed line with no test gets one first" (with D-11 and D-27), "The comparison report" and "What cleaning a file means" (its rows `DTZ011` and `N818`), and assumption A-5 (`make bundles` renews `quality/setup-manifest.json`; the changelog line names each changed file that a scaffold copies); evidence/compare-5.md.

## Prompt
On feature/own-code-shipped-scripts: Start on the Fable model, claude-fable-5-2 (the owner's rule for the own-code EPICs). Act as the team lead. Deliver stage 6 of openspec/changes/own-code-shipped-scripts from handover.md.
