# EPIC: integrity-guard — a check cannot be weakened unnoticed

**Parents:** seed `inputs/seeds/handover.md` G2, WP 2, WP 10's lowering rule; `assurance-profile` DEC-4, DEC-5, DEC-10, DEC-11; rule R-0033; `review-restructure` DD-5
**Starts after:** `assurance-profile` archived. Shares `Makefile.tmpl` (owner `assurance-profile`) and `epic-delivery/references/stage-loop.md` with EPICs 1, 2, 6, 8, 9: the second to land rebases.

## Why

An agent told to make tests pass can delete a test, drop an assertion, edit a `.feature` file, add
a `skip`, remove a contract or lower `fail_under`, and no check notices (G2, the failure case).
`check_contracts.py` already fails an `.importlinter` ignore without a decision id; tests, scenarios
and gate configs, which the agent is rewarded for satisfying, get no such guard. Every later EPIC
of the initiative assumes the checks are intact.

G2 also holds a contradiction: `bdd-gherkin` and `epic-planning` ask the developer to sign off
scenarios; `epic-delivery` and rule R-0033 say the developer is not asked.

## Appetite

**MEDIUM.** One new check (a script, its target, its registry row) with tests; neighbours touched
lightly: the checker's item 1, one ledger row, the sign-off sentences.

## Kind

development

## Solution outline

- Standard and Critical projects run `check_test_integrity.py` in `make check-all`, so in the task
  gate and the full gates; Script projects do not.
- Seven kinds of weakening fail it unless a decision line names the file; a lifted finding is
  printed with its id.
- The checker runs the guard and reads its lines for `stage-check` item 1.
- No text of the toolkit asks the developer to sign off scenarios.

| Reader | Adds | Removes |
|---|---|---|
| Builder | output only on a finding | none |
| Reviewer | none | none |
| Checker | one command and its lines | reading the fix diff for weakened tests, scenarios and configs |
| Lead | one ledger row; a decision line before a brief that weakens a check | the closing round's sign-off item |

## Key decisions

All adopted by the lead for the owner, 2026-12-19 (`inputs/qa.md`).

- **DEC-1** R-0033 stands: the developer is not asked to sign off scenarios. So: correct
  `bdd-gherkin`, `epic-planning` (Quick Start, step 8, closing round), the `epic-shape` and
  `epic-delivery` living specs, project-setup's `agents.adoc` and `testing.adoc`; retire CHK-68 in
  `inventory.md` and drop its `shaping.md` row, the only core edits. The `bdd-gherkin` heading
  stays (accepted risk).
- **DEC-2** Wiring is the interface of `assurance-profile` DEC-11: row `integrity-guard` in
  `tiers.tsv` becomes `make`, target `check-integrity`, off in Script, enforced above; one
  `Makefile.tmpl` target; `scaffold.sh` installs the script for code archetypes.
- **DEC-3** The script keeps `check_contracts.py`'s form: standard library, one file grouped like the
  layers (P-0013), `[BASE]` defaulting to the Makefile's `BASE`, `file:line: what: reason`, nothing
  when clean, exit 0, 1 or 2. Its rules are its data (owner decision 11); `assurance-profile` gets
  one pointer sentence.
- **DEC-4** Seven finding kinds: a test removed; fewer assertions in a test; a skip, xfail or
  quarantine without an issue link; any `.feature` or spec change; a contract decorator or validator
  removed or changed; a gate config changed or a gate lowered; a profile level lowered. Added
  suppressions are counted, never blocked.
- **DEC-5** A decision line lifts a finding: one line holding a decision id and the finding's path,
  in a commit message since the merge base or in an open change's `design.md` or
  `evidence/decisions-log.md`. Not: the PR body (not local).
- **DEC-6** Lowering follows `assurance-profile` DEC-5: a row's effective level falls, or the
  profile is deleted. An override's own `decision` field lifts its row.
- **DEC-7** Proof: pytest on fixture git repositories, one `tests/features/` scenario for the
  checker, a text test for DEC-1; no paid scenario run (owner decision 13).

## Rabbit-holes

Judging whether a config change loosens (that is `conformance-and-drift`'s); `pyproject.toml` tool
tables (each watched file shadows its table); `parametrize` rows; assertions inside helpers; who wrote
a decision line (the checker verifies). Details: `design.md#risks--trade-offs`.

## No-gos

- Judging what a test or contract means; watching Skillery's own repository.
- A CI job or pre-commit hook; a new lens, role or agent; mutation or symbolic runs.
- Defining the profile format or the tier levels (`assurance-profile`).
- Text in the bodies of `epic-delivery/SKILL.md` or `cosmic-python/SKILL.md`; `meaningfy-core`
  edits beyond CHK-68; net added prose in `epic-planning` or `project-setup`.

## Success measures

- **Caught.** Input: one fixture repository per kind. Baseline 0 of 7. Target: 7 of 7 fail without a
  decision line and pass with one. Not by: matching fixture names in the script.
- **One sign-off rule.** Input: the DEC-1 files. Baseline: 21 lines match `sign(s)? off|sign-off`
  beside the R-0033 statements. Target: none says the developer signs off or is asked to; the cited
  heading stays. Not by: deleting the traceability check.

---

## What Changes

- New `project-setup/assets/templates/quality/check_test_integrity.py`; `Makefile.tmpl`, `scaffold.sh`.
- `assurance-profile`: one `tiers.tsv` row, one `SKILL.md` sentence.
- `stage-check/SKILL.md` item 1; `epic-delivery/references/stage-loop.md` ledger row and Challenge line.
- `bdd-gherkin`, `epic-planning`, `test-strategy` (CHK-68), two project-setup doc templates.
- Tests: `tests/test_check_test_integrity.py`, `tests/test_sign_off_text.py`, `tests/features/integrity-guard.feature`; CHANGELOG.

## Capabilities

### New Capabilities
- `test-integrity-guard`: what the guard blocks, what lifts a finding, where it runs, what the checker reads.

### Modified Capabilities
- `epic-shape`: no scenario sign-off at the gate or in the closing round.
- `epic-delivery`: the hand-over scenario that assumed a pending sign-off.

## Impact

The files of *What Changes*; Standard and Critical projects gain a gate step.
