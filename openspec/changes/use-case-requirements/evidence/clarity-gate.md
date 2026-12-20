# Clarity gate: use-case-requirements

- run 1, 2026-12-20, 8.8/10, fail (independent reader `gate-runner`; blocking: INV-1 delete cell carried a reason; 9 gaps)
- run 2, 2026-12-20, 9.2/10, pass (inline, read only run 1's gaps)

Run 2 against run 1's gaps: 1 delete cell is `none`; 2 change size measured 22,193 of 22,528 bytes;
3 plan attack cited as PA-n in `evidence/decisions-log.md`; 4 spec scenarios added for re-run, dry
run, retargeted link and folder README; 5 `extra_globs=()`, the test file named, prose-budget bytes;
6 manual "demo runs" removed, title tail defined; 7 README, page sentence and stewardship placement
given; 8 untraced row removed; 9 skill count corrected, DEC-2 and DEC-3 point to D-1 and D-2.

Open gap: the handover cites in `proposal.md` (Parents, DEC-1) name sections of seeds kept outside
the repository by the owner's decision; they have no in-repository anchor.

Accepted DECs below the gate: none.

Scenario sign-off: not asked (R-0033), recorded as a skip.
