# Acceptance: architecture-records, task 5.1

Environment: Linux 7.0.0-44-generic, uv-managed Python 3.13.11 in the sample, Antora 3.1.14, linkml 1.12.1 for the test run (1.11.1 in the repository's own environment). Run 2026-12-22 on `feature/architecture-records`. Sample `s`: `scaffold.sh -p s -n S -a product --no-lock --no-infra --target /tmp/demo5` (Standard tier, docs on), committed in a throwaway git repository in `/tmp/demo5` so Antora's `branches: [HEAD]` reads it. `R` is this repository's `quality/architecture-records/records.yaml`; `QUALITY_DIR` was not set.

| Scenario | Result | Date | Environment | Evidence |
|---|---|---|---|---|
| The site shows the drivers table from the source folder | pass | 2026-12-22 | Antora 3.1.14, `npx antora --log-failure-level=warn antora-playbook.local.yml` in `/tmp/demo5/docs` | exit 0, no output (no warning); `docs/build/site/s/~/architecture/index.html` contains the drivers.csv row text ("A quality, constraint or goal the design must meet.") included from `architecture/modules/architecture/examples/drivers.csv` |
| A dangling reference is rejected in one line | pass | 2026-12-22 | `check_records.py architecture R` in `/tmp/demo5` | clean run: silent, exit 0; with `DR-99 ... shapes ADR-0099` appended: one line `drivers.csv: DR-99: shapes: cites ADR-0099, which no Decision defines`, exit 1 |
| A walkthrough question is answered by a query | pass | 2026-12-22 | `render_records.py architecture R https://example.org/s/architecture/ build/architecture.ttl`, then rdflib SPARQL (2.6's query) | after removing DR-99 the check is silent (exit 0); render exit 0; the query returns `[]`, which is exactly the drivers with an empty `shapes` cell (the sample's one driver, DR-1, shapes ADR-0001) |

Other 5.1 steps:

| Step | Result | Note |
|---|---|---|
| `tests/test_check_records.py` at linkml 1.12.1 | pass locally (35 passed, `uv run --with linkml==1.12.1`) | The pull request's `validate` run is not linked: PRs #809, #813, #817 and #819 show only `pr-trace` and GitGuardian checks, and `gh run list --workflow validate.yml` shows no run after 2026-12-20. Reported to the lead. |
| `assurance-profile/choose-tier` (`tools/scenario_run.py affected`, for `tiers.tsv`) | not run | No spend without the owner's dated acceptance. |

Owner acceptance of the demo: accepted by Eugeniu Costetchi on 2026-12-22 (`accept architecture-records`, answering the acceptance report). What was shown: the three scenarios above and the measurements of `acceptance-report.md`. The four decisions to vet (D-14, D-15 and the two of D-16) stand as recommended; `assurance-profile/choose-tier` stays not run.
