> Derives from: `use-case-requirements` (proposal.md)

## Records touched

None: no project use case ids (assumed: no pilot project). Decisions this rests on:
`architecture-records` DEC-1, DEC-2, DEC-14 (`openspec/changes/archive/2026-12-22-architecture-records/proposal.md#key-decisions`),
built in `quality/architecture-records/records.yaml`; `living-specification` DEC-3
(`openspec/changes/archive/2026-12-21-living-specification/proposal.md#key-decisions`).

## Context

P1 to P16 (OpenSpec 1.4.1, the pin) are in `evidence/spike-projection.md#results` and `#attack-probes`, the tag
probe in `#the-tag-probe`. `F`, `E`, `T`, `U` and the test files' names are defined at the top of `tasks.md`.

### What this change creates for others

| What | Where |
|---|---|
| Use case file: one White use case and its Blue ones; line 1 `# UC-W<n> <name>` (after grooming, D-7) | `architecture/use-cases/<white-name-kebab>/spec.md` |
| Scenario id, also the Gherkin tag | D-2, e.g. `UC-W1.E2a`, `@UC-W1.E2a` |
| `make specs-project`, `make specs-absorb CHANGE=<id>`, `make check-specs` | `Makefile.tmpl`; script `scripts/quality/project_specs.py` in a project |
| A spec is a use case when a `use-cases.csv` row's `file` names it | D-4, state new or foreign |
| Tier row `specs` | `tiers.tsv`, after `records` |
| Templates: White, a whole file; Blue, a requirement block appended to it | `skills/architecture/assets/use-case-template-white.md`, `-blue.md` |
| Fixture: use case file, change delta, planned row `UC-B1.2` | `U`, `F/openspec/changes/add-rate-limit/`, `E/use-cases.csv` |

## Goals / Non-Goals

**Goals:** the proposal's Success measure. **Non-Goals:** its No-gos.

## Decisions

### D-1 The use case file
`# UC-W<n> <name>`, `## Purpose` (at least 50 characters, an OpenSpec rule), `## Requirements`:

```markdown
### Requirement: UC-W1 A client sends a request and gets an answer
The system SHALL return an answer to each valid request and SHALL keep an audit record of it.
**Level:** White · **Primary actor:** Client · **Scope:** the service

#### Scenario: UC-W1.MS Main success
- **GIVEN** the service is running
- **WHEN** 1. the client submits a request
- **AND** 2. the system validates it
- **AND** 3. the system answers
- **THEN** the client has the answer and an audit record exists

#### Scenario: UC-W1.E2a Invalid request
- **WHEN** at step 2 the request fails validation
- **THEN** the system rejects it with a reason and stores nothing
```

| Old section, White or Blue | New place |
|---|---|
| Level, Primary Actor, Scope; Blue: Supporting Actors | the metadata line |
| Success Guarantee; Special Requirements | the first line, one SHALL each; the THEN of `MS` |
| Preconditions; Trigger | the GIVEN of `MS`; its step 1 |
| Main Success, Alternate Scenarios, Extensions | scenarios `MS`, `A<n>`, `E<step><letter>` |
| Minimal Guarantees | the THEN of the `E` scenarios |
| Stakeholders and Interests, Brief Description, Out of Scope, Notes and Business Rules, Technology and Data Variations, Frequency | bold labels in Purpose; a Blue one's additions under the same label |
| Blue: the link to its White | dropped: its row's `refines` (DEC-12) |

A Blue requirement states realisation deltas only. Because: DEC-1, DEC-2, DEC-4. So: the templates
are this form with sample ids (`UC-W1`, `UC-B1.1`) and `<…>` for words only (P16).

### D-2 The scenario id
`^UC-(W\d+|B\d+\.\d+)\.(MS|A\d+|E\d+[a-z])$` on the first word of a scenario name. A RENAMED delta
changes only the words after a use case id. Because: DEC-3.

### D-3 The reference rewrite, byte-neutral
In `use-cases-cockburn.md`, "Numbering and anchors" and "The canonical skeleton" become "The use case
file": D-1's table and D-2 in prose, the row rule (DEC-12), the 500-character limit, no `####` heading but a
scenario, the step rule (DEC-3). The mapping's last bullet becomes "Tag each scenario with its scenario
id (`@UC-W1.E2a`)". Cut: the `index.adoc` lockstep and extension-format bullets, the Blue's
cross-reference. `SKILL.md` names the `.md` templates. Because: DEC-11; a draft measured 543 bytes under
the present reference and 20 under `SKILL.md`.

### D-4 The projection script
`project_specs.py <architecture-dir> <openspec-dir> [--check | --absorb <change>]`, standard library. The copy is
one marker line, then the use case text unchanged:
`<!-- generated from architecture/use-cases/<name>/spec.md sha256:<digest>; edit the use case -->`,
the SHA-256 of the text it was generated from. A copy with no marker is a use case only when a row
names it, never by its headers. An absorb needs the change's folder in `openspec/changes/archive/` as
`<date>-<change>` and gone from `openspec/changes/`, and touches only the folders in that change's
`specs/`. Because: only the digest tells an unabsorbed merge from a stale copy; an aborted archive exits 0 (P11, P12).

### D-5 Where the projection runs
Three targets in `Makefile.tmpl`, run with `python3`. The `tiers.tsv` row, after `records`:
`specs`, `make`, `check-specs`, `off`, `enforced`, `enforced`, "Specs generated from the use cases".
`scaffold_openspec` renders the script and keeps `architecture/use-cases/`, so both exist exactly
where `openspec/` does, a documentation-only project included. The copies are committed. Because: DEC-13.

### D-6 The scenario tag and strict markers
The scaffold's `tests/conftest.py` gains `pytest_bdd_apply_tag(tag: str) -> bool | None`: `True` when
the tag is a D-2 id, else `None`, so any other tag still becomes a marker. Because: the tag passes today only
because pytest 9.0.3 ignores `--strict-markers` in `addopts` (the tag probe). Fallback where the hook
is missing: the scenario's name starts with the id.

### D-7 The archive in a project with use cases
`spec-stewardship` states, for a project that keeps use cases:
1. `make check-specs` passes and all is committed; then `openspec archive <change>`.
2. `make specs-absorb CHANGE=<change>`. If it says the change is not archived, restore
   `openspec/specs/` from git (new folders go), correct the delta and archive again.
3. Read each `removed` line: an id the delta did not mean to remove is put back by a new change.
4. In a new file, write the title `# UC-W<n> <name>` and the Purpose. A Blue use case belongs in its
   White one's capability; found elsewhere, its block moves there.
5. In `use-cases.csv`, the change's planned rows become present, and a removed use case loses its row.
6. `make specs-project`.

To retire a whole file, delete its folder and rows and run `make specs-project`: OpenSpec refuses to
remove a last requirement (P10). Because: DEC-10.

### D-8 The fixture and its tests
`FORM`, never skipped, holds the text tests and three checkers: `inv1_violations(text)`,
`inv2_violations(root)` and `form_violations(text)` (line 1 is not `# UC-W<n> `; not exactly one White
requirement; a Blue whose `<n>` is not the White's; a missing Purpose, SHALL or metadata line; text
over 500 characters; a `####` that is no scenario). `PROJ` tests D-4 on `tmp_path`. `SPEC`, skipped
without `npx`, copies `F` to `tmp_path`, writes `openspec/config.yaml` (`schema: spec-driven`), the
change's `proposal.md` and `tasks.md`, projects, runs `npx --yes
@fission-ai/openspec@<openspec/openspec-version.txt>`, archives with `-y`, absorbs, and asserts on
files. A MODIFIED delta adds no row (DEC-10). Because: DEC-8.

Fixture: `UC-W1.E3a` Store unavailable (step 3; a typed error) and `UC-B1.1.MS` (the handler receives a
request; it is validated against the contract). Delta: `UC-W1.E1a` Too many requests (step 1; rejected,
naming the wait) and `UC-B1.2` "The service counts requests per client" with `MS` (a request arrives;
the count rises by one).

### D-9 What the scaffold calls the truth
Each line that calls `openspec/specs/` the truth, or lets it win, names instead "the use cases in
`architecture/use-cases/`, and `openspec/specs/` for a spec no `use-cases.csv` row names": in
`AGENTS.md.tmpl` the merge line, the `.claude/` heading and "wins"; in `MEMORY.md.tmpl` the opening comment
and "Durable truth"; one in `config.yaml.tmpl` and `changes-README.md.tmpl`; in `specs-README.md.tmpl` all.
Because: DEC-1; an agent that follows its binding would keep the copy.

## Algorithm / approach

Per folder name on either side: S is the use case text, B the copy without its marker, D the
marker's digest, H is SHA-256; read as UTF-8 with universal newlines, written with `\n`.

1. No copy: **missing**.
2. No use case. Marker: H(B) = D is **orphan**, else **conflict**. No marker: a row's `file` is
   `architecture/use-cases/<name>/spec.md`: **new**; else **foreign**.
3. Both, B = S: D = H(S) is **fresh**, else **stale**.
4. Both, B ≠ S: no marker **conflict**; H(B) = D **stale**; H(S) = D **merged**; else **conflict**.

| State | `specs-project` | `specs-absorb` | `check-specs` | What to do, in the line |
|---|---|---|---|---|
| fresh | nothing | nothing | silent | |
| missing, stale | writes the copy | same | exit 1 | `run make specs-project` |
| orphan | removes the copy, its folder if empty | same | exit 1 | `run make specs-project` |
| merged | exit 1 | in the change: B becomes the use case, then the copy is written; else exit 1 | exit 1 | `after an archive run make specs-absorb CHANGE=<id>; else move what you keep into the use case, delete the copy, run make specs-project` |
| new | exit 1 | as merged | exit 1 | `run make specs-absorb CHANGE=<id>, or move the file to architecture/use-cases/<name>/` |
| conflict | exit 1 | exit 1 | exit 1 | `both changed: move what you keep into the use case, delete the copy, run make specs-project` |
| foreign | exit 0 | exit 0; exit 1 when it is in the change and a header has a `UC-` id | exit 0 | `no use-cases.csv row names it; left as it is` |

Every state but fresh prints `<copy path>: <state>: <what to do>`, unless the command settled it. One
folder's refusal does not stop the others. An absorb also prints `<use case path>: removed <scenario id>` for each id the use case loses.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Write use case sections as `####` headings | Bold labels | OpenSpec reads each as a scenario |

One row: the script refuses the other traps.

## Invariants

Owner, 2026-12-22 (`inputs/qa.md`): "Confirm: INV-1 stands as written"; "Confirm both: INV-2 and INV-3 stand as written and each gets a named test."

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | Every scenario name of a use case starts with a D-2 id whose use case id is its requirement's, and no id appears twice | state | holds: `UC-W1.E2a` once, under `UC-W1`; breaks: two `UC-W1.E2a`, `UC-W2.MS` under `UC-W1`, or `Main success` | create: an archive ADDING a use case; update: a MODIFIED delta; replace: a RENAMED one; delete: a REMOVED one; bulk or import: one archive of ADDED and MODIFIED; internal: none | service: `inv1_violations` | create: `test_archive_creates_new_use_case`; update, bulk: `test_archive_merges_into_use_case`; replace: `test_rename_keeps_ids`; delete: `test_removed_use_case_leaves_file` |
| INV-2 | Every requirement's use case id has a `use-cases.csv` row naming its `spec.md`, and every present row's file holds that id's requirement | state | holds: `UC-B1.2` planned before its archive, present after; breaks: `UC-B1.2` archived with no row, or a present row naming a missing file | as INV-1; update also: a row's `file` edited | service: `inv2_violations` | as INV-1; a row's edit: `test_inv2_checker_finds_breaks` |
| INV-3 | A use case changes only by absorbing an archived change, in state merged or new; a copy whose text neither the use case nor the marker digest accounts for is never overwritten or removed | history | holds: an unabsorbed merge survives `specs-project`; breaks: an absorb overwrites a use case edited since | create: missing, new; update: stale, merged; replace: conflict; delete: orphan, foreign; bulk or import: several folders in one run; internal: none | service: `project_specs.py` | all paths: one property, `test_no_command_loses_text` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Use case, copy or `use-cases.csv` not UTF-8 or not readable | `OSError`, `UnicodeDecodeError` | `project_specs: cannot read <path>`, exit 2, nothing written |
| A folder or the table is absent | nothing to read | read as holding no file, no row |
| `specs-absorb` without `CHANGE` | an empty argument | `specs-absorb: give CHANGE=<change id>`, exit 2 |
| The archive aborted, exit 0, nothing or a part written (P11, P12) | the change is not in `archive/` | `specs-absorb: <change> is not archived; nothing written`, exit 1; D-7 step 2 |
| Two open changes MODIFY one use case; the second drops the first's scenario (P13) | a `removed <scenario id>` line | D-7 step 3 |
| One change renames a use case that another MODIFIES (P14) | OpenSpec: `not found`, aborted | the second rebases its delta |
| An archive adds a use case with no row (P15) | foreign, in the change, a `UC-` header | exit 1; add the row, run the absorb again |
| Two branches changed one use case | git conflict | settle the use case, delete the copy, run `make specs-project` |
| `npx` absent; `npx` cannot fetch the pin | `shutil.which`; non-zero exit | the OpenSpec tests skip; the test fails |

## Risks / Trade-offs

- **RISK-1** An OpenSpec upgrade changes its length rules or rejects the marker. Medium, medium. Mitigated by the pin and `test_validate_use_case`; the spike also ran 2.4.1.
- **RISK-4** The archive drops blank lines in the owner's file. High, low. Accepted: no text is lost.
- **RISK-6** No script checks a project's scenario ids, rows or a Blue in the wrong folder. Medium, medium. Accepted: a no-go; D-7 states the rules.
- **RISK-10** Another EPIC changes `F`'s use case rows. Medium, low. Wanted: `test_fixture_is_valid` fails.
- **RISK-11** A regenerated copy needs a decision line in the guard (DEC-6). High, low. Accepted until `source-changes`.
- **RISK-12** A scenario tag fails under strict markers at a pytest raise. Medium, high. Mitigated by D-6; pytest-bdd is not installed here, so the test calls the hook.

## Open Questions

None.
