# Acceptance: test-setup-lanes

Verdict: accepted, 2026-12-20, by the owner's standing acceptance ("accept all", 2026-12-20), given
because every criterion in `acceptance-report.md` reads pass.

What was shown (quoted from the report, section 5):

- The full gate runs the same 100 examples twice; a bare run and the fast lanes use 25; the tester
  names its own profile (1000). Pass.
- The characterisation pin is selected by its own lane and not by the fast lanes; every other lane
  is unchanged; the modernisation plan starts with the pin. Pass.
- Measurements: examples per run as targeted; `project-setup` Markdown net -5 bytes,
  `cosmic-python` net 0. Pass.

Caveats kept: earlier scaffolds are not migrated; a golden file edited to pass is caught only in
review (RISK-4); the close did not run `make validate`, stage 1's merge relied on it.
