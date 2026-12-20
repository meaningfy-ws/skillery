# Clarity gate: use-case-requirements

- run 1, 2026-12-20, 8.8/10, fail (independent reader `gate-runner`; blocking: INV-1 delete cell carried a reason; 9 gaps)
- run 2, 2026-12-20, 9.2/10, pass (inline, read only run 1's gaps)
- after run 2, 2026-12-20: proposal (Key decisions DEC-3, DEC-10, DEC-12; Modified Capabilities; What Changes), design (D-1, D-3, D-4, D-7, Risks, Anti-patterns) and tasks (1.3, 1.5, 1.6, 2.2, 2.4, 2.7, 2.8) changed for cross-check findings F1, F2, F10, F11a; no new gate run was made, so the run 2 score predates these edits.
- after run 2, 2026-12-20: the PLAN was revised on the round 2 decisions (R-A, R-E; `evidence/decisions-log.md`); an independent gate run follows; no score is claimed for the revised PLAN.
- run 3, 2026-12-20, 8.9/10, fail (independent reader `gate-runner`, `/tmp/claude-1000/single-source-gate-3.md`; 5 gaps and 3 minor)
  - fixed: 1 Records touched gives each sibling file path (asides cut); 2 R-A, R-E, PA-n defined in `evidence/decisions-log.md`, check 16 cites `inputs/seeds/handover-living-specification.md`, DEC-1 "Not:" tightened; 3 §9 is `docs/development/README.md#9-definition-of-done`; 4 tasks 1.5 and 1.7 name the row's cells (copied from `UC-B1.1` except `id`, `title`, `status`, `realised_by`, `file`); 5 a reason line under the anti-pattern table; minor: `skills/architecture/SKILL.md` in full, the 6,144-byte cap stated in the design Context, the future-state cost cut
  - left: the seed `handover-living-specification.md` is a pointer only (owner's decision), so check 16 has no in-repository text
- run 4, 2026-12-20, 9.0/10, pass (inline, read only run 3's gaps): actionability 9, specificity 9, consistency 9, structure 9, disambiguation 9, reference clarity 8.5; 22,524 of 22,528 bytes
- run 5, 2026-12-20, 8.65/10, fail (independent reader; 3 blocking, 6 minor)
  - fixed: 1 INV-2 reads "a row of any status" and holds with the planned `UC-B1.2` row before the archive (present rows only must hold their requirement); task 1.2 tests that tree; D-4 names the row; 1.7's delta sits in `add-rate-limit`; 2 task 1.5's steps reworded (the delta, the copied row, `read_by` a name on the readers list); 3 task 2.2: over the cap, cut words in the table's two rows only; minor: D-4 names `archive <change> -y` (spike probe 5), `inv1_violations` lists the unprefixed name, INV-2 update names `test_inv2_checker_finds_breaks`, probe n anchored to the spike's Results row, "checks table row 16"; D-4 and task 1.3 no longer set the `file` cells `architecture-records` task 1.2 already sets
  - left: RISK numbering kept (`evidence/decisions-log.md` and `inputs/qa.md` cite the numbers); `integrity-guard` DEC-4 confirmed
- run 6, 2026-12-20, 9.0/10, pass (inline, read only run 5's gaps); 22,528 of 22,528 bytes

Run 2 against run 1's gaps: 1 delete cell is `none`; 2 change size measured 22,193 of 22,528 bytes;
3 plan attack cited as PA-n in `evidence/decisions-log.md`; 4 spec scenarios added for re-run, dry
run, retargeted link and folder README; 5 `extra_globs=()`, the test file named, prose-budget bytes;
6 manual "demo runs" removed, title tail defined; 7 README, page sentence and stewardship placement
given; 8 untraced row removed; 9 skill count corrected, DEC-2 and DEC-3 point to D-1 and D-2.

Open gap: the handover cites in `proposal.md` (Parents, DEC-1) name sections of seeds kept outside
the repository by the owner's decision; they have no in-repository anchor.

Accepted DECs below the gate: none.

Scenario sign-off: not asked (R-0033, cited in `docs/development/README.md`; no file of it under `docs/rules/`), recorded as a skip.
