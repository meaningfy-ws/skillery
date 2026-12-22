# Amendments for the lead

What other changes need so that this one and they are both right. This change edits none of their
files. Each entry says what holds here if the amendment is not made. `source-changes` D-6 needs none:
the owner keeps that check strict (2026-12-22), and DEC-6 follows it.

## AM-1

**To `source-changes`, D-4 step 2 and task 2.1.** Its step reads "all seven tables (names from
`architecture-records`)"; a planned `DN-2` in `nodes.csv` is never flipped, then its D-5 reports `names no
open change`. `flip_records.py` is installed in documentation-only projects, where `check_records.py` is
not, so it cannot import `TABLES`.

- D-4 step 2, replace "Read all seven tables (names from `architecture-records`), sorted, before
  writing any:" with "Read every `*.csv` file directly in `<tables-dir>`, sorted by name, before writing
  any:". The folder is then the table list. Step 3 already skips a file without `id`, `status` or
  `realised_by`.
- Task 2.1, Steps, add: "`test_flip_reads_every_table`: a planned `DN-2` in `nodes.csv`, a table no script
  names, becomes present".
- Not made, `source-changes` lands first: task 2.13 here makes the same edit. Not made, it lands second:
  its own D-5 fails the first planned node at its archive; nothing here can prevent that.

## AM-2

**To `generated-views`, DEC-11, D-10 and tasks 3.1 and 3.3.** Its four queries cover the four relations
that existed; an empty `guarded_by` or `mitigated_by` cell is a gap this change makes visible on the page
only.

- DEC-11, add to the list, and "four" becomes "six": "`guarded_by`: which contract has no guard;
  `mitigated_by`: which threat has no mitigation". Its owner approved the query set and assumed the list,
  so the lead decides whether to ask.
- Task 3.1, add two files, `records-unguarded-contracts.rq` and `records-unmitigated-threats.rq`, each
  with a test: CT-1 with an empty cell is the exact answer; a threat with no `mitigated_by` is, and a risk
  or a debt with none is not. D-10 and `test_queries_installed` count six.
- It needs this change on `develop` first: the relations are not in the schema before it.
- Not made: accepted. An empty cell is allowed (DEC-5) and is read on the page.

## AM-3

**To `product-discovery`, task 0.1.** Both changes modify "Records are instances of the schema, kept as
one table per kind" and "Ids and relations" of the spec `architecture-records`; an archive replaces a
whole requirement.

- Steps, add: "Write it last, just before the archive. When `architecture-coverage` is archived, copy both
  requirements from `openspec/specs/architecture-records/spec.md` as they then stand, with its nodes,
  stakeholders and five relations, and add the screen kind."
- Done when, add: "`test_spec_names_every_table` passes on the archive branch".
- Not made: that test (task 2.10 here) fails on the archive that loses a table or a relation, whichever
  change is second. If this change is second, task 2.12 merges.
- `artefact-governance` also modifies this spec. The same rule holds for it if it modifies either of the
  two requirements.

## AM-4

**To `artefact-governance`, when it is planned.** It owns the registry of artefacts and the generated
overview; it is shaped, not planned. The artefacts of this change are rows of that registry once both
have landed, whichever is second:

| Artefact | Source or derived | Person acts | Check |
|---|---|---|---|
| `nodes.csv`, and `runs_on` in `components.csv` | source | "Verify and trace" | `make check-records` |
| `stakeholders.csv`, and `owned_by` and `priority` in `drivers.csv` | source | "Drivers" | `make check-records` |
| `risks.csv`, and `guarded_by` in `contracts.csv` | source | walkthrough, access-check question; a surviving `RISK-n`: a follow-up change | `make check-records` |
| The included sections of the architecture page | derived, from the tables | nobody | the docs build |

- Its lint that each table of the records schema has a row then fails until `nodes.csv` and
  `stakeholders.csv` have theirs, so the second to land adds them.
- Not taken by it, and by no other EPIC: whether `build/architecture.ttl` is fresh, and the drift of a
  project's own page prose. Both are accepted in D-7 here, with the reason.

## AM-5

**To `product-discovery`, D-10 and task 1.5.** D-10: add `architecture-coverage` beside `source-changes`, with
`records.yaml`, `render_records.py` and the spec of AM-3. Task 1.5: name the screens and write no number
of tables; the cell reads "the record tables" once task 2.7 here has landed. Its D-3 stays as it is: exit
2 with `raise QUALITY_VERSION` is right for a header-only table too (the error matrix of `design.md`).
