# Survey, stage 2: `shaping.md` (design.md#d-5)

Run 2026-12-03 on `517f8fc`.

## The gap row

Copied from `skills/test-strategy/references/shaping.md`, line 20:

| ROB | which invariants must hold, and how they reach the tester | `epic-planning` | none yet | none yet | the adversary | gap → C |

## Failures

### F-shaping-1: GitHub issue #143

- **What:** a PLAN passed `clarity-gate` at 9.25/10 after four rounds. It introduced the invariant
  "an entity has one label, held in two stores" and covered two write paths, rename and replace. It
  missed create, which let the second store start with a different label. The adversarial tester
  found it only after every task of the stage was built; the fix took a late pass of about 23
  minutes and a decision the lead took alone because the PLAN was silent.
- **Source:** skillery issue #143, "clarity-gate: trace each invariant to every write path that can
  break it" (open).
- **Question it raises:** does the PLAN name every write path that can break each invariant, with a
  test for each, before the gate passes it?
- **What would have caught it:** a `## Invariants` row with the six write-path kinds (create,
  update, replace, delete, bulk or import, internal), each with its paths or "none", and a
  checklist item that fails a row that leaves one kind unaddressed.

## Survey searches (design.md#algorithm--approach, step 3)

| Technique owner | Command | Hits |
|---|---|---|
| `epic-planning` | `gh issue list --state all --search "epic-planning"` | 8 |
| `epic-planning` | `gh pr list --state all --search "epic-planning"` | 42 |
| `epic-planning` | `grep -ril "epic-planning" openspec/changes/archive/*/evidence openspec/changes/archive/*/inputs` | 51 files |
| `clarity-gate` | `gh issue list --state all --search "clarity-gate"` | 3 |
| `clarity-gate` | `gh pr list --state all --search "clarity-gate"` | 50 |
| `clarity-gate` | `grep -ril "clarity-gate" openspec/changes/archive/*/evidence openspec/changes/archive/*/inputs` | 47 files |

Hits read for a further shaping failure:

- Issues: #143 is F-shaping-1. #417 (steps 7 and 8 cited an undefined P-0006) is a shaping text
  defect, fixed by PR #420 and closed; it concerns who attacks and gates, not an invariant or a
  missed write path, so it is not a further failure for this row. #315 (a moved test loses a guard)
  is already answered by step 6's lane sentence. #304, #384, #410, #413 and #144 concern manual
  scenarios, bug-fix routing, design patterns, layering and tester timing: none is an invariant
  that failed to reach the tester.
- Pull requests: the titles are deliveries and shapings of other EPICs; none records a missed
  invariant or write path.
- Archive: of the 51 and 47 files, the ones that also mention "write path" or "invariant" are
  planning inputs of the `test-strategy` and `delivery-process-and-tools` changes (inventories,
  criteria and touch maps, which record this gap row itself), one research synthesis, and one
  `cosmic-python` assessment. They were matched by word, not read in full; none was found to record
  a failure besides #143.

Further shaping failures found: none.

## Owner round (task 2.3, design.md#d-57)

Held by the lead, 2026-12-03. Kind 1: no failure beyond F-shaping-1. Kind 3: decision `fill` for
`ROB` confirmed by the developer, 2026-12-03.

## Decision table

| Row | Decision | Failure | Technique |
|---|---|---|---|
| `shaping.md` `ROB` (which invariants must hold, and how they reach the tester) | `fill` | F-shaping-1 | the `## Invariants` table with the six write-path kinds and the strict gate item |
