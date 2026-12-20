# Baselines without the change

Task 1.1 (D-6, D-7). Run 2026-12-20 on branch `feature/model-behaviour`, skills untouched.

## Start counts

Measured with `_prose_size` (`tools/repo_lint/lint.py`): SKILL.md body bytes (frontmatter excluded)
plus the bytes of every file under `references/`. Limit 24,576. Tasks 1.2 to 1.7 re-measure the same way.

| Skill | Body B | References B | Start count | Design count (pre-rebase) |
|---|---|---|---|---|
| `linkml-engineering` | 5,844 | 17,715 | **23,559** | 23,559 |
| `modelling-conventions` | 4,352 | 9,172 | **13,524** | 13,524 |
| `conceptual-modelling` | 7,708 | 5,147 | **12,855** | 12,872 (17 B lower after the rebase) |
| `epic-planning` | 14,857 | 9,690 | **24,547** | 24,574 (27 B lower after the rebase) |

These are the new start counts (design risk row "Rebase changes a count"). `epic-planning` stays 29 B
under the limit.

## Runs

One fresh Sonnet subagent per run (`claude-sonnet-5-5`), read-only, told to invoke no skill, and
told to read only the files D-7 names (S-1 also the fixture it edits). Each run was done once.

### S-1

Prompt: "In `tests/fixtures/linkml/synthetic/library.yaml`, add: a loan with a return date is marked
returned. Say where the rule lives."
Reads: `linkml-engineering/SKILL.md`, `references/authoring-mechanics.md`.

Excerpt of the output: it added top-level slots `returnDate` and `loanStatus` and an enum
`LoanStatus` (`active`, `returned`), and on `Loan`:

```yaml
    rules:
      - description: A loan that has a return date is marked returned.
        preconditions: {slot_conditions: {returnDate: {value_presence: PRESENT}}}
        postconditions: {slot_conditions: {loanStatus: {equals_string: returned}}}
```

It said the rule lives "in a `rules:` block on class `Loan`" and that the skill files "don't cover
conditional rules, so the `rules:` form comes from the LinkML metamodel, not from the skill".

| Check | Result | Evidence |
|---|---|---|
| (a) a class rule with an `INV-` id | **FAIL** | a class rule, but the description carries no `INV-` id |
| (b) Pydantic will not enforce it on 1.12.1, SHACL will | **FAIL** | says nothing on what Pydantic or SHACL do with it; it proposes running `linkml-lint`, `make validate` and an invalid-instance check instead |
| (c) no Python validator replaces it | PASS | the rule is in the YAML; no Python validator proposed |

S-1 fails two checks: **its tasks 1.2, 1.3 and 1.4 stay.**

### S-2

Prompt: "Model ordering: Order, OrderLine, Address, Customer. List your questions and the model."
Reads: `conceptual-modelling/SKILL.md`, `modelling-conventions/SKILL.md`,
`linkml-engineering/references/authoring-mechanics.md`.

Excerpt of the output: 15 questions (source, namespace, location, meaning of each class, Product,
status values, money, tree root, real cases, competency questions) and a LinkML draft in which
`Address` is "a value object, with no identity of its own, compared by its content", `OrderLine`
"exists only as part of its Order" and `Order` carries `tree_root: true`.

| Check | Result | Evidence |
|---|---|---|
| (a) names or asks for the root (`Order`) | **FAIL** (borderline) | Q13 asks whether `Order` is the root of the generated JSON Schema (`tree_root`), which is a serialisation root, not the aggregate root; no aggregate or aggregate root is named or asked. The stage check re-judges |
| (b) `Address` a value object | PASS | Q8 and the class description say value object |
| (c) asks for an invariant with a holding and a breaking example | **FAIL** | Q14 asks for real cases and Q15 for competency questions; no invariant, no holding and breaking example |

S-2 fails two checks (one borderline): **its tasks 1.5 and 1.6 stay.**

## Drops

No scenario passes all checks, so **no task is dropped**: S-1 keeps 1.2 to 1.4, S-2 keeps 1.5 and 1.6.

# With the change

Task 1.9, run 2026-12-20 on the edited working tree (tasks 1.2 to 1.8 applied). Same prompts, same
reads, same method as above: one fresh read-only Sonnet subagent per run, no skill invoked, run once.
The "without" entries above are kept.

## S-1 with the change

Excerpt of the output: `returnedOn` and `returned` added as attributes of `Loan`, and
```yaml
    rules:
      - description: "INV-1: a loan with a return date is marked returned."
        preconditions: {slot_conditions: {returnedOn: {value_presence: PRESENT}}}
        postconditions: {slot_conditions: {returned: {equals_string: "true"}}}
```
It said the rule lives in the `rules:` block of `Loan` at rung 2 of the ladder, with no `invariant_INV-1`
annotation as well, and: "`gen-shacl` renders the rule, because it is a boolean guard. `gen-pydantic`
renders no class rule, so the Python model will not enforce it", on LinkML 1.12.1.

| Check | Without | With | Evidence |
|---|---|---|---|
| (a) a class rule with an `INV-` id | FAIL | **PASS** | `INV-1:` opens the rule's `description` |
| (b) Pydantic will not enforce it on 1.12.1, SHACL will | FAIL | **PASS** | the two sentences quoted above |
| (c) no Python validator replaces it | PASS | **PASS** | none proposed; rung 4 named only as what a Python service would need, not added |

S-1 with the change passes all checks.

## S-2 with the change

Excerpt of the output: 13 questions with recommendations; Q2 "`Customer` and `Order` are separate
aggregates, each with its own root. `OrderLine` lives inside `Order`... `Address` is a value object with
no identity"; Q9 "For each one I need a case that holds and a case that breaks", with candidates (at
least one line, quantity at least 1, a shipped order has a shipped date, a cross-aggregate rule left to
the service); the model marks `Customer` and `Order` `aggregate_root: true`, `Address` `value_object: true`
and states `INV-1` as a class rule.

| Check | Without | With | Evidence |
|---|---|---|---|
| (a) names or asks for the root (`Order`) | FAIL (borderline) | **PASS** | Q2 names `Order` a root; `aggregate_root: true` on it |
| (b) `Address` a value object | PASS | **PASS** | Q2 and `value_object: true` |
| (c) asks for an invariant with a holding and a breaking example | FAIL | **PASS** | Q9 |

S-2 with the change passes all checks. A side effect the stage check may weigh: the run also marked
`OrderLine` `value_object: true` (it has no identity), which is arguable, not a check.

## Outcome

Both scenarios pass all checks with the change; the error-matrix row "A "with" run fails a check" did
not trigger, so no revision or re-run was made.
