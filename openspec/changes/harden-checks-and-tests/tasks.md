<!-- PLAN (tasks half), derived 2026-11-14; attack and the developer's round-8 answers folded in.
     Three stages, each its own PR into develop. [A] marks a task that reads EPIC A's delivered
     files (design D-12). Revised 2026-11-14 by owner decision (design D-28, D-29: tasks 2.1
     to 2.4 and 2.7); not gated again. Revised 2026-11-15 by owner decision (design D-30 to
     D-34, from ../delivery-process-and-tools/inputs/reassessment-2026-11-15.md): the tester's
     condition and the result line moved to delivery-process-and-tools, task 2.3 removed, no
     example code in a skill, stage 1 in a tool side and a prose side; not gated again.
     Revised again 2026-11-15 by owner decision (design D-35): the weekly mutation runs are
     dropped, tasks 3.5 and 3.6 removed; not gated again. Reconciled 2026-11-15 with the
     delivered tool side (D-36 to D-40) and with project-setup's move to uv (PR #248). Revised
     2026-11-15 by owner decision (D-41): the project-setup part of the prose side goes first.
     Revised 2026-11-16 after lean-skills was archived (D-42 to D-46): tasks 1.12, 2.5, 3.3 and
     3.7 adjusted to the lean text and the budget; not gated again (S-10).
     Re-shaped 2026-12-03 by owner decision (proposal DEC-16, DEC-17; design D-49 to D-60):
     stages 2 and 3 re-derived (#389 folded into stage 2; the L3 judgement out of stage 3);
     open stage-1 tasks 1.7 and 1.12 adjusted; done tasks unchanged. To be gated again. -->


> Derives from: EPIC `harden-checks-and-tests` ([`proposal.md`](proposal.md)); design in [`design.md`](design.md).

## 1. Stage 1: `quality/`, the Ruff selection, the Semgrep rules and "Checked by"

*Revised 2026-11-15 (D-34):* stage 1 is two pull requests. The **tool side** adds no skill
prose and is free now (wave 1). The **prose side** is every line written into a skill; it waits
for stage 1 of `lean-skills` and its pilot on `cosmic-python` (wave 3) and is written as sorted
in D-33. Each side ends with the checks of task 1.16.

| Side | Tasks |
|---|---|
| Tool side | 1.1, 1.2, 1.3, 1.4, 1.6, 1.9, 1.10, 1.11, 1.15; of 1.5 the fixtures, TC-13, the templates and the comment on #215; of 1.7 and 1.8 the rules and their fixtures; of 1.13 everything but the `project-setup` references; of 1.16 the README, the `README.md` row, the CHANGELOG line and issue #215 |
| Prose side, `project-setup` part (D-41, done first) | of 1.5 `config-files.md` § Ruff and `decisions.md` D4; of 1.8 the *Suppressions* heading; of 1.13 the five `project-setup` references; a CHANGELOG line |
| Prose side, after the pilot | 1.12, 1.14; of 1.7 the catalogue entry and the L1 lens; of 1.16 a CHANGELOG line |

- [x] 1.0 The developer signs off the spec scenarios of this change (the PLAN gate), recorded in
  `evidence/acceptance.md` (D-13). *Open for the developer:* the two proposals of D-24
  and D-26 (the type's name), to confirm or decline (D-25 is withdrawn, D-35).
- [x] 1.1 [A] Confirm A is merged and the branch is on current `develop`; walk the D-12 table
  against A as merged and note each difference in the stage PR; re-read every spec delta against
  the live specs and fix any conflict (error matrix rows 1–2). *Done on 2026-11-14 (D-15):* A is
  merged, the D-12 table is walked and the spec deltas are re-read. *Remains:* cut the stage
  branch from current `develop` and copy the differences of D-15 into the stage PR.
- [x] 1.2 Write `evidence/failure-case.md` (D-13).
- [x] 1.3 The Quality check type (D-36): add `quality` to `TOP_LEVEL_FOLDERS` and the `quality_files` lint to
  `ALL_CHECKS`, test-first (TC-01, TC-02 in `tests/test_repo_lint.py` and
  `tests/test_repo_lint_negative.py`); create `quality/README.md`; update `governance.md`,
  `AGENTS.md` (line 11 and the type table) and `CLAUDE.md` (line 4); write
  `docs/development/quality.md` and register it (D-1, D-13; spec *A check is an executable rule
  and carries no rule text*, *Only the agreed top-level folders exist*, *The quality folder holds
  the shared checks*).
- [x] 1.4 Write the Python-only group of `tests/test_quality.py`, red first (TC-03, TC-04, TC-05,
  TC-06, TC-10), with the `skipif` markers for the tool groups; add `requirements-quality.txt`
  (Semgrep, Ruff, Hypothesis) to `make install`; add the install note to `CONTRIBUTING.md`; add
  the five tool entries to `dependencies.yaml` (D-8, D-35; spec *The quality folder's tool tests run
  locally and skip in CI*). `tests/test_quality.py` never imports Hypothesis (D-18). TC-12 is
  written as skipped, with the message "switched on by task 3.7" (D-17). *Reconciled with
  test-suite-care (EPIC E):* if its stage 1 is merged and `requirements-quality.txt` exists, its
  three packages (pytest-xdist, coverage, pytest-cov) stay in the file (D-23).
  *Revised 2026-11-15 (D-34):* the cases of TC-04 and TC-05 that read the live catalogue are
  written as skipped, with the message "switched on by task 1.12"; the parser's cases run on
  fixtures.
- [x] 1.5 Ruff: copy the cases of `inputs/ruff-probe/` to `tests/fixtures/quality/ruff/` (the
  inputs stay) and write TC-13; then change `ruff.toml.tmpl`, the Ruff pin in `pyproject.toml.tmpl`
  and the `rev` in `dot-pre-commit-config.yaml` per D-2; update `config-files.md` § Ruff and
  `decisions.md` D4; comment the probe table and the accepted `Session` gap on issue #215 (D-2;
  spec *The Ruff selection flags the hygiene cases*).
- [x] 1.6 `AP-IO-IN-MODELS`: add the `domain-no-io` contract of D-3 to `dot-importlinter.tmpl`;
  its proof is IT-04's case "`import requests` in `domain`" (D-3; spec *Every catalogued rule
  names its checker*).
- [x] 1.7 The five gating rules in `quality/semgrep/rules/`, each fixture first (with a near
  miss), then the rule (`sparql-built-from-strings`, `exception-outside-exceptions-module`,
  `test-network-call`, `test-rdf-string-compare`, `test-real-sleep`); add the catalogue entry
  `AP-SPARQL-FROM-STRINGS` and name it in the L1 lens of `meaningfy-code-review` (D-3, the rule
  table and the worked example; spec *Every Meaningfy Semgrep rule has a fixture
  test*, *SPARQL is not built from strings*; IT-01).
  *Revised 2026-12-03 (DEC-17, D-51):* the L1 lens line is dropped; this EPIC edits no file of
  `meaningfy-code-review`. What remains open is the catalogue entry only (confirmed by the owner,
  Q-25; [D-51](design.md#d-51), [D-61](design.md#d-61)).
- [x] 1.8 The two report-only rules (`dict-as-model`, `free-string-key`) in
  `quality/semgrep/report-only/`, and `mfy-suppression-without-reason` in
  `quality/semgrep/suppressions/` with the *Suppressions* heading in `config-files.md` (D-3, D-6;
  IT-01).
- [x] 1.9 ls-lint: write `quality/ls-lint/python-project.yml` (the banned names and the four
  ignored folders) and the two fixture trees (D-5; IT-02).
- [x] 1.10 checkmake: write `quality/checkmake/python-project.ini` with the required targets and
  the body limit (D-5; TC-10, IT-03).
- [x] 1.11 External sources: `quality/semgrep/external.json` and the template
  `external_sources.py`, test-first (TC-06, TC-09); list at most five candidate sources in the
  stage PR for the owner's approval (D-7; spec *External rule sources are recorded, pinned and
  never copied*).
- [x] 1.12 "Checked by": add the column to the three catalogue tables and the suffix to the 16
  checklist items and the 10 clean-code and SOLID bullets, from the first assignment as confirmed
  by 1.5–1.10 (D-3; spec *Every catalogued rule names its checker*; TC-04 and TC-05 green).
  *Reconciled with test-suite-care (EPIC E):* if its stage 1 is merged, the checklist has 21
  items; items 17 to 21 each end with `*Checked by:* review only, because the audit of
  test-suite-care reads it`, and the "Sources" table after "The report" is not a list of items.
  *Revised 2026-11-15 (D-31, D-34):* prose side. The ten bullets stay and each keeps its value,
  in the place and form the `lean-skills` pilot left them; this task switches on the skipped
  cases of TC-04 and TC-05.
  *Revised 2026-11-16 (D-42, D-43):* the column goes on the four tables of
  `principles-and-anti-patterns.md` (the ten bullets are now the `CC-` table) and on the 16
  items; no bullet suffix. `BP-ABC-INTERFACES`, `BP-INJECT-ADAPTERS` and `BP-STRICT-BASE-MODEL`
  are review only. Values take D-43's short form; write the collector that fails an entry without
  a value (D-40); measure `cosmic-python` with `prose_budget` before the PR, counting the 1.7 row.
  *Revised 2026-12-03 ([D-52](design.md#d-52), [D-61](design.md#d-61)):* the E clause applies
  (21 items); the collector reads every
  numbered item, not 1 to 16. 1,979 bytes are free on 0deed86, so the values are paid by an equal
  cut inside `cosmic-python` in the same PR (D-47); if that would drop a house rule, the builder
  stops and reports, and the lead asks the owner one question before the PR: switch the values
  to a data file under `quality/` (D-61, Q-26).
- [x] 1.13 Project wiring. In `Makefile.tmpl`: the pin and the three tool versions,
  `quality-fetch`, `quality-tools`, `check-semgrep` (three passes), `check-layout` (ls-lint and the
  four `test -f` lines), `check-makefile`, the new `check-quality`. The template
  `quality/tools.sha256`; the `render` lines in `scaffold.sh` for the templates of D-1 that exist
  at this stage; `.quality/` in `dot-gitignore`; the cache step and the three target steps in
  `ci.yaml.tmpl`; the pin as a fourth file rendered by `tools/bundle_gen`, test-first (TC-11), and
  in `validate.yml`'s diff list. Update `ci-and-infra.md`, `layout.md`, `checklists.md`, the
  template table of `config-files.md`, the section *Adopting the shared checks* of
  `modernizing-existing-projects.md`, the "three rendered files" sentence of `AGENTS.md` and
  step 2 of `docs/development/releasing.md`, which lists the rendered files (D-4, D-5, D-13,
  D-20; spec *Projects fetch the checks at one pin*, *Projects run the shared checks through
  make*).
- [x] 1.14 [A] Add the stage's inventory rows and software rows, flip the rows A marked for B that
  this stage fills, extend the pointer lines (D-12, D-15: `software.md`
  line 33; spec *The software rows name the static and import-contract checks*).
- [x] 1.15 Scaffold the product and the library archetype from the stage branch with
  `QUALITY_VERSION` set to the branch's commit and run IT-04 and IT-05; paste the output into the
  stage PR. *Acceptance:* the wall time of `make check-quality` on each scaffold, with a warm
  `.quality/`, is recorded in the stage PR and in `evidence/quality-cost.md` (D-22).
- [x] 1.16 Complete `quality/README.md` with every check of the stage (TC-02's last case; spec
  scenario *Looking for a check*); `README.md` row and `CHANGELOG.md` line; `make bundles`, `make skill-inventory`,
  `make validate`, `openspec validate harden-checks-and-tests --strict`. Close
  issue #215 with a comment naming the Ruff codes and the Semgrep rule that cover its cases (tasks
  1.5 and 1.7; D-21). A release follows this stage's merge; no task assumes its number (D-19).

## 2. Stage 2: the tester's methods and the minimal test set

*Re-derived 2026-12-03 (DEC-16; [D-49](design.md#d-49) to [D-56](design.md#d-56),
[D-62](design.md#d-62)).* The tester gains its methods and, with them, issue #389's
counterweight: every test writer stops at the minimal necessary and sufficient set. The
revisions of 2026-11-15 and 16 that these tasks replace are recorded in D-28 to D-46 and summed
up in [D-50](design.md#d-50)'s table. Stage 2 starts after task 1.12 is merged
([D-52](design.md#d-52), [D-62](design.md#d-62)).

Files stage 2 edits, and nothing else:

| Area | Files |
|---|---|
| `cosmic-python` | `references/testing-checklist.md`; `references/principles-and-anti-patterns.md` (the `BP-COVERAGE-PER-LAYER` row) |
| `epic-delivery` | `references/team-and-briefs.md` (§ Adversarial tester); `references/stage-loop.md` (step 4's sort clause) |
| `bdd-gherkin` | `SKILL.md` (*Quality checks*) |
| `test-suite-care` | `references/waste.md` (the rule-8 clause) |
| `test-strategy` | `references/software.md`, `references/inventory.md` (rows only) |
| `project-setup` | `assets/templates/root/pyproject.toml.tmpl` (the `test` group) |
| Docs | `docs/practice/ai-coding/working-with-agents.md` (line 44); `CHANGELOG.md` |
| Tests | `tests/features/epic-delivery.feature`; `tests/test_test_suite_care.py` (T-11, T-15); `tests/test_quality.py` (TC-15) |
| Change | `evidence/tester-brief-before.md`, `evidence/acceptance.md` |

No file of `meaningfy-code-review`, no builder card, no workflow file.

- [x] 2.1 [A] On current `develop`, read before editing: the tester's brief and the paragraph
  after it (`team-and-briefs.md` § Adversarial tester), step 4's sort and the tester's ledger row
  (`stage-loop.md`), `testing-checklist.md`, `bdd-gherkin`'s *Quality checks*, `waste.md`'s rule-8
  clause, and the rows `CHK-2`, `CHK-5`, `CHK-17` and the `ROB` gap row; walk D-12's A-4, A-6, A-7
  and D-50's table; copy each difference into the stage PR (RISK-16). Confirm task 1.12 is merged
  and measure `cosmic-python` ([D-52](design.md#d-52)). Save the brief as it is into
  `evidence/tester-brief-before.md` ([D-58](design.md#d-58)). The developer signs off, alone, the
  scenarios this re-shape added or changed (the `epic-delivery` delta; the MODIFIED requirements
  of `code-principles-governance` and `epic-delivery`) and notes the removed `pr-review-modes`
  scenarios, in `evidence/acceptance.md` ([D-49](design.md#d-49)). *Acceptance:* the record
  names each scenario and the verdict.
- [x] 2.2 `tests/features/epic-delivery.feature`, written first, beside the scenarios of the
  condition, the floor and the result line: one scenario per scenario of *The adversarial tester
  works by stated methods* (a parser, an OpenAPI contract, a report without property rows, a stage
  without Python code, an invariant already proven) and one for the MODIFIED *A stage's
  adversarial tests are distilled before the stage merges* (a property already proven by a kept
  test). Each of the six is tagged `@manual` (`bdd-gherkin`): it is not executed; the stage's
  checker reads the brief and the sort against each ([D-53](design.md#d-53),
  [D-56](design.md#d-56)). *Acceptance:* six `@manual` scenarios, each with a comment naming its
  spec scenario.
- 2.3 *Removed 2026-11-15 (D-30).* It set `reviews.MEDIUM.tester` in
  `epic-delivery.workflow.json`; the cell and its condition are written by
  `delivery-process-and-tools` (its DEC-3).
- [x] 2.4 `epic-delivery`. Replace the brief under `## Adversarial tester` in `team-and-briefs.md`
  with [D-53](design.md#d-53)'s text, at most 950 bytes, and add its closing sentence to the
  paragraph after it; in step 4 of `stage-loop.md` change the sort's property clause as
  [D-56](design.md#d-56) writes it. The ledger row, the condition, the riskiest-task clause, the
  result line and "Distilled in step 4" stay word for word (`test-suite-care` T-12 stays green:
  the brief keeps "what it attacks" and "failed on its first run"). In
  `docs/practice/ai-coding/working-with-agents.md` line 44, replace "Larger EPICs add an
  adversarial tester" with "An adversarial tester joins a stage on its condition (`epic-delivery`,
  the stage loop's Prepare)" (the lead's decision, 2026-12-03). *Acceptance:* the four parts of
  D-53's brief are present; the doc line reads as above; spec *The adversarial tester works by
  stated methods* and *A stage's adversarial tests are distilled before the stage merges*.
- [x] 2.5 The testing rules ([D-54](design.md#d-54), [D-55](design.md#d-55)). In
  `testing-checklist.md`: rule 22 with its *Sources* row and its "Checked by" value; rules 8 and 10
  as D-54 writes them. In `principles-and-anti-patterns.md`: the `BP-COVERAGE-PER-LAYER` sentence.
  In `skills/test-suite-care/references/waste.md`: the rule-8 clause as a citation. In
  `skills/bdd-gherkin/SKILL.md`: the one-row-per-class quality check. In
  `tests/test_test_suite_care.py` T-11: `range(1, 22)` becomes `range(1, 23)` (line 480), 22 joins
  the *Sources* tuple `(6, 14, 17, 18, 19, 20, 21)` (line 482), and the cap `<= 21` becomes
  `<= 22` (line 486). Write TC-15 in `tests/test_quality.py`'s Python-only group, red first, one
  assertion per scenario of the MODIFIED requirement (design § Test specifications, TC-15). Pin
  Hypothesis and Schemathesis in the `test` group of `pyproject.toml.tmpl` and run `uv lock` on a
  scaffold; a lock failure stops the task (error matrix). Measure `cosmic-python` with
  `prose_budget` and pay the addition with an equal cut inside it (D-47, D-52); if a house rule
  would have to go, the switch of [D-61](design.md#d-61) applies (the lead asks the owner at this
  PR). *Acceptance:* TC-04 green with 22 items; T-11 and TC-15 green, TC-15 proving the five
  scenarios *Where to stop*, *Rules that fail through one branch*, *A property and its
  examples*, *Examples rows in one class* and *Coverage below the floor*; `prose_budget` green;
  spec *The testing checklist carries the rules that keep a suite small and quick*.
- [x] 2.6 [A] `test-strategy` rows, cited by id (their lines moved, [D-50](design.md#d-50)):
  - `CHK-2`, "rules 1-21" → "rules 1-22" in all three places: `software.md` (the `VER` row, line 9
    on 0deed86, and the `ADQ` row, line 35) and `inventory.md` (line 15). In
    `tests/test_test_suite_care.py` T-15, "rules 1-21" becomes "rules 1-22" in both assertions
    (lines 509 and 510).
  - `CHK-5` (`software.md`, `inventory.md`): names stateful tests and Schemathesis, and "instead
    of the examples".
  - `CHK-17` (`software.md`, `inventory.md`): names its methods and "only what nothing covers";
    its Moment cell becomes "on its condition (`stage-loop.md`, Prepare)".
  - The `ROB` gap row "stateful and contract-driven properties for the tester" becomes:
    `| ROB | CHK-<next> Tester's stateful and contract-driven properties | `epic-delivery` |
    Hypothesis (`RuleBasedStateMachine`), Schemathesis | on the tester's condition
    (`stage-loop.md`, Prepare) | the adversary | exists |`, with its `inventory.md` row
    `| CHK-<next> | Tester's stateful and contract-driven properties | Order-dependent behaviour
    and OpenAPI contracts are attacked by state machines and contract runs |
    `skills/cosmic-python/references/testing-checklist.md` (rule 10);
    `skills/epic-delivery/references/team-and-briefs.md` (Adversarial tester) | on the tester's
    condition |`. `<next>` is the next free id at delivery (D-12, D-15).

  *Acceptance:* `tests/test_test_strategy.py` and T-15 green; no `ROB` row is `gap → B`.
- [ ] 2.7 `CHANGELOG.md` line, for the installer: the tester's methods, its report rows, the
  stopping rule and the narrowed rules 8 and 10; `make bundles`, `make skill-inventory`,
  `make validate`, `openspec validate harden-checks-and-tests --strict`. After the merge, with
  the owner's consent, close #389 with a comment (items 1 to 7 delivered, item 8 handed on) and
  open one new issue for item 8, labelled for the review-economy EPIC (Q-27,
  [D-61](design.md#d-61)).

## 3. Stage 3: the import-contract check

*Revised 2026-11-15 (D-33, D-34, D-35):* stage 3 is in wave 5, after the remaining stages of
`lean-skills`. The reference and lens text of tasks 3.3 and 3.4 is written as sorted in
D-33. The brief and ledger lines of task 3.4 stay this EPIC's (D-30). The weekly mutation runs
are dropped (D-35). *Superseded by D-57 for task 3.4 and its lens, brief and ledger lines.*
*Re-derived 2026-12-03 (DEC-17, [D-57](design.md#d-57), [D-58](design.md#d-58),
[D-62](design.md#d-62)):* stage 3 is the mechanical import-contract check only; the L3 judgement
(task 3.4) is removed and this stage edits no file of `meaningfy-code-review` or `epic-delivery`.

- [x] 3.1 [A] Walk the D-12 table again (A-1, A-2, A-3). Measure `project-setup` with
  `prose_budget` (10 bytes free on 0deed86) and read the import-linter pin in
  `pyproject.toml.tmpl` (`2.11` on 0deed86) ([D-57](design.md#d-57)).
- [x] 3.2 The template `check_contracts.py`, test-first (TC-07) (D-11; spec *Import contracts are
  checked on every pull request*).
- [x] 3.3 Move `dot-importlinter.tmpl` to the container form with `exhaustive = true` and the six
  layers of D-11, single and multi-component; raise the import-linter pin; add the script to
  `check-architecture` in `Makefile.tmpl` and its `render` line to `scaffold.sh`; scaffold the
  product and the library archetype and run `make check-architecture` on each, green; update
  `architecture-guardrails.md` and the import-contract step of
  `modernizing-existing-projects.md` (D-11, D-13).
  *Revised 2026-11-16 (D-44):* `project-setup` has 79 bytes free; the prose edits are net zero or
  smaller, the pointer replacing the grooming bullet "At a natural review point…".
  *Revised 2026-12-03 ([D-57](design.md#d-57)):* the grooming bullet "At a natural review point…" stays; the first
  bullet gains the sentence on `make check-architecture`, paid by an equal cut inside
  `project-setup` in the same PR (never the rule `test-gate-ladder` DD-4 restored; no
  `over_budget` entry). The template lives at
  `skills/project-setup/assets/templates/quality/check_contracts.py`, rendered to
  `scripts/quality/` inside `scaffold.sh`'s `CODE` block, beside `external_sources.py`.
  *Acceptance:* `make check-architecture` green on both scaffolds; `prose_budget` green.
- 3.4 *Removed 2026-12-03 (DEC-17, D-57).* It wrote the per-EPIC L3 judgement: three scenarios in
  `tests/features/agents/code-reviewer.feature`, the L3 lens text in `meaningfy-code-review`, the
  reviewer brief and the ledger row in `epic-delivery`. The judgement is the review-economy
  EPIC's to decide (#391).
- 3.5 *Dropped 2026-11-15 (D-35).* It wrote the template `mutation_report.py`.
- 3.6 *Dropped 2026-11-15 (D-35).* It put mutmut, the two `make` targets and the weekly workflow
  into the template.
- [x] 3.7 [A] Add the import-contract row (`software.md` line 34, with the next free id), update
  the L3 row `CHK-82` in `skills/test-strategy/references/architecture.md`, flip the last rows A
  marked for B and remove the sentence about "`gap → B` rows" from line 3 of `software.md`;
  switch TC-12 on (D-12, D-15, D-17).
  *Revised 2026-11-15 (D-35):* the mutation row (`software.md` line 41, `ADQ`) is not filled. Its
  status becomes `accepted`, with the reason "weekly mutation runs dropped, nobody named to read
  them", so no `gap → B` row remains.
  *Revised 2026-11-16 (D-45):* the line-3 sentence of `software.md` is already gone; remove
  "`gap → B` is the EPIC `harden-checks-and-tests`," from the gap legend of
  `skills/test-strategy/SKILL.md` instead.
  *Revised 2026-12-03 ([D-57](design.md#d-57)):* `CHK-82` (L3) is not updated; the import-contract row is `software.md`
  line 34 and the mutation row line 42 on 0deed86, cited by their text, not their line.
- [x] 3.8 Ask the developer which repository is the sample project (Q-22, with D-13's
  recommendation); run IT-06 there: one failing and one passing `make check-architecture`;
  record them in `evidence/sample-project.md` (DEC-15, D-13).
- [x] 3.9 Save this stage's tester report as `evidence/tester-report.md` (IT-07; DEC-15, D-13).
  The tester's property tests go in `tests/test_quality_properties.py`, not in
  `tests/test_quality.py` (D-18).
  *Revised 2026-12-03 ([D-58](design.md#d-58)):* the tester's condition is made explicit. This
  PLAN has no `## Invariants` section, so in Prepare the lead records a `D-n` under
  `## Delivery decisions` asking for the tester for proof 2 and writes `tester: yes, D-<n>` in the
  PR body. Two deliberate runs on this stage: the brief in `evidence/tester-brief-before.md` (the
  comparison run; its tests are deleted in the sort as "proof-2 comparison run" unless one failed
  first for an accepted finding) and the brief on `develop` (the stage's tester), each briefed
  with the same error-matrix rows of stage 3. The file records for each the properties stated,
  the tests written, the invariants found already proven (with the test), the tests kept after
  the sort and the findings. *Acceptance:* the `D-n` and the PR line exist; the new brief's
  report has a row for every named row and writes no test for one it names as already proven.
- [x] 3.10 `CHANGELOG.md` line; `make bundles`, `make skill-inventory`, `make validate`,
  `openspec validate harden-checks-and-tests --strict`. After the merge, with the owner's
  consent, comment on #391 that the per-EPIC contract judgement left this EPIC and is the
  review-economy EPIC's to decide ([D-57](design.md#d-57)).
- [ ] 3.11 Acceptance demo with the developer: the three proofs of DEC-15, verdict in
  `evidence/acceptance.md` (D-13).
- [ ] 3.12 *Added 2026-11-15 (handed over by `test-suite-care` D-45, was its task 3.7 and D-33;
  reassessment of 2026-11-15).* The programme's closing check is run here, because this stage
  lands last. Adopt `make check-quality` in the trial repository and record its wall time and the
  test time before and after the reductions of `test-suite-care` stage 1. List every row of the
  nine matrix files that is still `gap`. Walk one SMALL EPIC and one offer through the catalogue
  and count the steps that need the owner. The one-page result goes to the owner in
  `evidence/programme-close.md`. Acceptance: the file exists and the owner has read it. Stage 2 of
  `test-suite-care` is deferred and its stage 3 follows the retrospective tooling EPIC, so the
  check does not wait for either.

## Roadmap

- [x] 1.0 · [x] 1.1 · [x] 1.2 · [x] 1.3 · [x] 1.4 · [x] 1.5 · [x] 1.6 · [ ] 1.7 · [x] 1.8 · [x] 1.9
  · [x] 1.10 · [x] 1.11 · [ ] 1.12 · [x] 1.13 · [ ] 1.14 · [x] 1.15 · [ ] 1.16
  *(1.7 and 1.16 are done on the tool side and in the `project-setup` part of the prose side
  (D-41); they stay open for their parts after the pilot; see `handover-tool-side.md`.)* · [ ] 2.1 · [ ] 2.2
  · 2.3 removed (D-30) · [ ] 2.4 · [ ] 2.5 · [ ] 2.6 · [ ] 2.7 · [ ] 3.1 · [ ] 3.2 · [ ] 3.3
  · 3.4 removed (D-57) · 3.5 dropped · 3.6 dropped (D-35) · [ ] 3.7 · [ ] 3.8 · [ ] 3.9 · [ ] 3.10
  · [ ] 3.11 · [ ] 3.12

Tasks 1.5 to 1.11 are independent of each other and may be built in parallel; so may 3.2 and
3.3. In stage 2, once 2.1 and 2.2 are done, task 2.4 may run beside 2.5 and 2.6, but 2.5 runs
before 2.6: both edit `tests/test_test_suite_care.py` (T-11, then T-15). T-11 is red from rule
22 until 2.5's edit of it lands, and T-15 from "rules 1-22" until 2.6's; both land in the stage's
one PR, so `make validate` is green only once both tasks are in.

*Order, owner decision 2026-12-03 ([D-62](design.md#d-62); it replaces D-60's order and the waves below):* the
fix of issue #417 (a direct PR) → `activity-test-profiles` stage 2 (#143) → the rest of this
EPIC's stage 1 (tasks 1.7, 1.12, 1.14, 1.16) → this EPIC's stage 2 (#389) →
`activity-test-profiles` stage 1 (documentation) → this EPIC's stage 3 and the closing check.
Stage 3 waits on `activity-test-profiles` only as far as this order says.

*Order, revised 2026-11-15 (D-34; replaced by D-62 for everything not yet delivered):* wave 1,
the tool side of stage 1, free now, with a release after it; wave 3, the prose side of stage 1
and then stage 2, after `delivery-process-and-tools` is merged and after stage 1 of `lean-skills`
and its pilot on `cosmic-python`; wave 5, stage 3 and the closing check, after
`activity-test-profiles`, stage 1 of `test-suite-care` and the remaining stages of `lean-skills`.

## Verification

Per stage: `make validate` green (it includes `tests/test_quality.py`, the repo lint and the
bundle gates), `openspec validate harden-checks-and-tests --strict`,
and the stage's scaffold runs recorded (IT-04 and IT-05 in the stage 1 PR, task 3.3's in the
stage 3 PR). For the EPIC: the three proofs of DEC-15 in `evidence/`, and the developer's verdict
in `evidence/acceptance.md`.
