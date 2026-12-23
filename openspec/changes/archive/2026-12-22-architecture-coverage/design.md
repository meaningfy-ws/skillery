> Derives from: `architecture-coverage` EPIC (`proposal.md`)

## Records touched

None: this repository keeps no `architecture/` tables. The schema, the template and the fixture are.

## Context

`check_records.py` validates each row with LinkML, then resolves the relations its `RELATIONS` map
names, one target class per slot. The scaffold ships two of seven tables. Before:
`evidence/baseline.md#eight-states`. The schema and script were run: `evidence/spike.md#several-kinds`.

## Goals / Non-Goals

Goals: the four gaps close with rows, relations and includes. Non-goals: the proposal's No-gos.

## Decisions

### D-1 One slot may name several kinds
`concerns` and `mitigated_by` have the range `Record`, a pattern on the slot names the allowed ids
(`C`, `ADR`; `XC`, `ADR`, `CT`), and the script resolves `Record` as the union of all ids. Because: 8
of 8 states gave one line each. So: `RELATIONS` keeps one string per slot, the form
`product-discovery` and `render_records.py` use. Not: a slot per kind; a list of targets in the
script, a second home of the rule. Text: `evidence/schema.md#risk-links`.

### D-2 Every field rule is in the schema
One class rule on `Risk` requires `priority` and `measure` at `planned` or `present`; `kind` and a
node's `environment` (free text, not blank) are always required; `expectation` is optional. `priority` is
a string with a pattern, since a CSV cell reaches LinkML as a string. So: a row's place in the file is
its rank on the page, and a query casts the value to a number. The columns land optional, the fixture
is filled, then the rule lands; every task ends green.

### D-3 The scaffold ships each included table with its header
Because: an include of a missing table exits 0 and publishes "Unresolved include directive"
(`evidence/spike.md#missing-include`). A header alone builds clean and passes the check. So: `nodes`,
`components`, `contracts`, `risks`, `rules` and `stakeholders` ship with no row; `scaffold.sh` copies the
folder and needs no edit.

### D-4 Four sections, by include
Stakeholders before the drivers; Deployment (nodes, components) after the key flows; Risks (risks,
contracts) and Cross-cutting rules after the decisions; `evidence/texts.md#page-sections`. Because: the
reader sees a rule's text and status next to what cites it (owner). The check accepts a draft rule as a
guard: a reference resolves to any row (`architecture-records` DEC-14).

### D-5 The skill grows by 349 bytes
From 24,120 to 24,469 of 24,576. The exact text and its six cuts: `evidence/texts.md#architecture-skill`.

### D-6 Shared files: the second to land rebases

| File | Shared with | Risk, and what the second does |
|---|---|---|
| `records.yaml`, `check_records.py`, `render_records.py` | `product-discovery` | Low: both add entries to the same maps; keep both. The union line covers its screens |
| `check_records.py`, the fixture project | `source-changes`, `artefact-governance` | Medium: `source-changes` rates the script CRITICAL, so 1.1 to 1.5 add one relation or two each. It edits `main`, this change does not |
| `flip_records.py` | `source-changes` | Medium: a fixed list of tables leaves a planned `DN` or `SH` row planned; 2.13, AM-1 |
| Spec `architecture-records`, two requirements | `product-discovery` | High: an archive replaces a whole requirement; 2.10 sees a loss, 2.12 merges; AM-3 |
| `architecture-records.md` | `generated-views` | Low: other sections of the page |
| `living-specification/SKILL.md` | `source-changes`, `product-discovery`, `artefact-governance` | Low: two table rows; re-measure its 6,144 bytes |
| `architecture/SKILL.md`, its index page reference | `artefact-governance` | Medium: 107 bytes are free (RISK-3); re-measure |

AM-1 to AM-5 are what other changes need from the lead: `evidence/amendments.md#am-1` and on.

### D-7 Who keeps each artefact in step
A row typed by hand is written by the session that designs, with the owner; a person listed in
`architecture/readers.txt` reads it back (`read_by`, `read_on`) before it is `planned` or `present`;
its `confirmation_strength` and `confirmation` say what proves it.
| Artefact | Human or derived | Phase and who acts | Generator or command | Check that keeps it in step | Owner EPIC |
|---|---|---|---|---|---|
| `stakeholders.csv`; a driver's `owned_by`, `priority` | human | "Drivers", as above | typed | `make check-records` | this |
| `nodes.csv`; `runs_on` | human | "Verify and trace", as above | typed | `make check-records`; against what is deployed: **gap**, accepted (DEC-3) | this |
| `risks.csv` threats; `guarded_by` | human | walkthrough, access question, as above | typed | `make check-records`; no list of empty cells: **gap**, `generated-views`, AM-2 | this |
| `risks.csv` risks, debts | human | the design session; for a `RISK-n`, a follow-up change after the archive | typed | `make check-records`; that a `RISK-n` was carried over: **gap**, accepted by the owner (RISK-7) | this |
| The order of `risks.csv` | human | whoever writes the row | typed | none: **gap**, accepted: the schema sees one row at a time (D-2) | this |
| A row edited after its reading | human | the changing session; read again | typed | none today: **gap**, `source-changes` D-2 | `source-changes` |
| `planned` to `present` | derived | archive, the steward | by hand today; `source-changes` D-4 gives `make records-flip` | none today: **gap**, `source-changes` D-5; AM-1 | `source-changes` |
| The page `index.adoc` | human prose, tables by include | design session | scaffolded once | 2.4 tests the template; a project's own page: **gap**, accepted: its prose is the project's, and no script judges prose | this |
| The tables on the site | derived | docs build | `make build-docs` | rebuilt each time, untracked; a missing table passes: **gap**, `generated-views` D-7 | `generated-views` |
| `build/architecture.ttl` | derived | whoever queries | `make records-rdf` | none: **gap**, accepted: made on demand, never committed, so run the command before a query | none |
| The registry of artefacts and its overview | registry human, overview derived | not built | not built | **gap**: the rows of this table join it when it lands, AM-4 | `artefact-governance` |
| `.quality/` schema copy | derived | any check run | `make quality-fetch` | `QUALITY_VERSION`; an old pin with a node row is a traceback: **gap**, `product-discovery` D-3 | `product-discovery` |
| The scripts in a project | derived copy | set-up | `scaffold.sh` | `make check-setup`, report only | exists |
| `bundles/`, `setup-manifest.json` | derived | builder | `make bundles` | `tests/test_setup_manifest.py`, `make validate` | exists |
| The how-to's table list; the spec's | human | builder | typed | 2.8 and 2.10 compare them with `TABLES` | this |

### D-8 The rules, their messages and where they block
The clean case of every rule is `test_valid_set_passes` on the filled fixture, and the test named here.

| Rule | Finding, after `<table>: <record>: ` | Clean; failing test |
|---|---|---|
| Five relations resolve | `runs_on: cites DN-9, which no Node defines` | `test_empty_relation_cells_pass`; `test_new_relation_dangling_fails` |
| `concerns`, `mitigated_by` name allowed kinds | `concerns: 'XC-1' does not match …` | the fixture; `test_risk_link_to_wrong_kind_fails` |
| `kind` is one of three, never empty | `kind: 'issue' is not one of …` | the fixture; `test_risk_kind_fails` |
| `priority` of a risk or a driver is 1 or more | `priority: '0' does not match …` | the fixture; `test_priority_form_fails` |
| `measure`, `environment` are not blank | `measure: ' ' does not match …` | the fixture; `test_blank_cell_fails` |
| `priority`, `measure` present when planned or present | `priority: 'priority' is a required property in /` | `test_draft_risk_needs_neither`; `test_present_risk_needs_priority_and_measure` |
| A node has an environment | `environment: 'environment' is a required property in /` | the fixture; `test_node_without_environment_fails` |
| Ids are `DN-<n>`, `SH-<n>` | `id: 'N-1' does not match '^DN-[0-9]+$' in /id` | the fixture; `test_new_kind_id_form_fails` |

`expectation` has no rule; `test_stakeholder_needs_no_expectation` holds that.
**Tier:** the `records` row of `tiers.tsv` stands: off at Script, enforced at Standard and Critical.
**Guard:** `check_test_integrity.py` does not watch `architecture/`: a **gap** `source-changes` D-1 and D-2
close for every file of the folder.

## Algorithm / approach

1. Read each table of `TABLES`; split the cells named in `RELATIONS` on spaces.
2. Validate each row against its class: patterns, `kind`, the risk rule.
3. Collect the ids per class, then `ids["Record"]` as their union.
4. For each relation cell that passed step 2, report each id its target set lacks.

Example: `C-9` in RK-1's `concerns` gives `risks.csv: RK-1: concerns: cites C-9, which no Record
defines`; `XC-1` there stops at step 2.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Test `kind` or status in the script | The schema rule (D-2) | Two homes drift |
| Type a row into the page | Include the table | DEC-2 |
| Ship a sample risk row | Header only | A project would publish a made-up risk |

## Invariants

Confirmed by the owner, 2026-12-22 ("Confirm all three", `inputs/qa.md`).

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | In a set that passes `make check-records`, every id in the five new relations is carried by a row of a kind that relation allows | state | `C-1` runs on `DN-1`, which has a row; `DN-1`'s row is gone | create: a row appended; update: a cell edited; replace: a table without the row; delete: the target row; bulk or import: several rows appended; internal: none | schema, `check_records.py` | create `test_appended_risk_dangling_fails`; update `test_new_relation_dangling_fails`; replace `test_replaced_node_table_fails`; delete `test_deleted_node_fails`; bulk `test_appended_risks_dangling_fail` |
| INV-2 | In a set that passes, every planned or present risk, debt or threat has a priority and a measure | state | present `RK-1` with `1` and a measure; its measure emptied | create: a row appended; update: a cell emptied, or draft made present; replace: an eight-column table; delete: none; bulk or import: several rows appended; internal: none | schema | create `test_appended_risk_without_priority_fails`; update `test_present_risk_needs_priority_and_measure`; replace `test_old_risk_table_fails`; bulk `test_appended_risks_without_priority_fail` |
| INV-3 | Every table the scaffolded page includes is shipped, with the columns of the schema-valid sample | state | the page includes `nodes.csv` and `rules.csv`, both shipped; one is removed | create: an include added; update: a header changed; replace: a table swapped; delete: a table removed; bulk or import: none; internal: the scaffold's copy | `project-setup` templates | create, delete `test_page_includes_are_shipped`; update, replace `test_template_headers_match_schema`; internal `test_scaffold_ships_the_included_tables` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A relation cites a missing id or a wrong kind | step 4; the pattern | one line, exit 1; fix the cell |
| An eight-column `risks.csv` with rows | the schema | planned or present: three lines, `kind`, `priority`, `measure`; draft: one, `kind`; fill them |
| New scripts, an old pin, a node row | today a traceback, exit 1; with `product-discovery` D-3 `the schema has no class Node; raise QUALITY_VERSION`, exit 2 | raise the pin, the first step of the move (2.8) |
| The same, `nodes.csv` with a header only | today silent, exit 0; with `product-discovery` D-3 the same line, exit 2 | the same: the table is there, so the pin is wrong. No release causes it (RISK-1), only a pin on a commit of `develop` |
| An old script, the new schema | `is not of type 'array'` lines | copy the two scripts again (2.8) |
| The sections copied into a kept page, no header files | "Unresolved include directive" on the page, exit 0 | add the header files first (2.8) |
| A development change edits `risks.csv` | `source-changes` D-6: `needs an architecture shape` | take the row out; a follow-up change writes it after the archive (DEC-6) |

## Risks / Trade-offs

- RISK-1 A release ships the looser risk rows first, and its projects fail on upgrade. Likelihood low,
  impact medium. Condition (owner): 4.7.0 waits until this change is merged; the lead records it in the
  roadmap.
- RISK-2 The rows are filled once and go stale. Likelihood medium, impact medium. Mitigation: the skill
  names the moment (DEC-9), `source-changes` D-2 the re-reading. The rest is accepted.
- RISK-3 107 bytes stay free in the `architecture` skill. Likelihood medium, impact low: lint fails, and
  the next change cuts first. Accepted.
- RISK-4 Two changes modify one spec requirement and the second archive drops the first's text.
  Likelihood high, impact high. Mitigation: 2.10, 2.12, AM-3.
- RISK-5 With `source-changes` D-2, filling an empty cell of a present row, or re-ranking a present
  risk, is `present record rewritten`. Likelihood high, impact low. Mitigation: the skill and the how-to
  say to add a planned row beside it. A column added and filled in one branch is no rewrite there.
- RISK-6 `flip_records.py` skips the new tables. Likelihood medium, impact medium: the row stays planned
  and fails the next check. Mitigation: 2.13 when it is on `develop` first, AM-1 when it is not.
- RISK-7 The follow-up change is forgotten, and a surviving `RISK-n` stays only in the archived PLAN.
  Likelihood medium, impact medium. Accepted by the owner, 2026-12-22, with the extra step.

## Open Questions

None.
