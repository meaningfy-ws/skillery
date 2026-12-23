# Shaping record: artefact-governance (2026-12-22)

Secondary input, never groomed. Shaped by a shaping subagent, which cannot ask the owner: the open
round below goes to the main session, which asks the owner and returns the answers.

`fit: 4 · general · consulted: living specs architecture-records, living-specification, test-integrity-guard, assurance-profile; no driver, ADR or C4 view exists for the catalogue`

Questions 1 to 3 are no: the EPIC adds no container, no model concept and no optional field. It adds
checks, Makefile targets, a workflow line and a registry file, so it is a general shape, a change to
the method and its project templates.

## Input set

- `seeds/recheck-artefact-management.md`: the re-check of 2026-12-22, by a read-only subagent, not
  verified by the lead; its last section holds what the shaper re-read.
- `seeds/handover-architecture-coverage.md`: the hand-over part of the planner's report on
  `architecture-coverage`; not verified by the shaper.
- Read in the shaping worktree at `7b563a47`: `skills/project-setup/assets/templates/root/Makefile.tmpl`
  (target list), `templates/ci/ci.yaml.tmpl`, `ci-doc-only.yaml.tmpl`, `_reusable-tests.yml.tmpl`
  (its `make` lines), `templates/quality/check_test_integrity.py` (head), `project_specs.py` (head),
  `skills/assurance-profile/assets/tiers.tsv`, the two workflow files of `architecture` and
  `conceptual-modelling` (gates), `skills/architecture/SKILL.md` and
  `references/architecture-index-page.md` (status words), `skills/living-specification/SKILL.md`,
  `docs/development/architecture-records.md`, `openspec/changes/source-changes/proposal.md` (in
  full) and its `design.md` headings, `generated-views/proposal.md` (DEC-1, DEC-11), the screen
  lines of `product-discovery/design.md`, `use-case-requirements/tasks.md` (counts) and its RISK-6.
- Method: `epic-planning` with `plan-shapes.md`, `living-specification`, `AGENTS.md`.

## The owner's words (2026-12-22)

- O-1: "we absolutely want to maximise the singles source of truth and cross management of artifacts
  as docs and architecture specs" (spelling as typed).
- O-2: "Will you plan implementing surroundings and clran linter and management guardian scrpits for
  architecture artefacts? We have to have a clear human interactiokn phases vand artefacts, and then
  some other ones, that are in fact source of truth are derived and carefully managed and kept in
  synch. I hope you plan for that. It is very important. Re check that this aspect is specified in
  the existent epics."
- O-3 (answer to the lead's question on where the unowned gaps go): "New EPIC plus amendments": one
  new EPIC, artefact governance, takes the unowned gaps and the overview page; the conflicts are
  fixed by small amendments to `source-changes`, `product-discovery` and `generated-views`, each
  re-gated; `architecture-coverage` keeps its four gaps and its own artefact table. The lead does
  the amendments, not this EPIC.
- O-4 (answer on CI): "Yes, at Standard and Critical": the scaffolded workflow runs the enforced
  checks of the project's tier, so a pull request cannot merge with records or projections out of
  step; it reverses the earlier "light CI" choice for these checks only. The lead's question named
  `check-records`, `check-specs`, `check-integrity` and `check-architecture`.

Resulting decisions: O-1 and O-2 are DEC-1; O-3 is DEC-2; O-4 is DEC-7.

## Failure cases (the recorded failures this EPIC answers)

All read on 2026-12-22 at `7b563a47`; none was run. The PLAN's first task records what the merged
scripts print (the baseline).

- **F-1 A target the scaffold names does not exist.** `AGENTS.md.tmpl` and `scaffold.sh` tell the
  reader to run `make generate-models`; the modelling workflow's gate `generate` runs it; the
  Makefile template has no such target, no `check-models` and no tier row. `linkml-engineering`
  gives both recipes as text to copy.
- **F-2 A pull request merges with records out of step.** The scaffolded CI runs `validate-spine`,
  `lint` and `check-bindings`. `check-records`, `check-specs`, `check-integrity` and
  `check-architecture` block only a local `make check-all`.
- **F-3 A row may name a file that is not there.** `docs/development/architecture-records.md`: "The
  check does not test that the file exists." It holds for a decision's page, a contract's file and a
  use case's file.
- **F-4 A use case file is unchecked in a project.** `use-case-requirements` RISK-6, accepted there
  as a no-go: no script checks a project's scenario ids, rows or a Blue use case in the wrong folder.
- **F-5 Two status vocabularies.** `architecture` says Proposed, Accepted and Partly accepted; the
  tables say draft, planned and present; nothing maps one to the other.
- **F-6 A navigator gate that cannot pass, and one that passes for the wrong file.** `drivers` looks
  for `**/architecture/index.*`, while the scaffold's page is
  `architecture/modules/architecture/pages/index.adoc`; `c4` looks for a file name holding "C4",
  while the scaffold draws the views inside that page; the modelling gate `examples`
  (`**/examples/**`) is met by the record tables' folder. Read from the globs, not run.
- **F-7 No place gives the whole picture.** Four pages each hold a part (seed, section 4); none lists
  the sources, the derived artefacts, who acts and the check for each.

## The cut, item by item

| Item of the brief | Owned today by | Decision |
|---|---|---|
| The overview | nobody | In: DEC-3, DEC-4 |
| `generate-models`, freshness check, tier row | `source-changes` DEC-9 owns only the model's path and `MODEL_DIR` | In: DEC-5 |
| A row's `file` exists | nobody | In: DEC-6 |
| Contract files outside `architecture/` watched | the guard on the source is `source-changes` DEC-2 | Out: an amendment to `source-changes` (owner question 4) |
| Use case files: form, scenario ids, rows | `use-case-requirements` RISK-6 (accepted gap); its D-7 states the rules | In: DEC-6 |
| Use case scenario to Gherkin scenario | nobody; `invariant-trace` is the nearest deferred row | Later change (owner question 5) |
| Read-back or drift for C4 views and page prose | the edit is reported by `source-changes` DEC-2; the single-home lint is deferred by `generated-views` DEC-1 | Out (owner question 6) |
| A named phase for the components, risks and rules tables | nobody | In, as a column of the registry: DEC-3 |
| The architecture checks in CI | nobody | In: DEC-7 (owner) |
| ADR status words | nobody | In: DEC-8 (owner question 3) |
| Navigator gate globs | `source-changes` changes only the `model/**` globs | In: DEC-9 |

## Round 1, open (for the owner; the proposal carries each recommendation as assumed)

1. **Reach of the overview.** (a) The registry ships into each project and the project's docs page
   includes it, and the catalogue's page is generated from it. (b) The catalogue's page only.
   Recommend (a): the owner asked for clear phases and artefacts in the work, and an include is not
   a copy.
2. **Tier of the model freshness check.** (a) off, enforced, enforced, passing where a project has
   no model. (b) off, advisory, enforced. Recommend (a): `project-setup` already calls "codegen in
   sync" a product gate.
3. **ADR status words.** (a) The row's status is the only status; `architecture` maps its words once
   (Proposed is draft; Accepted is planned or present) and then uses the row words. (b) Keep both and
   add a mapping table. Recommend (a).
4. **Contract files outside `architecture/`.** (a) An amendment to `source-changes`: its guard also
   watches a file that a row's `file` cell names. (b) A later change after `source-changes`. (c)
   Leave unwatched. Recommend (a): it is one more path rule in a guard that is not built yet.
5. **Use case scenario to Gherkin coverage.** (a) A later change, a deferred roadmap row beside
   `invariant-trace`. (b) In this EPIC. Recommend (a): it needs a convention for citing a scenario id
   in a feature file, which no project has.
6. **C4 views and page prose.** (a) Out: the page is a human source with no derived copy; the
   `source-changes` guard reports each edit and the existing `read-back:` line records the reading.
   (b) In: a checked read-back for the page. Recommend (a).
7. **Which checks CI runs.** (a) Every check the registry marks as an architecture check and the
   tier enforces, so the model freshness check and later ones join without an edit. (b) The four
   named in O-4, fixed. Recommend (a).
8. **Order.** (a) Beside the open EPICs; the second to land rebases the shared files. (b) After
   `source-changes`. Recommend (a): `source-changes` waits for a project the owner has not named.

## Round 1, answered (2026-12-22, brought by the lead)

The quoted words are the owner's choice; the sentence after them is the lead's rendering.

- Q1 "Project and catalogue": skillery publishes the overview in its docs, and every scaffolded
  project includes the shipped registry in its own docs site; an include is not a copy. → DEC-4, owner.
- Q3 "Row status only": draft, planned, present is the one vocabulary; one sentence maps the ADR words
  to it and the ADR page carries no status of its own. → DEC-8, owner.
- Q4 "Amend source-changes": its guard also watches every file that a record row's `file` cell names,
  wherever it lives; one guard, one place. → an amendment the lead makes; a no-go here.
- Q6 "Add a checked read-back": the page gets a read-back record (who read it, on which date, against
  which state of the records), and a check fails when the records changed after that date. Chosen
  against the shaper's recommendation, as the only human-phase gap otherwise left open. → DEC-11, owner;
  the item moves from Out to In.
- Not asked, still assumed on the shaper's recommendation: Q2 (DEC-5, tier `off enforced enforced`),
  Q5 (scenario to Gherkin: `scenario-trace`), Q7 (DEC-7, the list read from the registry and the tier),
  Q8 (beside the open EPICs).
- O-5, the owner, same day, standing for this EPIC, as the lead passed it on: maximise the single
  source of truth and the cross-management of artefacts as docs and architecture specs; clear human
  interaction phases and artefacts; derived artefacts carefully managed and kept in sync; clean
  linters and guard scripts.

- O-6, the owner, same day, as the lead passed it on: "It is okay if the epics exceed the budget by up
  to 20%". The lead's reading: the ceiling here is 39,321 bytes for proposal, design and tasks (LARGE,
  32,768, plus 20%), and the page read-back is neither split off nor squeezed. `make lint` enforces
  32,768 until the lead changes it.

## Round 2, open

From gate run 1 and the plan attack, 2026-12-22, as sent. The answers are in the next section.

- **OQ-1 Where the generated Python model goes.** (a) `$(MODEL_DIR)/generated/`, all four files. (b) The
  package, as `conceptual-modelling` says today. Recommend (a): the scaffold has no `models/` package.
- **OQ-2 Phases no workflow file names.** Components and contracts in `architecting/c4`; risks, rules
  and the layer contract in `architecting/decide`; the readers' list in `architecting/drivers`.
  (a) As listed. (b) Another phase for any of them. Recommend (a).
- **OQ-3 A planned row whose file is built later.** (a) A planned decision needs its page; every other
  planned row may name a file that does not exist yet, and its present row needs it. (b) Every planned
  row but a use case needs its file, so a placeholder contract is written at design time. (c) No planned
  row needs one. Recommend (a): a decision is its page, a contract is written by the change that builds it.
- **OQ-4 Where the page's read-back is kept, and an unattended lead.** Place: (a) a file of its own,
  `openspec/architecture-read-back.txt`. (b) Line 1 of the page, with an exception in the guard and in
  `check-fit` of `source-changes`, which the owner keeps strict. Recommend (a). Unattended lead: (a) it stops before
  the merge with the question under *Open* in `handover.md`, and a person records the reading. (b) The
  check warns instead of failing when no person is there. Recommend (a): DEC-11 says never an agent.
  The usual way round it: the person who reads the planned rows back while shaping reads the page then.
- **OQ-5 Who the overview names as the one who confirms.** (a) It follows from how the reading is
  recorded: a person on `readers.txt`, the reader in `inputs/qa.md`, the phase's human opponent, or whoever
  approves the pull request. (b) The human role `developer`, whose trigger closes each architecting
  phase. (c) A typed column in the registry. Recommend (a): the opponent of most phases is an agent, and
  (c) is a second copy.
- **OQ-6 How a project's own generators join.** (a) A Makefile macro, `model-extra`, and a flags
  variable, which both targets run in the temporary folder. (b) `check-models` compares the four stock
  files only and leaves other files alone, unchecked. Recommend (a): those files drift too.
- **OQ-7 What a contract's `file` may name.** (a) A file inside the project, or an `https://` address,
  which the check lets pass unread. (b) A file inside the project only; a contract kept elsewhere has an
  empty cell. Recommend (a): an upstream service publishes its own contract.
- **OQ-8 A rejected or superseded decision.** (a) No new word: a superseded decision keeps its row and
  page, and its successor's `supersedes` cell says so; a rejected one was never accepted, so its draft
  row and page go and the change's log keeps the reason. (b) A fourth status, `retired`. Recommend (a):
  the owner chose three words (Q3).

## Round 2, answered (2026-12-22, brought by the lead)

Every recommendation is accepted. The quoted words are the option the owner chose; the sentence after
them is the lead's rendering.

- Invariants, "Confirm all six (Recommended)": INV-1 to INV-6 of `design.md`, as restated after gate run 1.
- OQ-4, both parts, "Own file, bot stops (Recommended)": the record is
  `openspec/architecture-read-back.txt`, outside `architecture/`; a bot never types a reader's name: it
  stops before the merge and waits for the owner. → D-6, DEC-11.
- OQ-3 and OQ-7, "Decisions only; path or https (Recommended)": while planned, only a decision needs its
  page; present rows always need their file; a contract's file is a file inside the project, or an
  `https://` address the check passes unread. → D-4, DEC-6.
- OQ-1, OQ-2, OQ-5, OQ-6 and OQ-8, "Accept all five (Recommended)": the generated Python model stays in
  `model/generated/` (D-3); components and contracts are in the phase `c4`, risks, rules and the layer
  contract in `decide`, readers in `drivers` (`evidence/registry-rows.md#the-rows`); the confirmer follows
  from how the reading is recorded, never from an agent's role (D-1); a project's own generators join
  both targets through one macro (D-3); no new status word: a superseded decision keeps its row, a
  rejected draft is removed (D-8).

## Facts from the lead, not verified by the planner

`architecture-coverage`, planned in another worktree, adds the kinds node (`DN-n`) and stakeholder
(`SH-n`), columns on risks, drivers, components and contracts, and four included tables on the
architecture page (nodes, stakeholders, risks, rules).

## Never asked, still assumed

- DEC-3: that the registry is a file with one row per artefact.
- DEC-5, Q2: the tier `off enforced enforced`.
- DEC-6: that the use case form check runs under `make check-specs`, with no new target or tier row.
- DEC-7, Q7: that the list is read from the registry and `CHECKS`; D-7: on pull requests only.
- DEC-9, D-9: the three globs, `model/instances/**` among them.
- Q5: the scenario to Gherkin coverage as a change of its own, `scenario-trace`.
- Q8: running beside the open EPICs.
- The phases of `screens`, `nodes` and `stakeholders` in `evidence/amendments.md` (AM-5, AM-6).
- The risks `design.md` accepts: RISK-1, RISK-2 and RISK-7.
- The test scenarios: the planner's, from the success measure and the answers above.
