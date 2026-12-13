<!-- STATUS: EPIC shaped 2026-11-13 from the owner's conversation (inputs/seed.md, inputs/qa.md,
     rounds 0-5). RE-SHAPED the same day (round 6, logged in inputs/qa.md): the bet grew into a
     catalogue-wide test strategy and was split into four EPICs. This is B, the software slice; it
     depends on A (test-strategy) and fills the software rows of A's matrix (DEC-14). Vale moved to
     C (DEC-7). Readiness-checked twice on 2026-11-13; the fixes and the appetite (Q-19) are
     folded in. PLAN derived 2026-11-14 (design.md, tasks.md), ahead of A's delivery and written
     against A's PLAN. No DEC text changed; the owner's round-8 answers (inputs/qa.md) narrow DEC-8
     (ls-lint: banned file names only, required files checked in make) and read DEC-4 strictly
     (scripts live in project-setup's templates, not in quality/). Both are recorded in design.md
     D-1 and D-5. Revised 2026-11-14 by owner decision: DEC-9 (the tester at MEDIUM runs on a
     condition; one result line), design D-28 and D-29; not gated again. Revised 2026-11-15 by
     owner decision (../delivery-process-and-tools/inputs/reassessment-2026-11-15.md, S-1, S-6,
     S-9 and the order; design D-30 to D-34): the tester's condition and the result line are
     delivered by delivery-process-and-tools, no example code goes into a skill, stage 1 has a
     tool side and a prose side; not gated again. Revised again 2026-11-15 by owner decision
     (reassessment-2026-11-15.md; design D-35): the weekly mutation runs are dropped (DEC-10,
     the fourth outcome, stage 3's mutation half); not gated again. Reconciled 2026-11-15 with the
     delivered tool side of stage 1 (PR #246; design D-36 to D-40) and with project-setup's move
     to uv (PR #248): the sixth type is named "Quality check", and the quality-checks and
     catalogue-governance deltas state what was built. No DEC text changed.
     RE-SHAPED 2026-12-03 by owner decision (inputs/reshape-2026-12-03.md; DEC-16, DEC-17; design
     D-49 to D-60): issue #389 (the minimal necessary and sufficient test set) is folded into
     stage 2, amending DEC-3, except its L2 item, which goes to the future review-economy EPIC
     (#391, #392); the L3 once-per-EPIC contract judgement leaves stage 3, revising DEC-11, and B
     edits no file of meaningfy-code-review; #210 stays the follow-up. Stages 2 and 3 of the PLAN
     are re-derived and reconciled with the changes archived since 2026-11-16; stage 1's done
     tasks are unchanged, its open tasks 1.7 and 1.12 change (D-51, D-52). Appetite stays VERY
     LARGE. The owner answered the planner's round the same day (Q-25 to Q-27, design D-61) and
     set the order (D-62). To be gated again by an independent scorer. -->


# EPIC: harden checks and tests

**Parents:** EPIC A [`test-strategy`](../archive/2026-11-14-test-strategy/proposal.md) (the discipline and the matrix
this EPIC fills for software); the owner's requests of 2026-11-13 (`inputs/seed.md`, `inputs/qa.md`); the live
capabilities `epic-delivery` (the adversarial tester and the review sets), `code-principles-governance`
(the catalogue, the testing checklist and the groomed import-linter guardrails) and
`catalogue-governance` (the agreed top-level folders and artifact types); since the re-shape of
2026-12-03, issue [#389](https://github.com/meaningfy-ws/skillery/issues/389) (DEC-16).
*Was, until 2026-12-03:* also `pr-review-modes` (the L3 lens), dropped by DEC-17.

## Appetite

**VERY LARGE**, in three stages (the owner's call, Q-19, after the readiness check found the scope
beyond LARGE): (1) `quality/`, the wider Ruff selection, the Semgrep rules and the "Checked by"
column; (2) the tester's methods; (3) the import-contract
check. Several related capabilities change together (static rules, the tester,
the import-linter review), and a new artifact type and top-level folder appear. The tester's
boundary and stage 1's two sides are as revised on 2026-11-15 (DEC-9, *Order* under Impact). If encoding the catalogue needs new catalogue entries (DDD,
TDD, fixtures), that is the follow-up EPIC, not this one (Q-18).
*Re-shaped 2026-12-03:* the appetite stays **VERY LARGE**. Stage 2 grows by #389's items 1 to 7
(short prose in `cosmic-python`, `epic-delivery` and `bdd-gherkin`, DEC-16) and stage 3 loses the
L3 judgement and every edit to `meaningfy-code-review` (DEC-17); the three stages and the cross-cut
of the method are unchanged, so the size does not move either way.

## Why

Our quality rules are prose that agents and reviewers must remember. The "adversarial tester" we
run is an implementer with a sharper prompt and no method: the owner saw one at work and it was
"just an implementer with extra prompts" (Q-2). Nothing measures whether agent-written tests bite,
the cosmic-python antipatterns are caught only when a reviewer happens to notice them, and
import-linter contracts can drift (packages left uncovered, `ignore_imports` growing) without
anyone asking whether they still hold. Ruff, which every project already runs, is set to a small
selection and misses checks it could make for free.

## Solution outline

1. **Checks that run, not rules that are remembered.** Every entry of the cosmic-python catalogue,
   its clean-code and SOLID sections and the testing checklist gets a checker, chosen in order:
   Ruff (a wider selection), import-linter, a Meaningfy Semgrep rule, or "review only, because…".
   The catalogue shows which, so coverage is visible. Outcome: an antipattern that a tool can see
   fails `make` before any reviewer reads the code.
2. **A `quality/` home in skillery.** Meaningfy Semgrep rules with their tests, the manifest of
   hand-picked external Semgrep sources, and the ls-lint and checkmake configurations
   that encode the canonical layout, names and Makefile. Projects fetch it at a pinned skillery
   release through a `make` target that `project-setup` scaffolds. Outcome: one source of checks,
   upgraded by bumping a pin.
3. **An adversarial tester with proper methods.** The tester keeps its brief and gains methods:
   Hypothesis properties and stateful tests, and Schemathesis where an OpenAPI contract exists; its
   report lists the properties it stated. When it runs is set by `delivery-process-and-tools`
   (DEC-9 as revised). Outcome: "try to break it" becomes
   a repeatable technique with a visible result.
   *Since 2026-12-03 (DEC-16):* with its counterweight. More ways to write tests come with a rule
   on when to stop: every test writer writes the minimal necessary and sufficient set (one test
   per spec scenario, error-matrix row or rule branch), the tester writes a test only for a case
   no existing test covers, and a property replaces example cases instead of adding to them.
4. *Dropped 2026-11-15 (D-35).* **Tests that are measured** by a weekly mutmut run and a bot PR
   is not delivered: nobody is named to read the results.
5. **Import contracts that stay true.** A mechanical check on every PR (every top-level package is
   under a contract; `ignore_imports` does not grow without a recorded decision). *Revised
   2026-12-03 (DEC-17):* the L3 judgement once per EPIC is not this EPIC's any more.

## Key decisions

- **DEC-1**: Semgrep is the static-rule engine; CodeQL is out of the standard — CodeQL is free only
  on open-source code and most Meaningfy repos are private; rejected: Semgrep plus CodeQL (round 0).
- **DEC-2**: Checker order: Ruff first (extend the `project-setup` selection), import-linter for
  imports, Semgrep only where neither can, review for the rest. Each catalogue entry records its
  checker in a "Checked by" column, the per-rule source; `test-strategy`'s software rows cite it by
  `CHK-` id and do not list rules — rejected: Semgrep for all our rules (Q-17).
- **DEC-3**: Scope is what the catalogue already holds: the cosmic-python catalogue, its clean-code
  and SOLID sections and the testing checklist (including item 6 as A's DEC-9 rewrites it). New
  DDD and TDD rules, and fixture organisation and reuse rules beyond item 6, are a follow-up EPIC;
  PEP style stays with Ruff — rejected: grow the catalogue first (Q-13, Q-18). The hygiene group
  the owner chose in Q-13 is kept: `requests` without a timeout, naive `datetime` and bare `except`
  come with Ruff's wider selection (DEC-2) and need no catalogue entry; "SPARQL built from strings"
  is the one exception to "no new entries": it gets a catalogue entry and a Semgrep rule.
  *Amended 2026-12-03 by DEC-16:* the testing checklist also gains #389's stopping rule.
- **DEC-4**: A new top-level folder `quality/` holds the checks, as a sixth artifact type in
  `governance.md`; the top-level folder check allows it. `quality/` holds only executable rule
  files and configurations; what a rule enforces and why stays with the skill that owns it (for
  this EPIC, the `cosmic-python` catalogue entry it checks) — rejected: skill assets spread over
  several skills; a separate repository (Q-1, Q-5).
- **DEC-5**: Projects consume `quality/` through a `make` target that fetches it from a pinned
  skillery release tag into a gitignored folder — rejected: raw remote URLs; a vendored copy (Q-6).
- **DEC-6**: External rules are hand-picked by the owner and recorded per tool in a manifest (source,
  pinned version, licence, why picked); agents propose candidates, the owner approves each in the
  PR; no external rule text is copied in — rejected: whole packs with a deny-list; vendored rules
  (Q-1, Q-7).
- **DEC-7** *(re-shaped, round 6)*: Vale moves to EPIC C (`activity-test-profiles`), the
  documentation family; Q-16 (hand-picked external styles only) travels with it. `quality/` is
  built so C can add a Vale manifest beside Semgrep's — was: Vale in this EPIC.
- **DEC-8**: For projects scaffolded by `project-setup`: ls-lint checks file and folder names and
  the canonical layout; checkmake checks Makefile hygiene; the required Makefile targets come from
  `project-setup`'s template. Docs folders and stacks repositories are EPIC C's — rejected:
  a custom layout script (Q-4).
- **DEC-9** *(revised 2026-11-14 by owner decision,
  [`cross-check-test-epics.md`](../archive/2026-11-16-delivery-retrospective/inputs/cross-check-test-epics.md),
  decisions 3 and 4)*: The adversarial tester stays an `implementer` with a brief, gains Hypothesis
  (properties, stateful), Schemathesis with an OpenAPI contract, and runs from MEDIUM up; at
  MEDIUM it runs only on a stage that changed code and for which the PLAN names an invariant.
  Its report, a reviewer's and the checker's end in one fixed line a script can read. The
  review-set data in `epic-delivery.workflow.json` changes accordingly. The brief takes
  `test-strategy`'s adversary stance (`ROB`, `ADQ`) — rejected: a new tester
  agent; LARGE-only (round 0, Q-2) — was: from MEDIUM up on every stage, and no result line
  (the measurements show review and verification as 53% of all subagents, with no outcome
  recorded). *Revised again on 2026-11-15 by owner decision
  ([`reassessment-2026-11-15.md`](../archive/2026-11-16-delivery-process-and-tools/inputs/reassessment-2026-11-15.md),
  S-6):* the condition and the result line are defined and delivered by
  [`delivery-process-and-tools`](../archive/2026-11-16-delivery-process-and-tools/proposal.md) (its DEC-3 and
  DEC-18), which owns the stage loop and the review sets; this EPIC changes no review-set data
  and delivers the tester's methods and what its report holds (design D-30).
- **DEC-10** *(dropped 2026-11-15 by owner decision, design D-35)*: was: mutmut runs weekly on
  `develop` in scheduled CI and opens or updates one bot PR that adds `tests/mutmut-results/`;
  it never fails a build — rejected then: per-PR runs; direct push to `develop` (Q-8, Q-9).
  Nothing of it is delivered.
- **DEC-11** *(revised 2026-12-03 by DEC-17)*: The import-linter review is a mechanical check on
  every PR plus the L3 lens once per EPIC — rejected: L3 only; weekly with mutmut (Q-10). Since
  DEC-17, only the mechanical check is this EPIC's.
- **DEC-12**: In skillery, `quality/`'s own tests run locally in `make validate` and CI skips them
  with a clear message when a tool is missing (lean CI kept); skillery does not run the checks on
  its own code — rejected: a CI job for them; dogfooding (Q-14, Q-15).
- **DEC-13**: Mitigated risks: external sources change or relicense (pinned versions, licence per
  source, re-approval on bump); noise (few rules, new external sources start report-only, every
  suppression carries a reason); tools missing (pinned installs through `make`, cached in CI).
  The accepted risk "nobody picks up the mutmut results" (Q-11) is moot: the runs are dropped
  (D-35).
- **DEC-14** *(re-shape, round 6)*: This EPIC depends on A and lands after it. It fills the software
  rows of `test-strategy`'s matrix: `ROB` for Hypothesis and the tester, `VER` for
  the static rules; each fills a `gap` row A marked for B and flips it to `exists`. The `ADQ`
  mutation row is not filled; it becomes `accepted` (D-35). By A's
  DEC-8 the techniques stay with their owners: how to write a property or a stateful test goes in
  the `cosmic-python` testing checklist, the tester's brief in `epic-delivery`, the wiring in
  `project-setup`.
- **DEC-15**: B proves three things (Q-12): every catalogued rule has a checker or a "review only,
  because…" entry, and every Meaningfy Semgrep rule a fixture test; the tester's report lists the
  properties it stated; the import-contract check runs once end to end
  on a sample project (the mutmut bot PR is dropped, D-35).
- **DEC-16** *(re-shape, 2026-12-03, owner decision; amends DEC-3)*: Issue #389, "the minimal
  necessary and sufficient test set", is folded into stage 2. Stage 2 gives the tester more ways
  to write tests; #389 is their counterweight, and both edit the tester's brief and the testing
  checklist, so they are designed together. Of #389's eight items, stage 2 delivers 1 to 7: a
  stopping rule as a new testing-checklist rule (the one new rule, besides `AP-SPARQL-FROM-STRINGS`,
  this EPIC adds); rule 8 narrowed to a negative case per distinct failure branch; rule 10
  narrowed so that a property replaces example cases instead of adding to them; the tester writes
  a test only for a case no existing test covers; the step-4 sort keeps a property only for an
  invariant no kept test proves; `bdd-gherkin`'s one `Examples:` row per equivalence class or
  boundary; and coverage as a gap report, not a target (`BP-COVERAGE-PER-LAYER`). Item 8 (lens L2
  flags excess tests) is out of scope: it goes to the future review-economy EPIC (issues #391,
  #392), which will own `meaningfy-code-review`. DEC-3's other limits stand: DDD, TDD and
  fixture-organisation rules stay follow-up #210, which follows #389 because it edits the same
  checklist — was: scope limited to what the catalogue already held, with one new entry.
- **DEC-17** *(re-shape, 2026-12-03, owner decision; revises DEC-11)*: The L3 once-per-EPIC
  judgement of the import-linter contracts is removed from stage 3, with the `pr-review-modes`
  delta and `meaningfy-code-review` in Impact. The mechanical import-contract check on every PR
  stays. Reason: issue #391's evidence (rdf-persistence, 42 PRs) shows L3 at the end of an EPIC
  has the lowest yield, 0.4 accepted findings per run. Whether and how the contracts are judged
  per EPIC is the review-economy EPIC's to decide. After this, this EPIC edits no file of
  `meaningfy-code-review` — was: the mechanical check plus the L3 judgement once per EPIC.

## Rabbit-holes

- **Free-text dict keys** (`AP-FREESTR-ANYLAYER`): a naive rule flags every string subscript,
  including the adapter's I/O edge where raw dicts are allowed. Narrow it, ship it report-only
  first, and tune from the fixtures.
- **"ALL of them"**: many clean-code and SOLID statements are not shape-checkable. "Review only,
  because…" is an honest answer; a brittle rule written to tick a box is not.
- **Ruff's wider selection** will fire on existing projects. The PLAN states how the new selection
  reaches an existing project (a migration note), not only a fresh scaffold.
- **Fetching at a pin**: offline machines and CI caches. Keep it one `make` target and one pin;
  no package registry, no installer.
- **Ordering with A**: A adds `criteria` to every phase of `epic-delivery.workflow.json`; this
  EPIC's review-set edit lands after A and keeps that field. The tester change is one field per
  appetite. *Since 2026-11-15 this EPIC edits no review set (DEC-9 as revised).*
- **The stopping rule as a cut** *(2026-12-03, DEC-16)*: "minimal" can be read as "fewer than the
  scenarios". The rule names its floor (one test per scenario, error-matrix row or rule branch);
  the traceability check of `bdd-gherkin` keeps that floor. Stage 2 writes when to stop, not a
  count to reach, and audits no existing suite (that is `test-suite-care`'s).

## No-gos

- No CodeQL, no paid static-analysis service.
- No formal methods (TLA+, Alloy, CrossHair) in this EPIC; they stay design-time tools, parked.
- No new catalogue entries (DDD, TDD, fixture organisation): follow-up EPIC (#210). *Since
  2026-12-03 (DEC-16):* besides `AP-SPARQL-FROM-STRINGS`, the one new rule is #389's stopping
  rule in the testing checklist; no other new entry, item or rule.
- No edit to any file of `meaningfy-code-review` (DEC-17): neither #389's item 8 (L2 flags excess
  tests) nor the L3 contract judgement; both go to the review-economy EPIC (#391, #392).
- No change to the builder card or the builder's report fields; the stopping rule reaches the
  builder through the testing checklist, a standing rule of every builder brief.
- No Vale or other documentation checks (EPIC C); no copying of external rule text into skillery.
- No change to the discipline, the question set or the matrix's shape (EPIC A); only its software rows.
- No dogfooding the checks on skillery's own code; no new heavy tools in skillery's CI.
- No new agent: the tester remains a brief for `implementer`.
- No ls-lint or checkmake for docs folders or stacks repositories (EPIC C).
- No change to the test-scenario interview or the PLAN's error matrix (EPIC C); the tester takes
  its properties from the PLAN as written.
- No mutation testing: not per PR, not weekly (D-35).
- No change to PEP-style checking beyond Ruff's selection.

---

## What Changes

- New top-level folder `quality/` (Semgrep rules + tests, the external-source manifest, ls-lint
  and checkmake configurations, README); `governance.md`, `AGENTS.md` and the top-level folder
  check name it as the sixth artifact type.
- `cosmic-python`: the catalogue gains a "Checked by" column; the testing checklist names its
  checkers; Hypothesis item extended with stateful tests and Schemathesis. The ten clean-code
  and SOLID bullets stay, each with its check; no example code is added (design D-31, D-32).
  *Since 2026-12-03 (DEC-16):* the checklist and `BP-COVERAGE-PER-LAYER` change as
  [design D-54](design.md#d-54) sets.
- `bdd-gherkin` *(since 2026-12-03, DEC-16)*: one quality check, one `Examples:` row per
  equivalence class or boundary.
- `test-strategy` (from EPIC A): the software rows of the matrix name the new checks.
- `project-setup`: wider Ruff selection; `make` targets to fetch `quality/` at a pin and run Semgrep,
  ls-lint and checkmake; the mechanical
  import-contract check; a migration note for existing projects.
- `epic-delivery`: the tester brief gains its methods and report fields. The review sets, the
  tester's condition and the result line are changed by `delivery-process-and-tools`, not here
  (DEC-9 as revised on 2026-11-15); the brief cites them. *Since 2026-12-03 (DEC-16):* the
  brief writes a test only for a case no existing test covers, and the step-4 sort keeps a
  property only for an invariant no kept test proves.
- *Dropped 2026-12-03 (DEC-17):* `meaningfy-code-review`: L3 judges the import-linter contracts
  once per EPIC.
- `make validate` runs `quality/`'s tests locally; CI skips them when a tool is missing.

## Capabilities

### New Capabilities
- `quality-checks`: the `quality/` artifact type, its rules and their tests, external-source
  manifests and the pinned fetch.

### Modified Capabilities
- `catalogue-governance`: the agreed top-level folders include `quality/`; a sixth artifact type.
- `code-principles-governance`: every catalogue entry records its checker; the import-linter
  contracts are checked per PR; the testing checklist carries the stopping rule and the narrowed
  rules 8 and 10, and `bdd-gherkin` the one-row-per-class check (DEC-16).
- `epic-delivery`: the adversarial tester's methods and report; it writes only what nothing
  covers, and the sort keeps only what nothing else proves (DEC-16).
- *Dropped 2026-12-03 (DEC-17):* `pr-review-modes`: the L3 lens's once-per-EPIC contract review.

## Impact

- Skills: `cosmic-python`, `project-setup`, `epic-delivery`, `bdd-gherkin` (DEC-16),
  `test-strategy` (rows only); one clause of `test-suite-care` (`references/waste.md`, which
  restates rule 8; design D-54). `meaningfy-code-review` is not touched (DEC-17);
  `ci-cd-delivery` is not touched.
- Repo: `quality/`, `docs/development/governance.md`, `AGENTS.md`, `tools/repo_lint` (top-level
  folders), `Makefile` (`make validate`), `docs/skill-inventory.md` if descriptions change.
- Projects scaffolded or modernised by `project-setup`: new `make` targets, a wider Ruff selection,
  no weekly workflow (D-35).
- Dependencies for projects: Semgrep, ls-lint, checkmake, Hypothesis, Schemathesis
  (pinned). They are tools, so their entries in `dependencies.yaml` stay in this EPIC (D-35).
- Order: after EPIC A (`test-strategy`). *Revised 2026-11-15 (design D-34):* stage 1's tool side
  is free now; its prose side and stage 2 follow `delivery-process-and-tools` and stage 1 and
  the `cosmic-python` pilot of `lean-skills`; stage 3 follows the remaining stages of
  `lean-skills`. *Revised 2026-12-03 by owner decision:* for everything not yet delivered, the
  order is [design D-62](design.md#d-62).
- Follow-ups recorded as issues: #210 (DDD, TDD and fixture rules; it follows #389, editing the
  same checklist), #214 (CodeQL, declined for now), #215 (the hygiene rules). *Since 2026-12-03:*
  #389 is delivered by stage 2 as DEC-16 says; what goes to the review-economy EPIC and how the
  issues are closed are [design D-57](design.md#d-57) and [D-61](design.md#d-61).

## As delivered (reconciled 2026-12-05, at the close)

| Stage | Delivered | PR |
|---|---|---|
| 1, tool side | `quality/`, the Ruff selection, the Semgrep rules, ls-lint, checkmake, the fetch and the `make` targets | #246, reconciled by #253 |
| 1, prose side | "Checked by", the checklist's checkers, `project-setup`'s references, the adoption section | #264, #422 |
| 2 | The tester's methods and report, the stopping rule, rules 8 and 10 narrowed, the sort, `bdd-gherkin`'s row check (DEC-16) | #423 |
| 3 | The import-contract check (`check_contracts.py`, the exhaustive container contract, import-linter 2.16) | #430 |

What Changes, Capabilities and Impact above are as delivered, with these differences:

- Not delivered, by owner decision: the weekly mutation runs (D-35) and the L3 contract judgement
  with its `pr-review-modes` delta (DEC-17, D-57; to the review-economy EPIC, #391).
- The import-linter pin is 2.16, not the latest, until `linkml` allows `click>=8.2` (D-69).
- Stage 3's findings left under the floor (D-70) and the trial's four candidate issues
  (`evidence/programme-close.md`) are follow-ups, not part of this change.
- Acceptance: the three proofs of DEC-15 accepted by the owner on 2026-12-05
  (`evidence/acceptance.md`); no docs owed (`evidence/docs-owed.md`).
