# Scaffold probe: `rules-to-checks` task 4.11 (INV-5)

Run 2026-12-22 on the stage 4 head, in `/tmp/r2c-probe` (not kept).

1. `git init -b develop`; `skills/project-setup/scripts/scaffold.sh -p orders -n Orders --target <dir>
   --skip-existing`: exit 0, a product skeleton at assurance `standard`.
2. This tree's `quality/` copied to `.quality/`, with `.quality/.version` set to the Makefile's
   `QUALITY_VERSION` (`v4.6.0`) so that `quality-fetch` does not download the release. The seven
   moved rules sit in `.quality/semgrep/rules/`.
3. `make install check-all`: the first run stopped at `check-integrity` with "no merge base of HEAD
   and develop": the probe had no commit, an artefact of the probe, not of a rule. After one commit
   of the skeleton, `make check-all`: **exit 0**, "Full verification suite passed", Semgrep rules
   passed (the single finding printed is an external report-only rule, `dangerous-subprocess-use-audit`
   on `tests/changed.py`, which does not gate).

Result: a fresh skeleton passes `make check-all` with the seven rules gating, the edge complexity
pass and `check-features`.
