# Q&A record: contracts-in-code

Secondary input, never groomed or deleted; `proposal.md` is the primary truth and wins on conflict.
Shaped on 2026-12-19 by a planner subagent that could not ask the owner. Answers are marked by
source: **owner** (the decisions in the initiative's shared brief, rounds 1 and 2), **seed**
(`seeds/handover.md`), or **adopted by the lead for the owner, 2026-12-19** (the planner's
recommendation, adopted under brief decision 15). One item is still **open**.

## What was read

- `seeds/handover.md` in full (sections *Contracts in code: the Python practice*, *Contracts in code
  (WP 3)*, gap G3, the WP 3 and WP 11 rows, *The review set*, *Ideas from the source literature*,
  *Risks and open questions*).
- The initiative's shared brief: owner decisions 1 to 9, round 2 decisions 10 to 16, the economy
  rules, the file owners and the no-gos.
- The files this EPIC changes, at 4.4.0 in the worktree: `skills/cosmic-python/SKILL.md` and its
  catalogue (40 entries; prose 24,550 of 24,576 bytes), `skills/epic-planning/references/invariants.md`
  (skill prose 24,573 bytes), both `design.md` template copies (identical),
  `skills/meaningfy-code-review/SKILL.md` (10,002 bytes of body),
  `skills/clarity-gate/references/clarity-gate-checklist.md` item 10 (skill prose 7,059 bytes),
  `skills/project-setup/assets/templates/root/pyproject.toml.tmpl`,
  `skills/project-setup/assets/templates/quality/check_contracts.py`.
- For a new skill: `docs/development/creating-skills.md`, `bundles.yaml`, `facets.yaml`
  (`maturity`: experimental, stable, deprecated), `tests/trigger_probes.yaml`, the README's *What's
  inside* table, `skills/skill-orchestration/references/meaningfy-building.md`, the existing skill
  names (the legal bundle's `contract-practice` among them).
- Constraints found in the repo: `tests/test_quality.py` cross-checks the "Checked by" cells of
  `CATALOGUE_SOURCES`, today only `cosmic-python`'s two files; `tools/repo_lint` reports a
  non-reciprocal Related link (advisory); `openspec/specs/code-principles-governance` names
  `cosmic-python` as the single catalogue owner; `openspec/specs/pr-review-modes` anchors the lens
  regions to `cosmic-python` ids; `tests/scenarios/README.md` (paid runs, local only, dated owner
  approval); rules P-0003, P-0004, P-0013.

## Owner decisions that apply

## Q: What failure case does this EPIC answer?
- Asked because: AGENTS.md *Failure-first*.
- Answer (owner, decision 7): the seed's gap table; this EPIC cites G3.
- → DEC-1

## Q: Are contracts on in production?
- Asked because: the seed's open decision *Contracts in production*.
- Answer (owner, decision 6): on in every test run; in production a per-project `DEC-`; the toolkit
  states no production default.
- → DEC-5

## Q: Is the icontract usage in the seed binding?
- Asked because: the seed's snippets were never run.
- Answer (seed, Risks; owner, assignment): no; a spike on an abstract port, an async service and the
  production switch comes first.
- → DEC-2

## Q: Where does the contract practice live?
- Asked because: `cosmic-python` has 26 bytes of prose budget left.
- Answer (owner, decision 10): its own small building skill, created by this EPIC, loaded only when
  a task names an invariant or a port. `cosmic-python` gets no reference file and no catalogue rows.
  It may get one pointer line only if it deletes as many bytes as it adds. The eight rules, the
  per-layer table and the four entries live in the new skill.
- → DEC-3, DEC-4

## Q: How large may the new skill's prose be, and what is not prose?
- Asked because: owner decision 11.
- Answer (owner, decision 11): small; the check script is a scaffold template; worked examples and
  the per-layer table may be assets; behaviour a script or hook enforces is not prose. The cap
  (question 9) is the planner's: 8,192 bytes of body plus references, body under 6,144; adopted
  by the lead for the owner, 2026-12-19.
- → DEC-7

## Q: May `epic-planning` grow?
- Asked because: it has 3 bytes left.
- Answer (owner, decision 10): every edit to `cosmic-python`, `project-setup` or `epic-planning`
  deletes at least as many bytes as it adds; the `design.md` template copies are assets.
- → DEC-8

## Q: How are the skill and the lens change proven?
- Asked because: round 1 question 6.
- Answer (owner, decision 13): scripts and config by pytest on fixtures; Gherkin plus one paid
  scenario run for the misplaced-contract lens case and one for the new skill's trigger, each a
  task marked "show the owner before starting".
- → What Changes, Tests

## Q: Who owns the neighbouring pieces?
- Asked because: round 1 question 7 and the clash report.
- Answer (owner, decision 16): `integrity-guard` detects a removed contract decorator or validator;
  `port-contract-tests` owns how a port names its exceptions, and this skill cites it; the EPIC
  that lands a check writes its own "Checked by" cell.
- → DEC-4, DEC-9, No-gos

## Q: Does this EPIC touch `meaningfy-core`?
- Answer (owner, decisions 2 and 12): no.
- → No-gos

## Round 1 (answered)

## Q1: Does "the contract is the documentation" stay in this EPIC?
- Answer (adopted by the lead for the owner, 2026-12-19): no; parked as a later EPIC after
  `mutation-on-changed-code`.
- → DEC-12

## Q2: How many catalogue entries?
- Answer (adopted, 2026-12-19): four one-line entries; their home is now the new skill (decision 10).
- → DEC-4

## Q3: How does the trace check avoid a vacuous pass on a reused id?
- Answer (adopted, 2026-12-19): a trace counts only in lines the branch adds against its merge base.
- → binds `invariant-trace` (DEC-11)

## Q4: Which profile concepts does the trace check serve?
- Answer (adopted, 2026-12-19): both; the Home cell sets the kind of trace required.
- → binds `invariant-trace` (DEC-11); this EPIC fills the Home cell (DEC-8)

## Q5: Does the clarity gate check the Kind and Home cells?
- Answer (adopted, 2026-12-19): yes, item 10 gains one clause.
- → DEC-8

## Q6: How is the lens change proven?
- Answer (owner, decision 13): see above.

## Q7: Who detects a removed contract?
- Answer (owner, decision 16): `integrity-guard`.
- → No-gos

## Q8: Do both `design.md` template copies change?
- Answer (adopted, 2026-12-19): yes, kept identical.
- → DEC-8

## Q9: The byte caps
- Answer (owner, decision 15): replaced by one cap for the new skill, which the planner proposes:
  8,192 bytes of body plus references, adopted by the lead for the owner, 2026-12-19.
- → DEC-7

## Round 2 (open, for the owner)

## Q10: Is the trace check split off to keep this EPIC MEDIUM?
- Asked because: a new skill plus a new check with its profile wiring, two PLAN cells and two lens
  regions is LARGE. The lead asked for a plain call.
- Options: (a) split `check_invariants.py`, its `make` target, its profile rows and its "Checked
  by" cell into a SMALL EPIC `invariant-trace` that starts after this one is archived; the lead
  creates its change folder; (b) keep one EPIC, re-sized to LARGE, with `plan-attacker` and
  `gate-runner` at planning; (c) split the lens regions off instead (they are small, so this EPIC
  stays LARGE).
- Recommendation: (a). The check is a separate capability, and this EPIC already fills the Home
  cell it reads.
- Answer: open. Shaped as (a), DEC-11.

## Test-scenario interview (adopted by the lead for the owner, 2026-12-19)

| # | Scenario | Proof |
|---|---|---|
| S1 | Spike: a postcondition on an abstract port method fails a test when the fake breaks it, with no decorator on the fake | spike report |
| S2 | Spike: a postcondition on an async service function fails on `await` when broken | spike report |
| S3 | Spike: the production switch turns checks off; the test run keeps them on | spike report |
| S4 | Spike: a contracted port and service pass the strict type check that `strict-typing` sets | spike report |
| S5 | Sample project: removing a contract decorator fails the integrity guard without a decision id and passes with one | pytest on a fixture |
| S6 | A scaffolded Standard skeleton with icontract pinned passes `make check-all` | pytest on the scaffold |
| S7 | The skill fires on "add a precondition and a postcondition for INV-3 on the order repository port"; `cosmic-python` fires on its near miss, and `contract-practice` on a contract-clause near miss | trigger probes; one paid run |
| S8 | A `design` lens run on a sample stage reports a misplaced contract (a validator for an invariant that spans two aggregates) | Gherkin; one paid run |
| S9 | A `correctness` lens run reports a property a plausible wrong implementation passes | Gherkin |
| S10 | A new entry's "Checked by" cell that names no real checker fails the catalogue cross-check | pytest |

Moved to `invariant-trace` with the check: the script's exit codes, the comment-only trace and the
reused-id case.

## Invariants interview (adopted by the lead for the owner, 2026-12-19)

| Id | Invariant | Holds | Breaks |
|---|---|---|---|
| INV-1 | The prose of `cosmic-python` and of `epic-planning` (body plus references) is not larger than at 4.4.0 | 24,550 and 24,573 bytes or less | a Related pointer added without a deletion |
| INV-2 | Every catalogue entry of both owners has a "Checked by" cell the cross-check accepts, and no id is defined by both | the four new ids only in the skill | `BP-COMMAND-QUERY` defined in both files |
| INV-3 | Every invariant row in the two `design.md` template copies and in `invariants.md` carries the Kind and Home cells; the two copies stay identical | `diff` of the copies is empty | the repo copy keeps five columns |
| INV-4 | The new skill's body plus references is at most 8,192 bytes | `prose_budget` reports 8,192 or less | the per-layer table moved back into the body |

## Risk interview (adopted by the lead for the owner, 2026-12-19)

| Id | What could go wrong | Likelihood | Impact | Response |
|---|---|---|---|---|
| RISK-1 | icontract does not behave as illustrated on abstract methods, inheritance or async | Medium | High | Mitigate: the spike first; its kill criterion re-shapes the EPIC (DEC-2) |
| RISK-2 | icontract has a small maintainer base and could stall | Medium | Medium | Accept: contracts are plain decorators; pinned |
| RISK-3 | icontract-hypothesis lags the pinned Hypothesis (6.170.15) | Medium | Low | Mitigate: the spike checks it; left out if broken (DEC-6) |
| RISK-4 | Contract checks slow the narrow check | Low | Medium | Mitigate: the spike measures the overhead; rule 3 marks slow conditions |
| RISK-5 | Strict mypy reports noise on contract lambdas or decorated abstract methods | Medium | Medium | Mitigate: spike scenario S4 |
| RISK-6 | Agents add contracts for confidence, ceremony on every edit | Medium | Medium | Mitigate: rule 8 of the skill, applied by the `design` lens |
| RISK-7 | The skill does not fire when a task names an invariant, so builders never read it | Medium | High | Mitigate: the builder brief names it (DEC-3); the paid trigger run (S7) |
| RISK-8 | No redundant text is left to delete in `cosmic-python` or `invariants.md`, so the offsets cut a rule | Medium | Medium | Mitigate: the PLAN names each deleted passage; a rule is never moved to an asset to make room |
| RISK-9 | Other EPICs edit `pyproject.toml.tmpl` and `meaningfy-code-review` | High | Low | Mitigate: `Starts after: integrity-guard archived`; the second to land rebases |
