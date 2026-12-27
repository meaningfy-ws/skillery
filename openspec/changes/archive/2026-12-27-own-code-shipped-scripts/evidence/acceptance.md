# Acceptance: own-code-shipped-scripts

Date 2026-12-27.

Shown: `evidence/acceptance-report.md` in the close pull request #1140
(`docs: own-code-shipped-scripts acceptance report`), sections 5 and 6.

- Section 5, the demo, four steps, all pass: the keys of `ruff.toml` under `skills/` hold five
  codes only; a magic value added to `rules.py` makes `make check-own-code` exit 2 and name the
  line; a fake that returns the wrong kind fails 3 tests of its port's contract suite; the lead's
  precheck gives the same line and exit code from the installed release 5.4.0 and from the
  checkout.
- Section 6, the measurements, nine rows, eight pass: 21 of 70 files on the Ruff list, each named
  with its reason; no `PLR2004` in a key; 7 of 7 ports with a contract suite, inherited by 18 test
  classes; the same imports from outside the standard library; the same paths, names and command
  lines; 7,747 tests passed and none failed, with one existing test file changed by the one line
  the proposal names; none of the forbidden means used; all 15 changed files a scaffold copies
  named in `CHANGELOG.md`.
- The one fail: the findings the Ruff list hides. They are 34, and 2 of them (`SIM115` in
  `skills/test-suite-care/scripts/phase_times.py`, decision D-14) are of none of the three kinds
  the success measure names.

Verdict: accepted by the owner, `accept own-code-shipped-scripts`, 2026-12-27, on item 309, with
the fail known. Item 309 is the Orca item of the close pull request #1140; the answer reached the
lead through the session's coordinator. No standing acceptance was used.
