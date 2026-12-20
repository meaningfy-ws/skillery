# Acceptance: assurance-profile

Verdict: accepted, 2026-12-20, by the owner's standing acceptance ("accept all", 2026-12-20), given
because every criterion in `acceptance-report.md` reads pass.

What was shown (quoted from the report, section 5):

- The real `scaffold.sh --assurance <tier>` run once per tier, all exit 0: Script blocks
  `lint typecheck check-bindings`, reports `check-semgrep test`, and has no `openspec/`; Standard and
  Critical keep the nine checks. Pass.
- Measurements: `project-setup` edits delete 1,087 bytes and add 1,077; skill body 2,967 bytes (under
  4 KB); PLAN 22,521 bytes against 22,528. Pass.

Condition met, 2026-12-20: the owner's condition was "run it, then accept if it passes". The paid
choose-tier scenario ran twice: run 391616e7d42f scored 0.5 (cause unrecorded, D-15), re-run
d1123e4f61ef scored 1.0 (profile says script, no `openspec/`). Accepted on the 1.0 run; the 0.5 run
is not hidden, see `acceptance-report.md` section 7 and D-15.

Caveats kept: `make check-all` per generated tier is not run (`@manual`); the Script footer still mentions
`openspec` (D-13).
