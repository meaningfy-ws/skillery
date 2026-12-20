> Derives from: `use-case-requirements` (proposal.md)

## Records touched

`architecture-records` DEC-1 (the use case folder's path), DEC-2, D-3 (`use-cases.csv`); `living-specification` DEC-3 (today's
homes); `integrity-guard` DEC-4, DEC-5 (finding kind 4, decision lines). No project use case ids:
proof runs on a fixture (assumption: no pilot project is named).

## Context

The spike (`evidence/spike.md`) proved DEC-1 on OpenSpec 1.4.1, the pin here and in scaffolded
projects. Headroom, 2026-12-20: `architecture` 41 bytes; `bdd-gherkin` 19,469; `spec-stewardship`
18,611; templates and scripts are outside the budget. PA-n: the plan attack, `evidence/decisions-log.md`.

## Goals / Non-Goals

**Goals:** the proposal's Success measure. **Non-Goals:** its No-gos.

## Decisions

### D-1 The use case file
The file is `# UC-W<n> <name>`, `## Purpose`, `## Requirements`. Purpose (at least 50 characters, an
OpenSpec rule) holds Stakeholders and Interests, Brief Description, Out of Scope, Notes and Business
Rules, Technology and Data Variations, Frequency, each a bold label. Each requirement:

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
failure scenarios. The row holds standing only (DEC-12). Because: DEC-2, spike
probes 1, 2, 7. So: the templates are this skeleton.

### D-2 The identifier grammar
`UC-(W<n>|B<n>.<m>).(MS|A<n>|E<step><letter>)`, as the regular expression
`^UC-(W\d+|B\d+\.\d+)\.(MS|A\d+|E\d+[a-z])$` on the first word of a scenario name. Gherkin tag: `@` plus
the id. A requirement keeps its use case id for life; a RENAMED delta changes only the words after it.
Because: DEC-3. So: tests use it.

### D-3 The cockburn reference rewrite, byte-neutral
`use-cases-cockburn.md` replaces "Numbering and anchors" and "The canonical skeleton" with "The use
case file" (D-1, D-2 in prose, the link, the 500-character limit, no `####` section headings, a new
use case's `use-cases.csv` row); the mapping's last bullet becomes "Tag each scenario with its scenario id (`@UC-W1.E2a`)". Cut: the
AsciiDoc anchor and doctitle rules, the `index.adoc` lockstep bullet (`openspec list --specs` lists
the folder). `SKILL.md` line 44 names the `.md` templates.
Because: DEC-11. So: the skill's prose-budget bytes after are at most before.

### D-4 The scaffold link
In `scaffold_openspec`, before the specs README renders (`render` would make `openspec/specs` a
directory, `scaffold.sh` lines 233, 330), in order: `mkdir -p` the use case folder (a `--no-docs`
`architecture/` holds only it); `openspec/specs` absent: `ln -s <relative path> openspec/specs`; a
link: kept; a directory: print `NOTE: openspec/specs is a directory; move its specs into the use case folder and
link it by hand` and leave it. Then the README renders through the link and says: this is the use case
folder, the archive merges deltas here, edit only through a change. A dry run creates nothing and
prints `+ link openspec/specs -> <path>`. Because: DEC-5, PA-1 to PA-4.

### D-5 The guard's extra pattern
`read()` resolves `top/openspec/specs`; when it is a link whose target lies inside `top`, two patterns
join kind 4: the target's repository-relative path plus `/*/spec.md` (a README in the folder is not a
spec), and `openspec/specs` itself (a retargeted or deleted link is a finding). A target outside `top`,
or a broken link, adds nothing. Because: DEC-6, spike probe 8, PA-5, PA-6. So: `K4_GLOBS` stays
as is; `findings()` gains the keyword `extra_globs=()`.

### D-6 The fixture test
`tests/test_use_case_spec.py`: OpenSpec runs only, a module skip without `npx` (`shutil.which`). It
copies `tests/fixtures/use-case-project/` to `tmp_path`, writes `openspec/config.yaml` (`schema:
spec-driven`) and each change's `proposal.md`, links `openspec/specs` to the use case folder, runs
`npx --yes @fission-ai/openspec@<openspec-version.txt>`. `tests/test_use_case_form.py`: the text
tests and `inv1_violations(text)` (duplicate id; id not prefixed by its requirement's use case id),
never skipped; the spec test imports it.
Because: DEC-8, PA-9, PA-12.

### D-7 The row without `refines`
`records.yaml` UseCase loses `refines`; `check_records.py`'s class-to-relations constant loses UseCase's;
the fixture `use-cases.csv` loses the column. Because: DEC-12.

## Algorithm / approach

Nothing runs at a project's run time beyond OpenSpec itself.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Write use case sections as `####` headings | Bold labels | parsed as scenarios (RISK-1) |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | In a use case folder every scenario name starts with a D-2 id whose use case id equals its requirement's, and no id appears twice | holds: `UC-W1.E2a` once under `UC-W1`; breaks: two `UC-W1.E2a`, or `UC-W2.MS` under `UC-W1` | create: a template; an archive ADDING a new use case; update: a MODIFIED delta archived; replace: a RENAMED one; delete: none; bulk or import: one archive of ADDED and MODIFIED; internal: none | each by `inv1_violations`, proven by `test_inv1_checker_finds_breaks`; create: `test_templates_and_fixture_hold_inv1`, `test_archive_creates_new_use_case`; update and bulk: `test_archive_merges_through_link`; replace: `test_rename_keeps_ids` |
| INV-2 | In a project scaffolded with `openspec/`, `openspec/specs` is a link resolving to the use case folder | holds: fresh scaffold; breaks: a re-run replaces the link with a directory | create: first scaffold, also with `--no-docs`; update: re-run with `--skip-existing`; replace: re-run with `--force`; delete: none; bulk or import: none; internal: `openspec archive` writes through it | create: `test_scaffold_links_specs` (the helper passes `--no-docs`); update: `test_rerun_keeps_link`; replace: `test_force_keeps_link`; internal: `test_archive_merges_through_link` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| `npx` absent | `shutil.which` | the OpenSpec tests skip; the text tests run |
| `npx` cannot fetch the pin | non-zero exit | the test fails; never skipped |
| A body over 500 characters | 2.4.1 strict fails; 1.4.1 silent | the template states the limit |
| `openspec/specs` is a directory at scaffold | `-d` test | the NOTE of D-4; directory kept |
| The link leaves the repository or is broken | `resolve()` outside `top` | the guard adds no pattern |
| The link is retargeted or deleted on a branch | kind 4 on `openspec/specs` | a finding, lifted by a decision line |
| A Purpose edit | guard kind 4 | lifted by a decision line (DEC-2) |
| The archive creates a new use case folder | placeholder title and Purpose (spike probe 9) | grooming at archive (`spec-stewardship`) |
| Two open changes MODIFY, or one renames, one use case | the second archive replaces the block, or misses the old header | the second to land rebases its delta |

## Risks / Trade-offs

All accepted, main session defaults shown to the owner.
- **RISK-1** An OpenSpec upgrade changes the length or link rules. Medium, medium. Mitigated by D-1 and the pin.
- **RISK-2** A Windows clone turns the link into a file. Low, medium. Accepted.
- **RISK-3** `architecture` (41 bytes left) is edited by three EPICs. Each offsets its own bytes; this one lands last (DEC-5) and measures on the rebased file.
- **RISK-4** The archive drops blank lines in the owner's file. High, low. Accepted.
- **RISK-6** No script checks a project's scenario ids, or that each use case has its `use-cases.csv` row. Accepted: INV-1's tests cover Skillery's files; the reference states the row rule; a project check is no-go.
- **RISK-7** An inserted step tempts a renumber. Mitigated by D-2's rule in the reference.
- **RISK-8** OpenSpec 2.x is not run by the fixture test. Accepted: the pin is 1.4.1; spike probes 2 to 5 ran 2.4.1.

## Open Questions

None.
