> Derives from: EPIC `evaluate-catalogue` ([`proposal.md`](proposal.md)); split from the archived
> `restructure-and-evaluate-catalogue` (parent D-1 to D-13). Re-derived 2026-12-05; old task ids in
> brackets so that change's records still match.

<!-- Each stage is one PR (parent D-6). A stage that runs a model starts only after its dated row in
     inputs/approvals.md (D-5). Amounts are the owner's and OPEN until given (DEC-3). -->

Starts after D and R2 are delivered (DEC-1).

## 0. Tooling (no model runs)

- [x] 0.1 Start gate (DEC-1, [D-7](design.md#d-7)): D (`generic-task-test-profiles`) and R2
      (`orchestrate-external-skills`) are delivered; re-check the drift table of `design.md`
      *Context* against the tree and fold any change into the PLAN. **Accept:** both changes
      archived or merged; the table dated anew.
- [x] 0.2 Adopt the converter ([D-3](design.md#d-3)): test first, `tests/test_trigger_cases.py`
      from the draft, covering a should-trigger and a near-miss grader, the namespaced match, a
      candidate description, and INV-4; then `tools/trigger_cases.py`. **Accept:** the tests pass;
      the draft in `inputs/batch-c-worktree/` is left as history.
- [x] 0.3 One route ([D-4](design.md#d-4)): rewrite the trigger section of `tests/evals/README.md`
      to [D-2](design.md#d-2)'s command; keep "Isolate the run" under a dated "Superseded"
      paragraph. In `.github/workflows/plugin-eval.yml`: model default `claude-haiku-5-5`; bundle
      choices the six of [D-8](design.md#d-8); ablation choices `none` and `with-without` (was
      `auto`, not a CLI value). **Accept:** `make validate` green; the links from the records of D
      and R2 still resolve.
- [x] 0.4 Create `inputs/approvals.md` ([D-5](design.md#d-5)) with one table, header
      `| Date | Stage | Approved | Runs | Unit cost |`, and no rows. Evidence stays in
      `inputs/evidence/<batch>.md` with parent D-1's header. **Accept:** the file exists and carries
      no amount the owner has not given.

## 1. Calibration and route proof (after approval) [was 2.4, 6b.1]

- [x] 1.1 The owner approves the calibration runs ([D-5](design.md#d-5), amount OPEN). **Accept:**
      dated row in `inputs/approvals.md`.
- [x] 1.2 Calibrate (parent D-12, [D-2](design.md#d-2)): one trigger query and one full outcome
      case (`quotation-bind`, grader included) on `claude-haiku-5-5`. **Accept:** both unit costs
      and the CLI version in `inputs/approvals.md`.
- [x] 1.3 The lead presents the route-proof estimate; the owner approves it ([D-5](design.md#d-5),
      DEC-3; amount OPEN; no carry-over). **Accept:** dated row.
- [x] 1.4 Run `tests/evals/triggers/test-strategy.json` through [D-2](design.md#d-2) and
      [D-3](design.md#d-3) as "before"; on a miss, sharpen the description (parent D-7) on the
      tuning half only ([D-9](design.md#d-9)), add a probe pair, run "after"; `test-strategy` is
      held by `review-restructure` ([DD-5](design.md#dd-5)), so a miss is recorded "held" and the
      sharpening waits for its merge. **Accept:**
      `inputs/evidence/test-strategy.md` row per parent D-1, with both halves; the spec's trigger
      pass rule holds or the row says "reverted" or "held" ([DD-5](design.md#dd-5)); INV-1 and INV-5 hold.

## 2. Suites "before" and agent cases (after approval) [was 4.1–4.4, 6b.2]

- [ ] 2.1 The lead presents the stage 2 estimate (96 runs, [D-5](design.md#d-5)); the owner
      approves it. **Accept:** dated row.
- [ ] 2.2 Write the 20 skill cases of [D-8](design.md#d-8) under `tests/evals/<bundle>/` (parent
      D-3), each with an `llm` and a `tool_used` grader; vault cases with `scaffold_script`.
      **Accept:** each of the six bundles has a suite (spec, first requirement).
- [ ] 2.3 Agent cases ([D-8](design.md#d-8), parent D-3): a return and a refusal case for each of
      `epic-planner`, `implementer`, `code-reviewer`, each `prompt.md` opening with its `runs:`
      line. **Accept:** 6 cases; each `runs:` scenario exists in its `.feature` (spec, second
      requirement).
- [ ] 2.4 The `test-strategy` baseline ([D-2](design.md#d-2), `--ablation with-without`): three
      cases, the three tasks of its
      [design D-11](../archive/2026-11-14-test-strategy/design.md#decisions). **Accept:** both arms'
      scores in `inputs/evidence/test-strategy.md`.
- [ ] 2.5 Run every suite once as "before" ([D-2](design.md#d-2)). A failing agent case is that
      agent's failure case. **Accept:** `inputs/evidence/suites.md`, a row per case with score and
      cost; total ≤ the approval.

## 3. Batch A: long descriptions (one approval and PR per sub-batch) [was 5.0–5.4]

- [ ] 3.1 Q-1 answered (stage 1's approval round). Then the list ([DD-4](design.md#dd-4)): the
      skills whose trigger "before" misses, longest first, sub-batches of ≤ 5
      ([D-7](design.md#d-7)); the lead presents each estimate, the owner approves it
      ([D-5](design.md#d-5)). **Accept:** the list and each dated approval in
      `inputs/approvals.md`.
- [ ] 3.2 Per sub-batch ([D-2](design.md#d-2), [D-3](design.md#d-3)): write or reuse the trigger
      sets, fixed before "before"; before; drafts within the skill's lint cap by posture, on the
      tuning half only ([D-9](design.md#d-9)); after; probe pair per kept description; a held skill
      ([DD-5](design.md#dd-5)) waits. **Accept:** `inputs/evidence/A<n>.md`, a row per skill with
      both halves (spec, third and fourth requirements); INV-5 holds.
- [ ] 3.3 Close batch A ([D-7](design.md#d-7)). **Accept:** `make lint` green (caps hold) and every
      skill of the list has a verdict row, or a row saying why it stays.

## 4. Suites "after" and closing (after approval) [was 6.1, 6.3, 7.3]

- [ ] 4.1 The lead presents the stage 4 estimate (78 runs, [D-5](design.md#d-5)); the owner
      approves it. **Accept:** dated row.
- [ ] 4.2 Rerun every suite as "after", agent cases included ([D-2](design.md#d-2)). **Accept:**
      the after column in `inputs/evidence/suites.md`; any worse case has a verdict.
- [ ] 4.3 Sum the cost column of every evidence file against each approval
      ([D-5](design.md#d-5), INV-2). **Accept:** the sum ≤ the approvals, stated in the final PR.

## Open todos (deferred 2026-12-16, R-0012)

- [ ] T-1 Resume only after `scenario-runner` is archived; re-derive the PLAN from stage 2 and re-gate it.
- [ ] T-2 Cite `skill-scenarios`' spend and record requirements; drop this change's own spend rules (`scenario-runner` OQ-5).
- [ ] T-3 Convert `inputs/approvals.md` to the seven-column ledger (Date, Id, Scope, Models, Runs, Cap USD, Ceiling USD); the old rows stay as history.
- [ ] T-4 Re-check DD-5: `review-restructure` is archived (2026-12-14); rerun the `test-strategy` trigger *before* on its current description.
- [ ] T-5 Issue #445: the owner may close it with a pointer to the archived `agent-runtime` (its DEC-6).
- [ ] T-6 A grader's `max: 0` is still unconfirmed (no near-miss fired in 60 runs).

## Roadmap

0.1 · 0.2 · 0.3 · 0.4 · 1.1 · 1.2 · 1.3 · 1.4 · 2.1 · 2.2 · 2.3 · 2.4 · 2.5 · 3.1 · 3.2 (× sub-batches) ·
3.3 · 4.1 · 4.2 · 4.3. Batch B [was 6.2] is dropped (DEC-4, [D-6](design.md#d-6)). Follow-up
outside this change: the "full skill / rules only / no skill" comparison EPIC (DEC-6).

## Verification

Per stage: `make validate` green, the evidence rows complete, INV-1 to INV-3 and INV-5 checked by the stage
checker; the PLAN itself by the full clarity gate before stage 0 starts.
