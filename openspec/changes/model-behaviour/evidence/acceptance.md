# Acceptance: model-behaviour

Verdict: accepted, 2026-12-20, by the owner's standing acceptance ("accept all", 2026-12-20), given
because every criterion in `acceptance-report.md` reads pass.

What was shown (quoted from the report, section 5):

- S-1 (a loan with a return date is marked returned): without the change it failed two of three
  checks; with it, all three pass. Pass.
- S-2 (model Order, OrderLine, Address, Customer): without it failed two of three; with it, all
  three pass. Pass.
- Prose counts at or below start for all four skills; INV-1, INV-2 and INV-3 greps pass; `make lint`
  exit 0; the PLAN defines no numeric success measure.

Caveats kept: each scenario ran once; S-2 also marked `OrderLine` a value object, arguable and
unchecked. Local gates on the head: `make validate` passed.
