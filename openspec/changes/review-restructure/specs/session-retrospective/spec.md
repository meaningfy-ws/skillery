## ADDED Requirements

### Requirement: A review-cost record counts runs, tokens and findings per lens
`epic_report.py` SHALL write `review-cost.tsv`: one row per epic, stage, role and lens, with runs,
tokens (the weighted units the report already uses), estimated cost, findings, accepted, critical,
and whether the last mark of the session before the round carried `risk=recorded`, so that the
deep review's yield is reported apart. A round with a retired lens id SHALL be reported under the
new ids, a group split into its ids. The file SHALL hold counts only, and no private text SHALL go
into the repository. The lead SHALL copy the epic's rows into `evidence/review-cost.md` before the
archive (DEC-8).

#### Scenario: An old grouped line
- **WHEN** a round's line names `lens=L1+L2`
- **THEN** the report gives one row for `security` and one for `correctness`, the run's tokens shared between them

#### Scenario: A grouped run with one line per lens
- **WHEN** a `correctness`+`design` run of stage 2 ends with one result line for `correctness` and one for `design`
- **THEN** `review-cost.tsv` holds one row for each of the two lenses, and the run's tokens are shared between them

#### Scenario: A risk-recorded stage
- **WHEN** a stage's mark carried `risk=recorded` and the deep review ran
- **THEN** its rows say so, and the report shows the deep review's findings and accepted count apart from the other stages

#### Scenario: The rows reach the evidence
- **WHEN** an EPIC is about to be archived
- **THEN** its rows are copied into `evidence/review-cost.md` as counts, with no prompt, report or command

### Requirement: Recall is reported per lens, and a late Critical is a miss
`epic_report.py` SHALL report, per epic and lens, the recall of the covering review run: the
Criticals those runs found, divided by those plus the Criticals recorded with `role=late` for that
epic and lens. It SHALL print a `RECALL MISS` line for any late Critical in `correctness` or
`design` in a stage that a run naming that lens covered, and a `SKIP MISS` line for any late
Critical in a stage that had no review run. Late lines with different sources SHALL stay separate
rounds (DEC-8).

#### Scenario: A late Critical in a skipped stage
- **WHEN** a `role=late source=checker lens=correctness` line with `accepted=1` follows a stage whose review was skipped as small
- **THEN** the report prints a `SKIP MISS` line naming the epic, the stage and the lens

#### Scenario: Two late Criticals with equal counts
- **WHEN** stage 2 has a `role=late source=checker lens=design accepted=1` line and a `role=late source=ci lens=design accepted=1` line
- **THEN** the report counts two late rounds

#### Scenario: Recall is computed
- **WHEN** a lens's run accepted three Criticals in stage 2 and one `role=late` line for the same lens and stage records one more
- **THEN** the report shows a recall of 0.75 for that epic and lens

#### Scenario: A late Critical is a miss
- **WHEN** a `role=late source=ci lens=design` line with `accepted=1` follows a stage whose `correctness`+`design` run covered it
- **THEN** the report prints a `RECALL MISS` line naming the epic, the stage and the lens

#### Scenario: A late Critical in security
- **WHEN** a `role=late lens=security` line follows a stage with no `security` run
- **THEN** the report counts it in the recall for `security` and prints no `RECALL MISS`

### Requirement: Result lines in evidence files count when no transcript has them
`epic_report.py` SHALL accept `--evidence FILE...` and read the result lines outside code fences
of Markdown evidence files; the epic SHALL be the folder that holds `evidence/`, an archive's date
prefix stripped. Such a line SHALL count only when no transcript round has the same epic, stage,
role, lens and, for `role=late`, source. A named file that does not exist SHALL stop the report
with exit 2, naming it (DEC-8).

#### Scenario: An archived change
- **WHEN** the file is `openspec/changes/archive/2026-12-20-review-restructure/evidence/review-cost.md`
- **THEN** its lines are filed under the epic `review-restructure`

#### Scenario: A line with no transcript round
- **WHEN** an evidence file holds a `role=late` line and no transcript has a round for that epic, stage, role and lens
- **THEN** the report counts the line

#### Scenario: A line with a matching transcript round
- **WHEN** an evidence file repeats a result line whose epic, stage, role and lens a transcript round already has
- **THEN** the report counts the round once and adds nothing for the file's line

## MODIFIED Requirements

### Requirement: Round outcomes come from result lines, counted once
The report SHALL take the outcome of each round from its result line, from the transcripts and,
under `--evidence`, from evidence files. When the worker's line with `accepted=-` and the lead's
line for the same round both appear, the report SHALL count the round once. A grouped run SHALL
count one round per lens id, and a line with `role=late` SHALL count as its own round, since it
records a finding that no review round saw (proposal DEC-5; review-restructure DEC-8).

#### Scenario: Worker and lead both write the line
- **WHEN** a round has the worker's result line and the lead's result line with the count
- **THEN** the report counts one round, with the lead's count

#### Scenario: A lead quotes a worker's line
- **WHEN** the lead repeats a worker's line with `accepted=-` in its own text
- **THEN** the report adds no round, because a lead line counts only with a number

#### Scenario: A re-review after the fix pass
- **WHEN** a second reviewer line of the same stage, role and lens follows in the session
- **THEN** the report counts it as a second round

#### Scenario: A pull request body is edited
- **WHEN** the lead's line appears again, unchanged, in an edited pull request body
- **THEN** the report adds no round (design D-17, D-20 F1)

#### Scenario: A grouped run
- **WHEN** a `correctness`+`design` run ends with a line for each lens
- **THEN** the report counts two rounds, one per lens id
