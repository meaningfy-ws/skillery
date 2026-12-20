> Derives from: `use-case-requirements` (proposal.md)

## Records touched

`openspec/changes/architecture-records/proposal.md` DEC-1, DEC-2, its `design.md` D-3, its
`tasks.md` 1.2 (the fixture project); `openspec/changes/living-specification/proposal.md` DEC-3;
`openspec/changes/integrity-guard/proposal.md` DEC-4. No project use case ids (assumed: no pilot project).

## Context

The spike (`evidence/spike.md`) proved the compact form on OpenSpec 1.4.1, the pin here and in
scaffolded projects (probes 1, 2, 7, 9; probe n is row n of its Results); its link probes are moot since DEC-1 was rewritten.
Headroom, 2026-12-20: `architecture` 41 bytes; `bdd-gherkin` 19,469; `spec-stewardship` 18,611;
templates are outside the budget.
`evidence/decisions-log.md` defines PA-n (the plan attack) and R-A, R-E (round 2).

## Goals / Non-Goals

**Goals:** the proposal's Success measure. **Non-Goals:** its No-gos.

## Decisions

### D-1 The use case file
The file is `openspec/specs/<white-name-kebab>/spec.md`: `# UC-W<n> <name>`, `## Purpose`,
`## Requirements`. Purpose (at least 50 characters, an OpenSpec rule) holds Stakeholders and
Interests, Brief Description, Out of Scope, Notes and Business Rules, Technology and Data
Variations, Frequency, each a bold label. Each requirement:

```markdown
### Requirement: UC-W1 Process a request
The system SHALL return a result for each valid request and SHALL keep an audit record of it.
**Level:** White · **Primary actor:** End User · **Scope:** the service

#### Scenario: UC-W1.MS Main success
- **GIVEN** the service is running
- **WHEN** 1. the actor submits a request
- **AND** 2. the system validates it
- **THEN** the result is returned and an audit record exists

#### Scenario: UC-W1.E2a Invalid request
- **WHEN** at step 2 the request fails validation
- **THEN** the system rejects it with a reason and stores nothing
```

A Blue requirement's metadata line adds `**Refines:** UC-W<n>` and `**Supporting actors:**`; its
scenarios state realisation deltas only (the DRY rule stands). Minimal guarantees are the THEN of the
failure scenarios. A spec with no `use-cases.csv` row is not a use case (DEC-12, INV-2). Because: DEC-1, DEC-2, spike probes 1, 2, 7. So: the templates are this skeleton.

### D-2 The identifier grammar
`UC-(W<n>|B<n>.<m>).(MS|A<n>|E<step><letter>)`, as the regular expression
`^UC-(W\d+|B\d+\.\d+)\.(MS|A\d+|E\d+[a-z])$` on the first word of a scenario name. Gherkin tag: `@` plus
the id. A requirement keeps its use case id for life; a RENAMED delta changes only the words after it.
Because: DEC-3. So: tests use it.

### D-3 The cockburn reference rewrite, byte-neutral
`use-cases-cockburn.md` replaces "Numbering and anchors" and "The canonical skeleton" with "The use
case file" (D-1 and D-2 in prose: the path, the row rule, the 500-character limit, no `####` section
headings); the mapping's last bullet becomes "Tag each scenario with its scenario id (`@UC-W1.E2a`)".
Cut: the AsciiDoc anchor and doctitle rules, the `index.adoc` lockstep bullet (`openspec list
--specs` lists the files). `SKILL.md`'s Use cases step names the `.md` templates.
Because: DEC-11. So: the skill's prose-budget bytes after are at most before.

### D-4 The fixture project and its tests
`F` is the fixture project of `architecture-records` task 1.2, `tests/fixtures/sample-project/`, a
project root whose tables are in `E` = `F/architecture/modules/architecture/examples`, extended
here, never copied, so a contradiction between EPICs fails a test (R-E). It
adds `F/openspec/specs/process-request/spec.md` (`UC-W1`: MS, E2a, E3a; `UC-B1.1`), the path the
`UC-W1` and `UC-B1.1` rows of `E/use-cases.csv` already name, the change
`F/openspec/changes/add-rate-limit/` and its planned `UC-B1.2` row (task 1.5). A MODIFIED delta changes the file, not the row (`source-changes`
DEC-1): only a changed meaning cell of the row needs a planned row, so `UC-W1` gets none.
`tests/test_use_case_spec.py`: OpenSpec runs only, a module skip without `npx`. It
copies F to `tmp_path`, writes `openspec/config.yaml` (`schema: spec-driven`) and each change's
`proposal.md`, runs `npx --yes @fission-ai/openspec@<pin of openspec/openspec-version.txt>`, archiving by `archive <change> -y` (probe 5).
`tests/test_use_case_form.py`: the text tests, `inv1_violations(text)` (a scenario name not led by a
D-2 id; an id of another use case; a duplicate) and `inv2_violations(root)` (INV-2's breaks), never
skipped; the spec test imports both. Because: DEC-8, R-E, PA-9, PA-12.

## Algorithm / approach

Nothing runs at a project's run time beyond OpenSpec itself.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Write use case sections as `####` headings | Bold labels | parsed as scenarios (RISK-1) |

One row: the only trap OpenSpec 1.4.1 does not report.

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | In `openspec/specs/` every scenario name of a use case starts with a D-2 id whose use case id equals its requirement's, and no id appears twice | holds: `UC-W1.E2a` once under `UC-W1`; breaks: two `UC-W1.E2a`, `UC-W2.MS` under `UC-W1`, or `Main success` | create: a template; an archive ADDING a new use case; update: a MODIFIED delta archived; replace: a RENAMED one; delete: none; bulk or import: one archive of ADDED and MODIFIED; internal: none | each by `inv1_violations`, proven by `test_inv1_checker_finds_breaks`; create: `test_templates_and_fixture_hold_inv1`, `test_archive_creates_new_use_case`; update and bulk: `test_archive_merges_into_use_case`; replace: `test_rename_keeps_ids` |
| INV-2 | In F, every requirement's use case id has a `use-cases.csv` row of any status whose `file` names its `spec.md`, and every present row's `file` exists and holds that id's requirement | holds: `UC-W1`, `UC-B1.1` rows naming `process-request/spec.md`, and the planned `UC-B1.2` row before the archive; breaks: `UC-B1.2` archived with no row, or a row naming a missing file | create: an archive ADDING a use case; update: a hand edit of a row's `file`; replace: a RENAMED delta; delete: a REMOVED delta; bulk or import: one archive of ADDED and MODIFIED; internal: none | each by `inv2_violations`, proven by `test_inv2_checker_finds_breaks`; create and bulk: `test_archive_merges_into_use_case`, `test_archive_creates_new_use_case`; update: `test_inv2_checker_finds_breaks` (a row naming a missing file), `test_fixture_holds_inv2`; replace: `test_rename_keeps_ids`; delete: `test_inv2_checker_finds_breaks` (row naming a removed requirement) |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| `npx` absent | `shutil.which` | the OpenSpec tests skip; the text tests run |
| `npx` cannot fetch the pin | non-zero exit | the test fails; never skipped |
| A body over 500 characters | 2.4.1 strict fails; 1.4.1 silent | the template states the limit |
| A Purpose edit | guard kind 4 (DEC-6) | lifted by a decision line (DEC-2) |
| A spec has no `use-cases.csv` row | nothing: not a use case | the reference states the row rule (RISK-6) |
| A present row's `file` is missing or holds no requirement of its id | `inv2_violations` in F | the test fails; in projects no check (RISK-6) |
| The archive creates a new use case folder | placeholder title and Purpose (spike probe 9) | grooming at archive (DEC-10) |
| Two open changes MODIFY, or one renames, one use case | the second archive replaces the block, or misses the old header | the second to land rebases its delta |

## Risks / Trade-offs

All accepted, main session defaults shown to the owner.
- **RISK-1** An OpenSpec upgrade changes the length rules. Medium, medium. Mitigated by D-1 and the pin.
- **RISK-3** `architecture` is edited by three EPICs. Each offsets its own bytes; this one lands last (DEC-5) and measures on the rebased file.
- **RISK-4** The archive drops blank lines in the owner's file. High, low. Accepted.
- **RISK-6** No script checks a project's scenario ids, or that each use case has its `use-cases.csv` row. Accepted: INV-1 and INV-2's tests cover Skillery's files; the reference states the row rule; a project check is no-go.
- **RISK-7** An inserted step tempts a renumber. Mitigated by D-2's rule in the reference.
- **RISK-8** OpenSpec 2.x is not run by the fixture test. Accepted: the pin is 1.4.1; spike probes 2 to 5 ran 2.4.1.
- **RISK-10** Another EPIC changes F's `UC-W1` or `UC-B1.1` rows. Medium, low. Wanted: `test_fixture_holds_inv2` fails and the second to land reconciles (R-E).

## Open Questions

None.
