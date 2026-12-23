# Portfolio review, 2026-12-22: generated-views

Secondary input, never groomed.

**Decision (owner, 2026-12-22), in their words:** "look at all existent epics, and using subagents
start re-shaping and re-planning get them ready for implementation"; on rule P-0017: "Plan all four
now: override P-0017 for this round".

**Cluster:** main `generated-views`; nothing absorbed, nothing deferred.

## Changes made

| What | Why | The fact it rests on |
|---|---|---|
| "Parked" line replaced by "Planned ahead" | the PLAN is derived now | the decision above; the three predecessors are not archived, so `Starts after` stands |
| Shared files: three archived EPICs out, `mutation-on-changed-code`, `product-discovery`, `roadmap-dates` in | the old names no longer edit anything | `integrity-guard`, `conformance-and-drift`, `contracts-in-code` are in `openspec/changes/archive/`; the open proposals name the files |
| Appetite: the MEDIUM history line cut, `LARGE` kept | history belongs to the log, which holds it | `evidence/decisions-log.md`, 2026-12-21 |
| Baseline (b) reworded | a check reads `components.csv` today | `check_records.py` validates it against `records.yaml`; nothing compares it with the imports |
| Measure (c), one spec requirement, the capability line and a sentence in Why for the query set | DEC-11 had no measure and no spec | `proposal.md` and `specs/` before this review |
| DEC-11 names four queries, one per relation, and what it cannot ask | "the other queries" was open, and the seed's other questions need relations no record holds | `records.yaml` has only `shapes`, `refines`, `depends_on`, `supersedes`; the four were run with rdflib on the output of `render_records.py` (LinkML 1.12.1) and returned the seeded rows. The list itself is assumed |
| DEC-11 cites section titles, not seed line numbers | line numbers drift | the brief's rule |
| DEC-4 and one spec scenario: the `domain-no-io` ban is kept whole | the generated file replaces the scaffold's | `rules-to-checks` added `socket`, `subprocess`, `urllib`, `http` to `dot-importlinter.tmpl` |
| DEC-4 names `check_profile.py` and says the scaffold's file counts as hand-written | both meet the generated file | `limits.tsv` sets a floor on `.importlinter`; the template holds no generated marker |
| DEC-3 and DEC-10 name what the predecessors must first create | the files are not there today | the two templates are `.adoc`; `spec-stewardship` has no *Records at archive* passage |
| DEC-8: which runs CI skips | measure (b) would look proven while skipped | `.github/workflows/validate.yml` installs no import-linter |
| DEC-9 cites the clean build | the flag does not break a new scaffold | `architecture-records`, `evidence/acceptance.md`: exit 0 at `warn`, Antora 3.1.14 |
| "Assumed from unbuilt predecessors" (A-1 to A-9), RISK-5 | the PLAN is derived before they are built | proposals of `use-case-requirements` and `source-changes`, read 2026-12-22 |
| Two no-gos on delivered work; `render_records.py` joins the untouched files | nothing is planned twice | `port-contract-tests` checks ports, `rules-to-checks` the domain's I/O; neither reads `components.csv` |
| What Changes lists the files; `quality/setup-manifest.json` added | the list pointed at a PLAN that is gone; the manifest is derived from the scaffold | `git show eee2f0dd:openspec/changes/generated-views/tasks.md`; `conformance-and-drift` DEC-8 |

## Questions for the owner, with the answer assumed

1. Which queries make up the wider set? Assumed: the four of DEC-11.
2. MA 7's questions that need a code path, a service function or a component per step: assumed left
   out, because they need new relations in the record schema, a no-go here.
