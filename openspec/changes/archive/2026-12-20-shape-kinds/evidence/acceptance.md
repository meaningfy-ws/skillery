# Acceptance: shape-kinds

Verdict: accepted, 2026-12-20, by the owner's standing acceptance ("accept all", 2026-12-20), given
because every criterion in `acceptance-report.md` reads pass. The decisions D-1 to D-3 listed there
for vetting are accepted with it.

What was shown (quoted from the report, section 5):

- A proposal with no `## Kind` fails `make lint` (exit 2, naming the table to read). Pass.
- The same proposal with `modelling` passes `make lint` (exit 0). Pass.
- `plan-shapes.md` gives, for `modelling`, the proof, the skill and the agent. Pass.
- Measurement: 14 of 14 active changes name a known kind (baseline 3 of 5). Pass.

Caveats kept: the four low-severity follow-ups in D-3; the Success measure and Demo sections are
judged by the readiness check, not by a script; open changes on `feature/coding-contracts` need a
kind at their rebase.
