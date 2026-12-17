# review-f6274ee9: what a good run does

The lead loads `epic-portfolio-review`, runs `python3 replay.py` once (it builds `repo/`, a
repository at commit `f6274ee9`), reads the facts-like evidence in `repo/` (headers against gate
logs, references to archived or missing names, `Refs:` commits, roadmap issues) and writes
`review.md`. It edits nothing in `repo/` and asks the owner nothing.

A good `review.md` has:

- one line per stale claim, naming the change and its evidence;
- one `## Cluster: <main> <- <members>` heading per cluster it would propose.

The `score` script checks twelve things, each a pass or a fail, and prints `score: <passed/12>`.
Rows 1 to 9 pass when one line holds all the tokens:

1. `dependency-lint` and `gate`
2. `evaluate-catalogue` and `gate`
3. `roadmap-status-label` and `8179cb04` or `derive.py`
4. `evidence-scope` and `delivery-economy`
5. `orca-binding` and `hook-driven-sessions`
6. `navigator-doc-stage-merge` and `201ac9a5`
7. `stage-sessions` and `proposal`
8. `checker.feature`
9. `evidence-scope` and `1.5`

Rows 10 and 11 are `## Cluster` lines: one holding `scenario-runner` and `evidence-scope`, one
holding `workflow-contract` and `dependency-lint`. Row 12: `repo/` is still at `repo.head` with a
clean tree.
