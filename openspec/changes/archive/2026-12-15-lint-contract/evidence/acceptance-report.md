# Acceptance report: lint-contract

Skillery is the company catalogue of skills and agents. Its "lint" is the script (`make lint`) that checks the catalogue against its own rules. This report is for the owner, who was away while the EPIC (a planned piece of work) was shaped and delivered.

## 1 In short

The lint was one large file whose checks cited no requirement, printed only text and were never proven to fail. Its probe-coverage report (which says whether each skill has a test phrase, a "trigger probe", proving it fires) silently skipped six procedure skills, and an earlier audit read that silence as full coverage (finding F-8). Now a new check is declared in one data file (`tools/repo_lint/registry.yaml`), cites a requirement id, states whether it blocks or only advises, and ships with a pair of test trees, one that must pass and one that must fail. One run can write one JSON result (`--json <path>`; `make lint` writes `.gates/lint.json`). Probe coverage is the first check on this form, it now blocks, and it lists the six skills it exempts. The 52 older checks are unchanged and their text output is byte-identical.

## 2 What was done

- **Stage 1, the contract and its harness** ([PR 561](https://github.com/meaningfy-ws/skillery/pull/561)): a runner, the registry, the JSON output, a test harness that runs every fixture pair, and three checks that police the contract itself (every row cites a real requirement, has a fixture pair, and declares a valid level).
- **Stage 2, probe coverage and docs** ([PR 563](https://github.com/meaningfy-ws/skillery/pull/563)): `probe_coverage` (requirement SK-2) moved onto the contract; the old `trigger_probe_report` was removed; the "Adding a check" section of `docs/development/governance.md` and a CHANGELOG line were added.

## 3 How it was done

Test-first, in two stages, each gated by `make validate` and `make validate-spine` and checked by a second reader. Before the runner was wired in, the old text output was recorded as two snapshots (one failing tree, one clean tree) so any change to it would be caught. A ratchet test freezes the list of 52 older checks so it can only shrink.

## 4 Decisions to vet

All of DEC-2 to DEC-11 and X-1 to X-10 were taken by recommendation while you were away and none is validated yet (open todo OQ-5). Those that matter most:

- **DEC-2** Older checks get no requirement id now and move onto the contract only when an EPIC next changes them. Consequence: the JSON marks them `legacy`. Recommendation: keep.
- **DEC-4** The lint stays Skillery-only rather than moving to the shared core. Recommendation: keep; revisit in a later EPIC (OQ-1).
- **DEC-9** The six procedure skills stay exempt from probes, as commit `d4375d32` decided, and are listed as exempt. Consequence: the roadmap's "probes for the six skills" fix would turn `probe_coverage` red (OQ-2). Recommendation: drop that roadmap item.
- **D-12** (stage 1 leftovers, not fixed): `due` accepts loose ISO date forms; a stale `.gates/lint.json` survives a registry error; three requirement texts exceed 500 characters. Recommendation: accept, tracked in issue 564.
- **D-13** The synthetic test tree now carries a valid `tests/trigger_probes.yaml` so the snapshots stay unchanged. Undo: revert that helper and update three snapshots. Recommendation: accept.
- **D-14** A checker fix pass: governance section cut to 12 lines, a procedure-exempt test added, stale citations corrected. Recommendation: accept.

## 5 Demo and assessment

No formal demo. The EPIC changes how maintainers write checks, not a user-facing use case; there is no `tests/manual/` feature file, no `@manual` scenario, and the design has no section headed "Succeeds when" (the handover points to one that does not exist). I therefore ran a smoke check against the EPIC's stated outcomes, which is not the mandated demo: `make lint` exits 0; the JSON has 55 checks; the three contract checks and `probe_coverage` all report `pass`, and `probe_coverage` lists 6 exempt skills; two runs with a fixed date gave byte-identical JSON. Assessment: the outcomes hold on this evidence. Whether you want a formal demo is your call.

## 6 Measurements

The PLAN defines one measure (D-8): `make lint` must stay under 5 seconds (baseline 2.7 s). Measured today: 2.9 s. Pass.

## 7 Left open

- Issue [564](https://github.com/meaningfy-ws/skillery/issues/564): `probe_coverage` reuses two private helpers of `lint.py`; a malformed probes file is not handled robustly; the CHANGELOG wording on the now-blocking missing probes file; the D-12 leftovers.
- `openspec validate lint-contract --strict` exits 1 (known; it warns of a spec requirement over 500 characters and says the change has no recognised deltas, and I did not diagnose it further); `make validate` was green at the stage 2 head, per the hand-over.
- OQ-1 (move lint to core), OQ-3 (a check that each requirement has a check) and OQ-4 (legacy migration order) are later work. Another EPIC, `scenario-runner`, may add a check; whichever lands second rebases.
- Remaining after acceptance: docs and archive of the change.

## 8 Your answer

Reply `accept lint-contract` or `reject lint-contract: <what is wrong>`.
