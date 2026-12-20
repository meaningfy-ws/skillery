# Acceptance report: test-setup-lanes

## 1. In short

A repository scaffolded by `project-setup` used to run every Hypothesis property test (a test that tries many generated inputs) with 100 random examples. A full run could therefore fail once and pass on a re-run with no change, and the quick checks paid for 100 examples per property. Now each lane names a profile: a bare run and the fast lanes try 25 examples, `make test` tries the same 100 every time, and the tester uses 1000. A modernisation also starts by pinning behaviour: golden files (recorded outputs a test compares with) of each public entrypoint, run by their own lane, `make test-characterisation`.

## 2. What was done

One stage, [PR #715](https://github.com/meaningfy-ws/skillery/pull/715), tasks 1.1 to 1.8, all ticked: the three profiles in the scaffold's `tests/conftest.py`; the `gate` flag in `make test` only; the `characterisation` marker and lane; rule 10 of the testing checklist naming `make test`; the tester's brief naming its profile; the pin as step 1 of the modernisation plan; a CHANGELOG line.

## 3. How it was done

Test-first. Probe tests scaffold a repository into a temporary folder and run its real pytest and `make`, counting the examples a property test tries. The profile is chosen by a command-line flag, never an environment variable, because the repository's lint rule bans reading the environment there. No snapshot library is used, so no command can rewrite every golden file at once.

## 4. Decisions to vet

- **D-1** The pin step says each golden file "becomes a scenario test or is deleted with a decision id". The design omitted "with a decision id" but the spec requires it. Consequence: 15 more bytes, inside the budget. Recommendation: keep.
- **RISK-6** The `test-strategy` check CHK-5 still says "CI runs derandomised", by the owner's earlier decision. Consequence: one stale phrase until a later change. Recommendation: accept.

## 5. Demo and assessment

Run on this branch (`.venv/bin/python -m pytest tests/test_project_setup_templates.py`): 111 passed in 59 s. The probes scaffold a fresh repository and were seen to do the following.

| Criterion (spec scenario) | Seen | Result |
|---|---|---|
| Full gate runs the same examples twice | flag is `--hypothesis-profile=gate`; two runs, the same 100 examples | pass |
| Bare run and fast lanes use `dev` | bare run tried 25; only the `test` recipe carries a profile flag | pass |
| Tester names its own profile | 1000 examples | pass |
| Pin selected by its own lane, not the fast lanes | `characterisation and not unit` collects the pin; the fast-lane selection does not | pass |
| Every other lane unchanged | all other dry runs equal the record; only `test` and `test-characterisation` differ | pass |
| Plan starts with the pin | step 1 of *2. Plan* is the pin and names the close | pass |

Overall: **pass**.

## 6. Measurements

| Measure | Target | Measured | Result |
|---|---|---|---|
| Examples of two `make test` runs | the same 100 | the same 100 | pass |
| Examples per property, bare and `test-fast` | 25 | 25 | pass |
| A modernisation's first step | the pin, every repo | the pin | pass |
| `project-setup` Markdown bytes, net | not above before | 29591 to 29586 (-5) | pass |
| `cosmic-python` Markdown bytes, net | not above before | 24988 to 24988 (0) | pass |

## 7. Left open

Earlier scaffolds are not migrated (a stated no-go). A golden file edited to pass is caught only in review (RISK-4). A Hypothesis upgrade can change the gate's examples (RISK-3, accepted). I did not run `make validate` or `openspec validate` in this close; stage 1's merge relied on them.

## 8. Your answer

Reply `accept test-setup-lanes` or `reject test-setup-lanes: <what is wrong>`.
