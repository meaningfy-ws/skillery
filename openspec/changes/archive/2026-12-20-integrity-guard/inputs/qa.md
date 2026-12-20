# Q&A record: integrity-guard

Secondary input, never groomed or deleted; `proposal.md` is the primary truth. Shaped on
2026-12-19 by a planner subagent that could not ask the owner. Three kinds of entry:

- **Owner** — decided by the owner in conversation on 2026-12-19 (the initiative's shared brief).
- **Drafted** — the planner's draft from the seed's *Done when* column; carried into `design.md`.
- **Round 2** — Q-1 to Q-8 below, returned to the owner and answered as recommended: adopted by
  the lead for the owner, 2026-12-19 (brief decisions 12 and 15).

## Seeds and sources read

- `inputs/seeds/handover.md` (verbatim): WP 2, gap G2, the *Where each check runs* row, the WP 10
  rule "lowering a level needs a decision id", the scenario sign-off question.
- The initiative brief (owner decisions 1 to 9, economy rules, shared-file owners, no-gos).
- `skills/project-setup/assets/templates/quality/check_contracts.py` (the style), its tests
  `tests/test_quality.py` (TC-07) and `tests/test_quality_properties.py`.
- `skills/project-setup/assets/templates/root/Makefile.tmpl` (`BASE ?= develop`, `check-quality`,
  `CHECKS`, `--cov-fail-under=80`), `dot-coveragerc` (`fail_under = 80`), `scaffold.sh` (installs
  `check_contracts.py` for code archetypes; default Python 3.12).
- `skills/stage-check/SKILL.md` (Read, Check item 1).
- `skills/epic-delivery/references/stage-loop.md` (Prepare's R-0033 line, the task gate, the ledger).
- The sign-off text: `skills/bdd-gherkin/SKILL.md`; `skills/epic-planning/SKILL.md` (Quick Start,
  step 8, the closing round's item 2); `skills/test-strategy/references/inventory.md` and
  `references/shaping.md` (CHK-68); `openspec/specs/epic-shape/spec.md` (requirement text and two
  scenarios); `openspec/specs/epic-delivery/spec.md` ("People validate once per EPIC", already
  R-0033; scenario "A sign-off that does not block"); the project-setup doc templates
  `develop/agents.adoc` and `develop/testing.adoc`.
- History: `archive/2026-12-14-review-restructure` task 2.10 and its seed
  `retire-scenario-sign-off-seed.md` (it retired the sign-off in `epic-delivery` only; the other
  owners were left to a follow-up, its DD-5).
- Rules: `docs/rules/P-0003` (minimum), `P-0010` (no questions in building), `P-0013` (scripts
  follow the cosmic-python layers, tests first). R-0033 lives in the owner's vault rulebook; its text
  is quoted in the review-restructure seed.

## Q: Which sign-off rule stands?
- Asked because: `bdd-gherkin` and `epic-planning` ask for a developer sign-off; `stage-loop.md` and
  R-0033 say the developer is not asked (G2, concept 7).
- Answer (Owner): R-0033 stands. The developer is not asked; EPIC 4 corrects `bdd-gherkin`,
  `epic-planning` step 8 and CHK-68.
- → DEC-1

## Q: Where do the guard's rules live?
- Asked because: the guard needs one owner for its rules, apart from the script.
- Answer (Owner): in the new skill `assurance-profile` (created by EPIC 3); `project-setup`
  carries the script as a template and installs it.
- → DEC-2

## Q: Which tiers run the guard?
- Answer (Owner): the seed's tier table: off in Script, enforced in Standard and Critical.
- → DEC-2

## Q: Is the profile file a gate config?
- Answer (Owner, the seed's WP 10 rule): yes; raising a level is always allowed, lowering one
  needs a decision id, and the guard enforces it.
- → DEC-6

## Q: Failure case?
- Answer (Owner, decision 7): the seed's gap row G2 is the recorded failure case.
- → Why

## Test-scenario interview (Drafted)

What the EPIC must prove. The design phase turns these into `.feature` coverage and pytest cases.

| # | Scenario | Expected |
|---|---|---|
| S-1 | Each guarded kind without a decision line: a deleted test, a removed assertion, an edited `.feature`, a lowered `fail_under`, a new `skip` with no issue link, a removed contract decorator, a lowered profile level | exit 1, one `file:line: what: reason` line each |
| S-2 | The same seven changes with a decision line naming the path | exit 0, one `lifted by <id>` line each |
| S-3 | A decision line that names another path | the finding stays, exit 1 |
| S-4 | A diff that only adds tests or assertions, or raises a profile level | exit 0, no output |
| S-5 | Not a git repository; no merge base with `BASE`; a base file that does not parse | exit 2, one message on stderr |
| S-6 | A test file renamed or moved | each of its tests counts as removed (a finding) |
| S-7 | A Script-tier skeleton | the guard is not in `CHECKS` |
| S-8 | The checker reads a stage whose `Results` show an unlifted finding, or a lift whose id is in no decision file | item 1 is a no |
| S-9 | The sign-off texts | no sentence in the named files asks the developer to sign off scenarios |

Manual checks: none; every row is automatable.

## Invariants interview (Drafted)

| # | Fact that stays true | Holds | Breaks |
|---|---|---|---|
| INV-1 | A guarded change with no decision line naming its path never exits 0 | a deleted `test_total`, no line → exit 1 | the same deletion done by renaming the file exits 0 |
| INV-2 | A diff that only strengthens (adds tests, adds assertions, raises a level) exits 0 with no output | one new test → no output | a new test function reported as "assertions changed" |
| INV-3 | Profile lowering is monotone: a finding exactly when some concept's effective level in the new profile is below the old | Critical → Standard is a finding; Standard → Critical is not | a reason-only edit of an override reported as lowering |
| INV-4 | The output is a function of the base tree and the working tree only, sorted by file and line | two runs give the same bytes | the order follows the filesystem |
| INV-5 | A decision line lifts only findings on the path it names | `D-3 tests/unit/test_a.py` lifts nothing in `test_b.py` | one `D-3` anywhere lifts every finding |
| INV-6 | A read failure exits 2, never 0 | no merge base → 2 | no merge base → empty diff → 0 |

## Risk interview (Drafted)

| Id | Risk | Likely | Bad | Response |
|---|---|---|---|---|
| RISK-1 | The guard blocks legitimate test refactors (merge, rename, move) | high | low | Mitigate: a decision line lifts it; the lead records the id in Prepare, before the brief |
| RISK-2 | A builder writes its own decision line to lift a finding | medium | high | Mitigate: lifted findings are printed; the checker verifies each id in the change's decision files |
| RISK-3 | EPIC 3's profile format differs from what this EPIC assumes | medium | medium | Mitigate: starts after `assurance-profile` archived; the PLAN re-reads its spec |
| RISK-4 | Assertion counting misreads helpers (an assert moved into a helper) | medium | low | Accept: a decision line lifts it |
| RISK-5 | `BASE` is missing in a shallow clone or a repo without `develop` | medium | low | Mitigate: exit 2 with the message; `BASE=` overrides |
| RISK-6 | `Makefile.tmpl` and `stage-loop.md` are edited by EPICs 1, 2, 3, 6, 8, 9 too | high | low | Mitigate: the second to land rebases |

## Round 2 (adopted by the lead for the owner, 2026-12-19: each answer is the recommendation A)

Further owner rulings that shape the PLAN (brief decisions 10 to 16):

- Decision 10: an edit to `epic-planning` or `project-setup` prose deletes at least as many bytes as
  it adds; the PLAN states the sums (`design.md` D-8). → DEC-1
- Decision 11: the guard's rules are data or script, not prose. → DEC-3
- Decision 12: CHK-68 retired in place in `inventory.md`, its `shaping.md` row dropped; Q-8's
  heading stays, an accepted `RISK-`. → DEC-1, RISK-5
- Decision 14: deltas and a gated PLAN now, against `assurance-profile` D-10, DEC-10, DEC-11. → DEC-2
- Decision 16: this EPIC owns detecting a removed contract decorator or validator; the mutation
  marker follows the tool EPIC 8 pins; testing rule 14 keeps its guard clause beside Semgrep. → DEC-4

### Q-1: Where does the guard find a decision id?
- Asked because: the seed says "the commit body or the PR's decision lines", but the task gate runs
  before the lead's commit and the PR body is not local.
- Options: (A) a line holding a decision id and the finding's path, in a commit message between the
  merge base and `HEAD`, or in the change's `design.md` or `evidence/decisions-log.md` in the
  working tree; (B) commit messages only, so the guard runs in the full gates only; (C) an inline
  marker comment at the change site, as `check_contracts.py` does (impossible for a deletion).
- Recommendation: A. The lead records the `D-n` in Prepare before the brief, so the builder's task
  gate passes.
- → DEC-5 (adopted A)

### Q-2: How are added suppressions treated?
- Asked because: the seed fails "beyond a count the PR body states", which the task gate cannot read.
- Options: (A) not a finding: the guard prints one `n suppressions added` line when n > 0, the lead
  writes n in the PR body, the checker compares; (B) a finding per file unless a decision line
  names it; (C) a stated count `suppressions: <n>` on a decision line, default 0.
- Recommendation: A. Each suppression already needs a reason (`mfy-suppression-without-reason`); B
  and C would stop the builder on every reasoned `noqa`.
- → DEC-4 (adopted A)

### Q-3: What does "outside a planning session" mean for a script?
- Options: (A) the guard runs only in the task gate and the full gates, which planning never runs,
  so every changed `.feature` or spec in the diff is a finding; (B) the guard skips files under a
  change folder whose PLAN is not yet gated.
- Recommendation: A.
- → DEC-4 (adopted A)

### Q-4: Which other texts join the one sign-off rule?
- Asked because: besides `bdd-gherkin`, `epic-planning` and CHK-68, four places still ask for or
  describe a sign-off: the `epic-shape` living spec (a requirement line and two scenarios), the
  `epic-delivery` spec scenario "A sign-off that does not block", and the project-setup pages
  `develop/agents.adoc` and `develop/testing.adoc`.
- Options: (A) all four, so no text contradicts R-0033; (B) only the `epic-shape` spec, which a
  change to `epic-planning` step 8 must update anyway; (C) only the three the brief names.
- Recommendation: A; each is a one-line edit.
- → DEC-1 (adopted A)

### Q-5: What does CHK-68 become?
- Options: (A) retired in place, id kept, pointing to CHK-62 (the interview), CHK-10 (traceability)
  and the acceptance demo, its `shaping.md` row removed; (B) rewritten as "the developer is not asked
  (R-0033)" and kept as a row.
- Recommendation: A. It is one check in two files of `test-strategy`, within owner decision 2.
- → DEC-1 (adopted A)

### Q-6: One file or layers for the template script?
- Asked because: P-0013 asks scripts in this repo to follow the cosmic-python layers; the seed asks
  for the style of `check_contracts.py`, one standard-library file copied into `scripts/quality/`.
- Options: (A) one file, its functions grouped as pure rules, one git reader and `main`; (B) a
  package under `scripts/quality/integrity/`.
- Recommendation: A, recorded as a `DEC-` that cites P-0013.
- → DEC-3 (adopted A)

### Q-7: Which proof stands for the seed's "replayable scenarios by the convention of `tests/scenarios`"?
- Asked because: `tests/scenarios` runs paid model sessions; the guard is a deterministic script.
- Options: (A) pytest cases on a fixture git repo in `tests/test_quality.py`, as TC-07 does for
  `check_contracts.py`, plus one `tests/features/` scenario for the checker's changed behaviour
  (AGENTS.md, behavioural agent change); (B) A plus one paid scenario run.
- Recommendation: A.
- → DEC-7 (adopted A)

### Q-8: Does the `bdd-gherkin` heading keep its name?
- Asked because: *Scenario sign-off and the traceability check* is cited by CHK-10 in
  `test-strategy/references/inventory.md` and by `develop/testing.adoc`; owner decision 2 lets only
  CHK-68 change in `meaningfy-core`.
- Options: (A) keep the heading; its body states that the developer is not asked (R-0033);
  (B) rename it *Traceability check* and update CHK-10's citation, a second core row.
- Recommendation: A.
- → DEC-1 (adopted A)
