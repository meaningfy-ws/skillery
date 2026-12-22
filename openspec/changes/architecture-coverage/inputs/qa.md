# Q&A record: `architecture-coverage`

Secondary input; never groomed. The EPIC (`proposal.md`) is the primary truth.

## What was read (2026-12-22, at `7d75a703`)

- The seeds `seeds/arc42-requirements.md` and `seeds/coverage-comparison.md`.
- `quality/architecture-records/records.yaml`; `docs/development/architecture-records.md`.
- `skills/architecture/SKILL.md` and its references `architecture-index-page.md`,
  `business-requirements-to-architecture.md`, `diagram-checklists.md`.
- The project templates: the architecture index page, `check_records.py`, `render_records.py`,
  `SECURITY.md.tmpl`; the fixture tables of `tests/fixtures/sample-project/`.
- `skills/meaningfy-code-review/SKILL.md` (the `security` lens);
  `skills/stack-operations/assets/templates/stack/README.md` (the Services table).
- The proposals of `source-changes`, `generated-views`, `use-case-requirements` and
  `product-discovery`, for the files they share with this EPIC.

fit: 4 · general (a change to the method and its project templates, none of the three defined kinds) · consulted: `architecture-records` DEC-1, DEC-2, DEC-14; `source-changes` DEC-1; `generated-views` DEC-1, DEC-11; `product-discovery` DEC-4

A note on the fit test: in a project, a new record kind or relation would stop at question 2 (a
modelling or architecture shape first). Here the change is to the catalogue's own schema of records,
and `product-discovery` DEC-4 added a record kind under the kind `general`; this EPIC follows that
precedent. The four gaps as shaped contradict none of the four questions. Flagged for the lead.

## Recorded failures (2026-12-22, from `seeds/coverage-comparison.md`, verified lines)

- **F-1** Deployment: a project cannot record where a component runs. No record kind, no relation,
  no section of the architecture page; one sentence of guidance in the `architecture` skill.
- **F-2** Risks and debt: a `risks.csv` row has no priority and no measure; technical debt has no
  home; a risk with its mitigation lives only in a PLAN and is archived with it.
- **F-3** Authentication, authorisation and threats: the walkthrough asks "with which access check"
  and the answer has no cell; no file under `skills/` matches "threat"; the `security` lens reviews
  code only.
- **F-4** Stakeholders and ranked goals: the drivers checklist asks for an owner per driver and for
  prioritised drivers; no column holds either; no table lists the stakeholders of the system.

## Owner statements

## Q: Should the four gaps be shaped, and as how many EPICs?
- Asked because: the comparison named four gaps the lead would act on.
- Answer (owner, 2026-12-22): "Yes please, shape and plan in subagents": the four as one EPIC.
- → DEC-1

## Q: How do the new facts relate to the docs and the architecture source?
- Asked because: a deployment section, a stakeholder table and a threat analysis are usually typed
  on a page.
- Answer (owner, 2026-12-22, relayed by the lead): maximise the single source of truth and the
  cross-management of artefacts as docs and architecture specs. Every new fact is a row or a column
  under `architecture/`, checked by `make check-records`; a page shows it only as a generated or
  included view; typed relations between records are preferred over prose. The lead's reading,
  marked as its own: `living-specification` applied strictly.
- → DEC-2

## Round answered by the owner, 2026-12-22 (relayed by the lead to the planning session)

The questions stand in the next section as they were put. Where an answer differs from the
recommendation there, the answer wins.

- **Where a component runs.** Answer: "Project rows": the project's `architecture/` gets `nodes.csv`
  (`DN-n`, with environment) and components get a `runs_on` relation; the infrastructure repository's
  stack README stays the source for image, address and data path only. → DEC-3 (owner)
- **Threats.** Answer: "One table": `risks.csv` gains `kind` (risk, debt, threat), `priority`,
  `measure` and the relations `concerns` (component or decision) and `mitigated_by` (rule, decision
  or contract); one id series `RK-n`. → DEC-4, DEC-5 (owner). This changes the shaped DEC-5, which
  let `concerns` name contracts and not decisions, and `mitigated_by` name no contract.
- **Risk source.** Answer: "RISK-n, then RK row": `RISK-n` stays the change's risk; a risk that
  outlives the archive is written as an `RK` row, then its only home; one sentence in the skill, no
  check. → DEC-6 (owner)
- **Required.** Answer: `make check-records` fails a planned or present risk, debt or threat row
  without priority and measure; draft rows may leave them empty. → DEC-4 (owner)
- Still assumed, on the shaper's recommendation, not asked: no contact column on a stakeholder row
  (DEC-7); the security review lens does not read threat rows (DEC-9); the C4 level 1 checklist wins
  over the template's protocol labels (cut from this EPIC in revision 1, 2026-12-22: it serves none of
  F-1 to F-4); the EPIC may start beside the open EPICs (the `Starts after:` line).

## Owner requirement, 2026-12-22: the surroundings that manage the artefacts

Stated after the round and called very important; relayed by the lead. The PLAN must specify the
surroundings that manage the architecture artefacts, not only the new columns:

1. **Human phases and artefacts.** For every artefact this EPIC adds or changes, say whether a human
   authors it (the source) or it is derived. For each human-authored one, name the phase in which the
   human acts and what they do: who writes the row, who reads it back (`read_by`, `read_on`,
   `architecture/readers.txt`), and what confirms it (`confirmation_strength`, `confirmation`). Use
   the existing read-back mechanism; add no second one.
2. **Derived artefacts.** For every derived artefact, name its generator, the one command that
   regenerates it, and the check that fails when it is out of step with its source. If it has no
   drift check today, say so plainly and either add the check as a task or hand it over by name to the
   open EPIC that owns it (`generated-views`, `source-changes`, `use-case-requirements`). Do not
   duplicate their work.
3. **Linter and guard.** Every new rule on a row or relation is a finding of `make check-records`
   with its message and a test (clean case and failing case); say at which assurance tier it blocks,
   and whether the integrity guard or the `source-changes` guard already covers the new tables.

To be put in `design.md` as one table, each empty cell marked as a gap with the task or hand-over
that closes it, and whatever the owner has not said marked as assumed. → DEC-12, D-7, D-8

## Second round answered by the owner, 2026-12-22 (relayed by the lead)

- **Invariants.** Answer: "Confirm all three": INV-1, INV-2 and INV-3 stand as written, each with its
  named tests. → `design.md`, *Invariants* (owner)
- **`risks.csv` against the `source-changes` check.** Answer: "RK rows go in a separate change": the
  check stays strict. A surviving risk is written by a small follow-up change after the archive; the
  owner accepts one more step for the human and that it can be forgotten. → DEC-6, RISK-7 (owner)
- **Rules table.** Answer: "Include rules.csv": a fourth included section on the architecture page, by
  include only, no typed copy; the reader sees each rule's text and status next to what cites it.
  → D-3, D-4, INV-3 (owner)
- **Release.** Answer: "No release before it lands": 4.7.0 waits until `architecture-coverage` is
  merged, so no project sees the looser risk rows. The lead records it in the roadmap. → RISK-1 (owner)

## The round as it was put (answered above, except the lines still assumed)

Each has the shaping session's recommendation, which the proposal carries as assumed until answered.

## Q: Is a threat a kind of risk row, or a table of its own?
- Asked because: a threat, a risk and a debt each need a priority, what it concerns and its measure.
- Options: (a) one table, `risks.csv`, with a `kind` of risk, debt or threat; (b) `threats.csv` as an
  eighth kind.
- Recommendation: (a). One home, one set of columns, one section on the page.
- → DEC-4, DEC-5 (assumed)

## Q: Which is the source of "where a component runs": the project or the infrastructure repository?
- Asked because: the stack README of the infrastructure repository has a Services table (service,
  image, address, data).
- Options: (a) the project's rows are the source of which component runs on which node in which
  environment; the stack README stays the source of image, address and data path, and a node row
  names its stack; (b) the stack README is the source and the project links to it.
- Recommendation: (a). The component ids live in the project; nothing is checked across the two
  repositories.
- → DEC-3 (assumed)

## Q: Does a stakeholder row hold a contact?
- Asked because: arc42 asks for role, contact and expectations; a project repository may be public.
- Options: (a) role and expectation only; (b) a contact column too.
- Recommendation: (a). A contact is personal data and goes stale; the role is enough to trace a
  driver to who wants it.
- → DEC-7 (assumed)

## Q: Are priority and measure required on a risk row?
- Asked because: an optional column would leave F-2 as it is.
- Options: (a) required once the row is planned or present; (b) optional.
- Recommendation: (a). The records kinds are not yet in a release (the page asks for a release newer
  than 4.6.0), so no released project breaks if this EPIC lands before a project fills `risks.csv`.
- → DEC-4 (assumed)

## Q: Which is the source of a risk: the PLAN's `RISK-n` or the `RK-<n>` row?
- Asked because: both hold a risk and a measure.
- Options: (a) `RISK-n` stays the risk of the change; one that stays true after the archive becomes
  an `RK` row planned by that change; (b) every `RISK-n` is also a row; (c) no rule.
- Recommendation: (a), as one sentence in the `architecture` skill's Records rule. No check.
- → DEC-6 (assumed)

## Q: Does the `security` review lens read the threat rows?
- Asked because: gap 3 says "designed, not only reviewed in code".
- Options: (a) the lens stays as it is; the design is checked by the walkthrough and
  `check-records`; (b) the lens also checks the code against the threat rows.
- Recommendation: (a). (b) changes a reviewer's behaviour, which needs its own recorded failure and
  scenario.
- → DEC-9 (assumed)

## Q: The context diagram shows protocols, the L1 checklist forbids them: which wins?
- Asked because: the comparison found the contradiction; it is adjacent to the four gaps.
- Options: (a) the checklist wins, the template's diagram drops the protocol labels, in this EPIC;
  (b) the template wins and the checklist changes; (c) out of this EPIC.
- Recommendation: (a). One template edit and one test line; the skill already says "L1–L2 hold no
  contract detail".
- → cut in revision 1, no decision

## Q: Does this EPIC start beside the open ones, or after `source-changes`?
- Asked because: it edits `records.yaml`, `check_records.py`, `render_records.py` and the fixture,
  which `product-discovery` and `source-changes` also edit.
- Options: (a) `Starts after:` names only `architecture-records`; the second to land rebases;
  (b) start after `source-changes` is archived.
- Recommendation: (a). It depends on nothing the open EPICs build.
- → the `Starts after:` line (assumed)

## Not asked, for the planning session's first round

- The invariants (which facts must stay true), the risks of the EPIC and the test-scenario
  interview: the shaping session could not ask the owner. Candidates are in the proposal's success
  measure and rabbit-holes; none is confirmed.
- Assumed without a question, each marked in the proposal: threat prompts in the skill name no
  method by default (DEC-9); the deployment rows are allowed at every tier that checks records and
  are never required (DEC-3); a priority is a positive integer, 1 highest (DEC-4, DEC-8).
