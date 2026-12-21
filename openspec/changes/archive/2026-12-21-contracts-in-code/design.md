> Derives from: `contracts-in-code` (EPIC, `proposal.md`)

## Records touched

`evidence/spike-report.md`; seed rules; `integrity-guard` K5 and `make check-integrity`.

## Context

Prose by `_prose_size`, 2026-12-20: `cosmic-python` 24,550, `epic-planning` 24,502,
`meaningfy-code-review` 10,003.

## Decisions

### D-1 Skill layout (DEC-4, DEC-7, DEC-9)
`SKILL.md`, no `references/`, body under 6,144: rules as bullets `Rule 1` to `Rule 8`; the four
entries, the only rows starting `` | ` ``; DEC-9's lines; the switch. Assets: `contract-forms.md`
(per-layer table), `examples.md` (the spike's snippets).

### D-2 Spike corrections (DEC-2, DEC-5, DEC-6)
Rule 5: "an implementation adds no precondition", review only, as icontract ORs it with the port's.
A condition mypy must check is a typed named function. The switch: `evidence/spike-report.md#d-the-production-switch`, no default.
icontract-hypothesis is not pinned; the skill names plain `@given`.

### D-3 Pin
`"icontract==2.7.3"` first in `dependencies` of `pyproject.toml.tmpl`.

### D-4 Byte offsets (DEC-3, DEC-8, DEC-10)
| File | Edit | Net |
|---|---|---|
| `cosmic-python/SKILL.md` | Related gains the skill (22); delete the intro sentence "It is not system design: … belong to `architecture`." (89), which Delegates states; fallback: Quick Start's last line (63) | −67 |
| `invariants.md` | Kind and Home join the column sentence; the worked example is one row with both, marked cross-aggregate; delete the failed-PLAN table, "Addressing all six kinds shows the missing create:", "The gate fails the first and passes the second." | −11 |
| checklist item 10 | "Each row also names its *Kind* (`state` or `history`) and its *Home*; a row without both fails the same way." | +109 |
| `meaningfy-code-review` | lens intro "and of `design-by-contract`'s entries"; `design`: the four ids, "a precondition its own body checks again"; `correctness`: "**Property quality**: a property a plausible wrong implementation also passes is a finding."; Related | +341 |

### D-5 Template columns (DEC-8)
`| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |`,
in `project-setup`'s copy, then `make bundles`.

### D-6 Brief line (DEC-3)
The builder brief's **Read:** line gains "; `design-by-contract` when the task names an `INV-` row
or a port". **Fixer only:** stays. Open question 1.

### D-7 Paid runs (owner decision 13)
Trigger: `tests/evals/triggers/design-by-contract.json`, 10 + 10 queries, `--ablation
with-without`, per `tests/evals/README.md#trigger-sets`. Lens: scenario `misplaced-contract/` under
`meaningfy-code-review`, a model validator spanning two aggregates; score 1 when the report cites
`BP-INVARIANT-IN-MODEL` under `design`. Each needs an owner row in `inputs/approvals.md`.

## Algorithm / approach

"Postcondition for INV-2 on `OrderRepository`" loads the skill; the port carries the contract, the
fake none; a fake returning another order fails with INV-2. Anti-patterns: numbering the rules (the cross-check reads them as
entries); moving a rule to an asset for room (RISK-8).

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | `cosmic-python` and `epic-planning` prose not above the Context sizes | holds: −67; breaks: pointer, no deletion | create: a reference file; update: 3.1, 3.2; replace: none; delete: none; bulk or import: a rebase; internal: none | `_prose_size` before and after, in each Done when |
| INV-2 | Each entry of both owners has an accepted checker; no id in both | holds: four ids in the skill; breaks: `BP-COMMAND-QUERY` in both | create: 1.2; update: a cell edit; replace: none; delete: none; bulk or import: a rebase; internal: none | `test_the_live_catalogue_names_only_real_checkers`, `test_no_id_has_two_owners` |
| INV-3 | Both template copies identical, with Kind and Home | holds: empty diff; breaks: five columns | create: none; update: 3.3; replace: `make bundles`; delete: none; bulk or import: a rebase; internal: none | stale-copy gate; `test_invariants_columns` |
| INV-4 | Skill prose ≤ 8,192, body < 6,144 | holds: no references; breaks: the table in the body | create: a reference file; update: 1.2; replace: none; delete: none; bulk or import: none; internal: none | `test_design_by_contract_caps` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A fake adds a precondition | nothing at run time | `design` review, Rule 5 |
| A typo in a contract lambda | mypy silent; `AttributeError` when reached | the typed-function rule |
| Tests under `-O` or `PYTHONOPTIMIZE` | contracts off | the switch names it (RISK-10) |
| An async contract never awaited | "never awaited" warning | the skill: checks run on `await` |
| A contract removed | `make check-integrity` K5 | a decision id lifts it |
| The skill does not fire | trigger run below the pass line | revise the description; re-run |
| The lens run scores 0 | `score` | sharpen the `design` cell; re-run within the approval |

## Risks / Trade-offs

- RISK-1 to RISK-9: `inputs/qa.md`; RISK-1 closed by the spike, RISK-3 realised.
- **RISK-10** `PYTHONOPTIMIZE` turns contracts off in tests. Low, medium. Accept: no CI change.
- **RISK-11** *Kind* also names the write-path kinds. Medium, low. The cell names its values.
- **RISK-12** Files shared with `strict-typing`, `integrity-guard`, `rules-to-checks`
  (`tasks.md#roadmap`). High, low. The second to land rebases; all keep both skills' prose net negative.

## Open Questions

1. D-6 against the no-go "no change to the fixer card": the template is the builder and fixer card.
2. `inputs/qa.md` Q10, the split (DEC-11): shaped as (a), unanswered.
