# Portfolio review 2026-12-22: mutation-on-changed-code

**Secondary input, never groomed.**

## Owner's decision, 2026-12-22

- "look at all existent epics, and using subagents start re-shaping and re-planning get them ready
  for implementation".
- On the deferred EPICs: "All three: refresh and re-gate roadmap-dates, mutation-on-changed-code and
  the remaining stages of commercial-portfolio".
- The EPIC stays deferred (owner, 2026-12-21: it resumes when a Critical-tier project is named);
  nothing is merged or absorbed.

## Changes

| What | Why | Fact it rests on |
|---|---|---|
| Why, SM-1, the spec's first scenario, the fixture: a test that asserts only the type | an assertion-free test no longer reaches the tester | `mfy-test-without-assert` (`rules-to-checks`, archived) blocks it in `check-semgrep` (assumed: the owner accepts the new fixture) |
| Why: the registry row named | it exists and nothing delivers it | `skills/assurance-profile/assets/tiers.tsv`, row `mutation` |
| DEC-2, RISK-8, task 1.1: the pin is re-checked at resume | a newer release exists | fermut 0.10.0, 2026-12-21; same result (`evidence/spike-mutation-tool.md`, *Re-run 2026-12-22*) |
| DEC-7, RISK-5, D-3, spec: no contracted function is one report line | CrossHair will often find nothing | `design-by-contract`: icontract on ports and services; the re-run's CrossHair line |
| DEC-10: all three tools run through `uv run --with` | it contradicted D-1 | the closing round, answered 2026-12-20 |
| DEC-12, task 2.5: a feature file | it was missing | `AGENTS.md`, *Proven triggers* |
| SM-4 states the merge base; D-7 left the design | one home for the fact | D-7 in the decisions log |
| D-1, task 1.2: the pin also in `requirements-quality.txt` and the CI workflow; M-9 compares them | this repository's tests run fermut, and CI installs from its own list | `.github/workflows/validate.yml`, the `pip install` line |
| D-2: reuses `PACKAGE` and `_git` | the reason for a second copy is gone | `strict-typing` is archived; `tests/changed.py` template |
| D-2, M-11: the `gate` hypothesis profile, passed by the runner | the default profile is random, so survivors could differ per run | the scaffold's profiles; `test_only_the_test_recipe_passes_a_profile` allows one use in `Makefile.tmpl` |
| D-2, M-2, spec: a multi-line mutant is one output line | it would have broken the output format | the re-run |
| D-2, spec: skipped layers go to standard error | the spec said "nothing else" is printed | D-2 step 2 |
| D-4, spec: rows past the report's cap go to a file | 13 survivors came from two lines | `guardrails`: a subagent report has at most 40 lines |
| D-4: the base for a MEDIUM is the stage's base | a MEDIUM has no run after the riskiest task alone (assumed) | DEC-4 |
| D-6, task 1.8: `make bundles` in the same task | the script's hash is in the setup manifest | `conformance-and-drift` DEC-8; `quality/setup-manifest.json` |
| *Records touched*, RISK-7, a rabbit-hole: the files shared with open changes | the named changes are archived; others now edit the files | `source-changes`, `generated-views`, *What Changes* |
| Risks in a table | gap 6 of gate run 2 | `evidence/clarity-gate.md` |
| Tasks of stage 1 cut into eight | at most three files and one behaviour each; the optional targets can be cut alone | `epic-planning`, step 6 |
| Texts shortened in proposal and design | the change budget of a `MEDIUM` is 22,528 bytes | `make lint`, `change_budget` |

## Second revision, the same day

After the independent gate run and plan attack. It overrides the rows above on CrossHair (cut whole,
DEC-7, assumed on the lead's recommendation), "all three tools" (now fermut and beartype) and the
fixture (it gains a function whose test kills its mutants). The findings and what each changed are
in `evidence/clarity-gate.md` and `evidence/decisions-log.md`; the runs behind them in
`evidence/spike-mutation-tool.md`, *Run with a kill*.

## Checked, no change needed

- `mutation` and `symbolic` rows of `tiers.tsv`; `check-profile` fails no tester row.
- *Mutation (W-8)* in `measuring.md` and the `ADQ` row of `software.md`: as the PLAN expects.
- CrossHair 0.0.118 and beartype 0.23.1 are still the newest releases.
- The substance of the DECs not named above, the no-gos, the appetite, the kind and tasks 2.1 to 2.4, 2.6 and 2.7.
