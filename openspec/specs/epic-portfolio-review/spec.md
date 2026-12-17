# epic-portfolio-review Specification

## Purpose

Review all open EPICs together against the repository's facts: a facts report no status line can contradict, the owner's decision on merges and deferrals, and one hand-over note per cluster.

## Requirements

### Requirement: A portfolio review starts from a facts report
A portfolio review SHALL run the facts script over the repository before it reads or proposes
anything, and SHALL treat the report over any status text it contradicts (DEC-6).

#### Scenario: A header behind its gate log
- **WHEN** the script runs on the `f6274ee9` fixture, where `dependency-lint`'s header says the gate
  waits and its gate log holds run 2, 9.0, pass
- **THEN** the report flags PF-1 for `dependency-lint`, citing the header line and the run line

### Requirement: The facts script flags each catchable stale claim with its evidence
The facts script SHALL run the checks PF-1 to PF-8 and SHALL name, for every flag, a file and line or
a commit; it SHALL NOT write to the repository (DEC-6, INV-1, INV-3).

#### Scenario: The seed's stale claims
- **WHEN** the script runs on the `f6274ee9` fixture
- **THEN** it flags `dependency-lint` and `evaluate-catalogue` (PF-1), `roadmap-status-label` with
  8179cb04 (PF-2), `evidence-scope` naming `delivery-economy`, `workflow-engine` and `agent-runtime`
  (PF-3), `orca-binding` not naming `hook-driven-sessions` (PF-4), `navigator-doc-stage-merge` with
  201ac9a5 (PF-5), `stage-sessions` (PF-6), `checker.feature` in `evidence-scope` (PF-7) and the
  `evidence-scope` hand-over naming task 1.5 (PF-8)

#### Scenario: A clean change
- **WHEN** the fixture's control change has a header matching its gate log, no stale name and no
  ticked task in its hand-over
- **THEN** the report lists its facts and flags nothing for it

#### Scenario: Two runs
- **WHEN** the script runs twice on the same tree and history
- **THEN** both reports are byte-equal and `git status` is unchanged

### Requirement: A check that cannot run is listed as skipped
The facts script SHALL list each check it cannot run with its reason, and SHALL stop with a non-zero
code when the repository has no `openspec/changes/` (DEC-7, DEC-8, INV-4).

#### Scenario: No roadmap file
- **WHEN** the script runs on a repository with `openspec/changes/` and no `openspec/roadmap.yaml`
- **THEN** PF-5 and the position column are listed as skipped with the reason, and the other checks
  run

#### Scenario: No git history
- **WHEN** the script runs on a copy of the fixture without `.git`
- **THEN** PF-3, PF-4, PF-5 and the commit half of PF-2 are listed as skipped with the reason "no git
  history", and PF-1, PF-6, PF-7 and PF-8 still run

#### Scenario: No spine
- **WHEN** the script runs on a repository without `openspec/changes/`
- **THEN** it prints that no spine was found and exits non-zero

### Requirement: Merges and deferrals are the owner's decision
A portfolio review SHALL apply a merge, a deferral or a re-shape only after the owner's recorded
decision, and SHALL write each deferral note in the skill's form, naming the decision's date, the main
EPIC, what moved, what stays and what resumes it (DEC-11, INV-5).

#### Scenario: The owner is away
- **WHEN** the review recommends merging `evidence-scope` into `scenario-runner` and no owner decision
  is recorded
- **THEN** the merge is recorded as a recommendation and no header, roadmap group or folder changes

### Requirement: A review ends with one hand-over note per cluster
A portfolio review SHALL end when the decision is applied and each cluster to re-shape has a
hand-over note and a cluster record in its main EPIC's `inputs/`; the re-shape SHALL run in its own
shaping session, unless the owner asked for subagents, in which case per cluster one subagent SHALL
re-shape it and, after it reported, a fresh one SHALL plan it, both from the skill's cluster brief,
while the review session keeps the shared files (DEC-4, DEC-5, DEC-16).

#### Scenario: Three clusters to merge
- **WHEN** the owner decides three merges and does not ask for subagents
- **THEN** the session writes three hand-over notes and three cluster records, re-shapes none, and
  renames no id in another change's folder

#### Scenario: Three clusters to merge, with subagents
- **WHEN** the owner decides three merges and asks for subagents
- **THEN** the session dispatches per cluster a shaping subagent and then a planning subagent, each
  briefed from `cluster-brief.md` and owning only its cluster's folders, edits `openspec/roadmap.yaml` and `CHANGELOG.md` itself, makes each
  cross-folder rename after the subagent owning that folder has reported, runs `make validate`, and
  commits nothing
