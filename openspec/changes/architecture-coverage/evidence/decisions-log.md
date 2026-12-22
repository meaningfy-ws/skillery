# Decisions log: architecture-coverage

## Shaping and planning

- 2026-12-22 · DEC-1, DEC-2 · the owner's: four gaps in one EPIC, facts as checked rows · `inputs/qa.md`
- 2026-12-22 · DEC-3, DEC-4, DEC-5, DEC-6 · confirmed by the owner; `concerns` names components and decisions, `mitigated_by` also contracts, and a `RISK-n` that outlives the archive is written as an `RK` row · the owner's four answers, `inputs/qa.md`
- 2026-12-22 · DEC-12 · added · the owner requires each artefact's writer, reader, generator and check to be stated
- 2026-12-22 · D-1, D-3 · settled by a run, not by argument · `evidence/spike.md`
- 2026-12-22 · D-6 · the spec delta was written inline by the planner, itself a subagent that starts no other · a deviation from the split rule at LARGE
- 2026-12-22 · INV-1, INV-2, INV-3 · proposed · confirmed later the same day, under revision 1

## Revision 1, after gate run 1 and the plan attack

- 2026-12-22 · DEC-10 · cut: the protocol labels of the context diagram serve none of F-1 to F-4 · the number is not used again
- 2026-12-22 · DEC-7, D-2 · `expectation` is optional, `environment` is not blank, `priority` is a string with a pattern · G3, A4, A10
- 2026-12-22 · INV-1, INV-2, INV-3 · confirmed by the owner, "Confirm all three" · G1; `inputs/qa.md`
- 2026-12-22 · DEC-6, RISK-7 · the owner's, "RK rows go in a separate change": a follow-up change after the archive; that it can be forgotten is accepted · G9
- 2026-12-22 · D-3, D-4 · the owner's, "Include rules.csv": a fourth included section · A8
- 2026-12-22 · RISK-1 · the owner's, "No release before it lands": 4.7.0 waits for the merge · A11; no breaking line in the CHANGELOG, since no release holds the looser rows
- 2026-12-22 · D-7 · `artefact-governance` owns the registry; the freshness of `build/architecture.ttl` and a project's page prose are accepted gaps · A7; no EPIC takes them
- 2026-12-22 · D-6 · two tasks with a trigger (2.12, 2.13) and one test (2.10) make this PLAN right under either order · A1, A2
- 2026-12-22 · D-7 · each gap names its owner or is accepted with a reason; what others need is in `evidence/amendments.md` · A7, G11
- 2026-12-22 · RISK-3, D-2, DEC-6 · accepted: 107 spare bytes, no check of row order, no check that a `RISK-n` was carried over · reasons in `design.md`

## Delivery decisions

- 2026-12-22 · D-8 · stage 1, PR 868: review critical=0, so the floor rejects its three findings: the stale `docs/development/architecture-records.md` (stage 2 tasks 2.8, 2.9 own it), the draft-threat test using kind `risk`, `required` on the global `kind` slot; checker unmet=0; full gate `make validate` passed on 392647a
- 2026-12-22 · D-9 · two tests the PLAN did not list needed new test data (`PRESENT_DR3`, the absent-table name); one extra commit regenerates the roadmap pages
- 2026-12-22 · D-10 · stage 2, PR 869: both reviews critical=0, checker unmet=0, so no fix pass: every finding is rejected under the floor, one line each in https://github.com/meaningfy-ws/skillery/issues/870
- 2026-12-22 · D-11 · stage 2: `tests/manual/architecture-coverage.feature` is the owner's scenarios file that task 2.9 and DEC-11 add by copy; named here so the integrity guard finds a decision line for the path
