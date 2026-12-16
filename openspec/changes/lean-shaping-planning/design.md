> Derives from: the EPIC in [proposal.md](proposal.md) (`lean-shaping-planning`).

## Context

Two checks bound a change today: the legacy `design_budget` in `tools/repo_lint/lint.py` (design.md
only, seven exempt) and the 13-item gate. Neither sees `proposal.md` or `tasks.md`, nor history in
the shaped files. New checks are registry checks: a function in `tools/repo_lint/checks/`
returning `CheckResult`, a row in `tools/repo_lint/registry.yaml` and a fixture pair in
`tests/lint_fixtures/` (LI-2, LI-3); the legacy ratchet in `tests/test_lint_contract.py` forbids new
legacy functions. `epic-planning` prose is 24,226 of its 24,576 bytes (P-0003).

## Goals / Non-Goals

**Goals:** the four proofs of `inputs/qa.md#q-what-the-epic-must-prove`; INV-1 to INV-3.
**Non-Goals:** the navigator's plan hash (`mods/navigator/lib/plan-hash.ts`) keeps its regex.

## Decisions

### D-1 Whole-change budget
`skills/clarity-gate/assets/change-budgets.json`: `TINY 6144, SMALL 14336, MEDIUM 22528, LARGE
32768, VERY LARGE 45056` bytes (DEC-3). `change_budget` sums `proposal.md`, `design.md` and
`tasks.md` of each folder under `openspec/changes/` but `archive`, with `lint._appetite_of`:

| Case | Result |
|---|---|
| Within the budget | pass |
| Over it | `<id>: <n> bytes in proposal+design+tasks, over the <A> budget of <b>` |
| HUGE, proposal only | pass |
| HUGE with `design.md` or `tasks.md` | `<id>: HUGE has no PLAN; split it` |
| No `proposal.md`, or no appetite read | the message `design_budget` gives today |

### D-2 Advisory first, one pending list
Stage 1 registers `change_budget` and `plan_lint` as `advisory` (owner `team-lead`, due the end of
stage 3), so EPICs shaped under the old text are warned, not failed. Task 3.10 makes both
`blocking` and writes `openspec/changes/.lean-migration-pending`: every active change but this
one, one id per line. Both checks skip listed ids; an id with no active folder is ignored. A
migration PR removes its id. `design_budget`, `design-budgets.json` and `.design-budget-exempt` stay
until the list is empty (DEC-3).

### D-3 Plan lint
`plan_lint` reads the shaped files of each non-pending active change, with fenced code blocks and
code spans blanked so lines keep their numbers; HTML comments are read (DEC-5, INV-3).

| Rule | Fails on |
|---|---|
| Banner | a line matching `^\W*STATUS\b` (this matches `<!-- STATUS`) |
| Superseded | `superseded by`, any case |
| Amendment | `\bAmended\b` or `\bAs delivered\b`, case as written |
| Log in design | `^## Delivery decisions` in `design.md` (DEC-6) |
| Unresolved id | a `D-n` or `DEC-n` defined nowhere in the change (below) (DEC-8) |

Defined: `**DEC-n**` in `proposal.md`; `### D-n` or `**D-n**` in `design.md`; any id in the second
field of a line of `evidence/decisions-log.md`. An id is foreign, and skipped, when it follows the
name of a folder in `openspec/changes/` or `archive/` (date prefix dropped), with only backticks,
spaces or "design" between; ids joined to a foreign id by `, `, ` and ` or ` to ` are foreign too.
Each message names the file, line and rule. Planning runs `make lint` before gate run 1.

### D-4 Gate changes
In `clarity-gate-checklist.md`, at most 4,096 bytes (DEC-4, DEC-5):
- item 14 **Necessary**: every section and row traces to a seed, a `DEC-`, a scenario or a failure
  case; an untraced one is a gap naming it;
- item 12: a task citing no `D-n` or `DEC-n` is a gap;
- item 10: a path that cannot break the invariant is written `none`, with no reason;
- *Rows by appetite* replaces the minimums: each row names this change's risk; fewer pass with a
  one-line reason under the table.
Only the checklist states the item count. `plan-attacker` adds a *Surplus* list: each part
removable with no failure case lost, quoted.

### D-5 Decisions log
`evidence/decisions-log.md` holds `## Shaping and planning` and `## Delivery decisions`; a line is
`<date> · <id> · <what changed> · <why>`, a delivery `D-n` with its undo (DEC-6). Every rule or
scenario that names `## Delivery decisions` in `design.md` moves to this file (tasks 3.5 to 3.9).
This change logs its own delivery decisions there from stage 1. `evidence/delivery-decisions.md`
of `scenario-runner` and `workflow-contract` merge into it at their migration.

### D-6 Skeletons in one reference
`skills/epic-planning/references/plan-shapes.md` holds the skeletons of DEC-7, the D-n form
(`### D-n <title>`, then decision, because, so), the log line (D-5), the parked line (D-7) and the
four rules of DEC-11. SKILL.md shrinks by more than the reference adds. The templates carry one-line
skeletons and point to it; `schema.yaml` instructions point to the templates (DEC-10).

### D-7 Parked EPIC
A parked or deferred change keeps `proposal.md`, `inputs/`, `evidence/` and `specs/`, deletes
`design.md` and `tasks.md`, and states below its title `**Parked:** <date>. Resumes when
<condition>.` The rest of a deferral note goes to the log (DEC-9).

### D-8 One session
`epic-planning` and `epic-planner`: shaping and planning run in one session; at the shape-to-plan
boundary and between EPICs of an initiative the agent asks the owner for `/compact` with the focus
line `Focus: <id>: DEC-1..n, open questions; next: <phase>`; a hand-over note only when the owner
leaves (DEC-2). The agent never compacts itself.

### D-9 Migration procedure
Per listed id, one PR (DEC-12):
1. Skip, leaving it listed, if *held*: another worktree is on a branch naming the id or has
   uncommitted edits in its folder, or an open PR touches the folder (`git worktree list`,
   `git status`, `gh pr list`). Record the base commit.
2. A change with every task checked goes to `spec-stewardship` for archive; remove its id.
3. Rewrite proposal, design and tasks to the skeletons; history to the log; a deferred change per
   D-7. `specs/` untouched.
4. `tools/migration_facts.py <id> <base> > evidence/fact-checklist.md`; for a parked change
   it checks the proposal and names the commit that holds the dropped PLAN (DEC-9).
5. Before merge: if `develop` changed the folder since the base, rebase and rerun step 4. Remove the
   id; `make lint`; `openspec validate <id> --strict`.
A migration task's scope is one change folder; the 3-file limit counts folders here.
A held change is migrated once its owner releases it (D-25 in the log); a change parked meanwhile
needs no migration.

### D-10 Removing `design_budget`
Impact HIGH (20 direct callers), all tests in `tests/test_repo_lint_budget.py`. Task 4.2 deletes
them with the function and its legacy name (the count test goes 49 to 48), and keeps the
`_appetite_of` tests.

### D-11 A late amendment needs no appetite step
The blocking `change_budget` re-checks the size on every commit, so an amendment that outgrows the
appetite fails `make lint` and goes to the owner as a re-shape. No new step (seed §3, item 7).

### D-12 Narrow checks while planning
Planning runs `openspec validate <id> --strict` and `make lint` while writing, `make roadmap` after a
`tasks.md` change, and `make validate` once before the push (seed §4). Task 3.1 writes it.

## Algorithm / approach

Worked example 1, a task in the skeleton:

```
- [ ] 1.2 Add the plan lint · D-3 · DEC-5 · small 90
  Files: tools/repo_lint/checks/plan_shape.py, tests/test_plan_shape.py
  Steps: tests first, one per rule of D-3; then plan_lint.
  Keep: design_budget's output.  Done when: the tests pass.
```

Worked example 2, a DEC. Before: three sentences of history, the rule, an alternative nobody
proposed. After: `**DEC-6** History leaves the shaped files. Because: the reader needs the current
state. So: a re-shape rewrites the DEC and adds a log line.`

Worked example 3: in a migrated `orca-binding` still listing `DEC-5 (superseded by DEC-18)`, the lint
prints `openspec/changes/orca-binding/proposal.md:41: superseded: move it to
evidence/decisions-log.md`; `orca-binding` DEC-15 cited from another change passes as foreign.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Cut a fact to fit the budget | Cut history and duplicates first; else Open (error matrix) | RISK-2, RISK-3 |
| Strip HTML comments before the banner rule | Read them | Seven live banners are comments |
| Register the checks blocking in stage 1 | Advisory until 3.10 (D-2) | EPICs shaped meanwhile follow the old text |
| Migrate a held change | Skip it, leave it listed (D-9) | RISK-1 |
| Delete `design_budget` before the list is empty | 4.2 after every 4.1 | Unmigrated changes go unchecked |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | After 4.3 each active change is within its whole-change budget, and neither exempt list exists | LARGE at 31 KB; at 33 KB | create, update, replace: shaping and planning edits; delete: none (a deletion only shrinks a change); bulk or import: migration PR; internal: none (no generator writes a change) | one property over the four paths, since the check reads the files whoever wrote them: `test_plan_shape.py::test_budget_property`; the lists' absence: `test_no_exempt_lists` (4.3) |
| INV-2 | A migration keeps, in the change's files or its log, every `DEC-`, `D-`, `RISK-`, `INV-` id, task id and checkbox state of its base, and every no-go | kept or logged; a no-go missing | create, update, replace, delete: none (an edit after migration is a new decision, gated as any PLAN); bulk or import: migration PR; internal: none | `test_migration_facts.py::test_lost_id_is_reported` |
| INV-3 | No shaped file of a non-pending change holds a history marker (D-3) | DEC rewritten in place; `DEC-5 (superseded by DEC-18)` | create, update, replace: shaping edits; delete: none (deleting removes markers); bulk or import: migration PR; internal: delivery writing a decision into `design.md` | one property over the four paths, since the lint reads the files whoever wrote them: `test_plan_shape.py::test_markers_fail`, whose cases include a delivery `## Delivery decisions` heading |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A change id in prose read as a citation | a fixture `` `stage-sessions` DEC-10, D-36 `` | The foreign rule of D-3 |
| The checklist passes 4,096 bytes | `wc -c` in task 2.1 | Shorten the failure-recovery table, not an item |
| A held change is never released | The list is not empty when 4.2 is due | Open in `handover.md`; 4.2 and 4.3 wait |
| A change cannot fit its budget and keep its facts | Step 3 of D-9 | Stop that change: Open in `handover.md` with the options split, cut scope, raise appetite; the owner decides |
| The navigator shows a migrated change's gate open | Its plan hash changed | No re-gate: the fact checklist and `validate --strict` are the migration's checks (DEC-12) |

## Risks / Trade-offs

RISK-1 to RISK-4 of `inputs/qa.md#q-risks`, accepted as mitigated: D-9, INV-2, D-4.
RISK-5: the code index is 62 commits behind, so impact counts are a floor; 4.2 greps first.
