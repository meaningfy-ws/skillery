# Acceptance: `rules-to-checks`

- **Date:** 2026-12-22
- **Decided by:** the owner, in answer to close PR 822: `accept rules-to-checks`.
- **What was shown:** `evidence/acceptance-report.md`. The checks behind each success measure were run, as no `@manual` scenario concerns this EPIC. Measure 1 passes on the D-11 reading (13 of 22 rules, 19 of 40 entries) and fails on the design's wider reading (23 of 40). Measure 2 passes (`meaningfy-code-review/SKILL.md` 10,742 to 10,700 bytes; `cosmic-python` pair 17,771 to 17,769). The rule fixtures pass (`semgrep scan --test`, 10 of 10 and 4 of 4). Measure 3 (tokens per stage) fails: no record exists.
- **Verdict:** accept. The two failing readings, measure 1 on the design's wider reading and measure 3, were accepted knowingly.
- **Also accepted with it:** the decisions to vet (D-9 trial on skillery itself, D-11, D-12 two layer rules kept report-only, D-6 to D-8, D-10).
