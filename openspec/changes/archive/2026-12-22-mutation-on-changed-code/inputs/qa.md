# Q&A record: mutation-on-changed-code

**Secondary, never groomed or deleted.** `proposal.md` is the primary truth; this file records how
it was shaped. Shaped on 2026-12-19 by a planner subagent that could not ask the owner: the owner's
decisions below come from the shared brief of the initiative (owner, in conversation, 2026-12-19);
every other answer was drafted from the seed (`seeds/handover.md`) and settled in *Round 2*, at
the end of this file.

## Inputs read

- `seeds/handover.md`: the section *Mutation on changed code (WP 4)*, gap G4, the WP 4 and WP 9
  rows, the tier table, *What not to add*, the risks table.
- The initiative's shared brief: the nine EPICs, the owner's decisions 1 to 9, the economy rules,
  the shared-file owners, the common no-gos.
- The files this EPIC changes, read in the worktree:
  `skills/test-suite-care/references/measuring.md` (*Mutation (W-8)*), `references/waste.md` (W-8);
  `skills/test-strategy/references/software.md` (line 44, the accepted `ADQ` row),
  `references/inventory.md`; `openspec/specs/test-strategy/spec.md` (lines 179 to 188 require that
  row to stay `accepted`); `tests/test_test_strategy.py` (every cited `CHK-` id must be defined in
  `inventory.md`); `skills/epic-delivery/references/team-and-briefs.md` (*Adversarial tester*),
  `references/stage-loop.md` (Prepare: tester condition, riskiest task; the floor; the check
  ledger); `skills/project-setup/assets/templates/root/Makefile.tmpl` (`BASE`, `test-changed`,
  `CHECKS`), `pyproject.toml.tmpl` (test group).
- Repository rules `docs/rules/` P-0003, P-0004, P-0010, P-0013.

Seed references checked: all four owner files exist at the paths the seed names (relative to
`skills/`). The seed did not mention two facts found here: the living spec of `test-strategy`
pins the mutation row as `accepted`, and a new check needs a `CHK-` row in `inventory.md`.

## Owner decisions (from the shared brief)

## Q: Is mutation testing reopened, and in which form?
- Asked because: `test-strategy` records the dropped weekly runs as an accepted gap (seed, *Decisions for the owner*).
- Answer: reopened in the seed's form: changed code, run by the tester, read by the lead, Critical tier only, never in a gate (brief, decision 5).
- → DEC-1

## Q: Where do the new rules go, given the economy rules?
- Asked because: the seed names `test-strategy` (core) and two `SKILL.md` bodies are near their budget.
- Answer: core stays as it is; only the mutation gap row of `test-strategy` changes (decision 2). No addition to the body of `epic-delivery/SKILL.md` or `cosmic-python/SKILL.md` (economy rule 1). The check ledger stays in `epic-delivery`; a row cites the new skill in one line (decision 8).
- → DEC-3, DEC-9

## Q: Which tiers exist, and which one runs mutation?
- Asked because: the tier decides who gets the practice.
- Answer: Script, Standard (default), Critical, as the seed's table; mutation "Enforced, by the tester" in Critical, symbolic run "Advisory" in Critical (decision 3).
- → DEC-1, DEC-7

## Q: What counts as the recorded failure case?
- Asked because: the repository's failure-first rule.
- Answer: the seed's gap table; this EPIC cites G4 (decision 7).
- → Parents line

## Q: Which tool, and when is it chosen?
- Asked because: the seed names three candidates.
- Answer: a three-way spike (mutmut 3, fermut, irradiate) is the first piece of work inside this EPIC; the proposal picks no tool (the lead's assignment).
- → DEC-2

## Drafted interviews (confirmed in round 2)

### Scenarios the EPIC must prove (draft, from the WP 4 "Done when" cell)

1. A Critical-tier sample stage with one assertion-free test: the tester's report lists the
   survivor on the changed line it should have caught.
2. A survivor the tester kills: the row names the new test.
3. An equivalent mutant: the row says equivalent and gives a reason; a row without a reason is
   incomplete and the lead returns the report.
4. A Standard-tier stage meeting the tester condition: the tester runs, mutation does not, and the
   PR's tester line says why.
5. A survivor on an unchanged line is not reported.
6. `make check-all` and the CI templates never run the mutation, CrossHair or beartype step, in
   any tier.
7. `make mutate-changed` with no changed module prints nothing and exits 0.
8. A red baseline (the layer's tests fail before mutating) stops the run with one line and no
   survivor rows.
9. CrossHair finds a counterexample on a contracted pure domain function: the tester writes a
   test from it; the step never blocks.
10. CrossHair or beartype fails to run: the tester reports it in one line, and the stage goes on.
11. Timing: on the sample's domain layer, the run stays near the minute `measuring.md` reports.

### Invariants (draft, each checkable by a property or a script)

| Id | Fact that must stay true | Holds | Breaks |
|---|---|---|---|
| INV-1 | `CHECKS`, the CI templates and every gate target hold no mutation, CrossHair or beartype step | Critical skeleton: `CHECKS` as rendered, `mutate-changed` callable by hand | `CHECKS += mutate-changed` in any tier |
| INV-2 | Every survivor row's `file:line` lies on a line the diff `BASE...HEAD` adds or changes | A survivor on line 12 of `domain/order.py`, changed in the stage | A survivor on an untouched function of the same module |
| INV-3 | Every survivor row ends in exactly one of: killed (a test name), equivalent (a non-empty reason), open (a finding for the lead) | `equivalent: message text only, rule 9` | `equivalent:` with nothing after it |
| INV-4 | The mutation and symbolic steps run only when the project's tier is Critical | Standard project: tester line `mutation: no, tier standard` | A Standard project's tester report with survivor rows |
| INV-5 | A mutation run leaves the repository's working tree as it found it | `git status --porcelain` empty after the run | A mutant left in a source file after an interrupted run |

### Risks (draft)

| Id | Risk | Likely | Bad | Response |
|---|---|---|---|---|
| RISK-1 | None of the three tools meets the spike's criteria | medium | medium | Mitigate: fall back to mutmut 3 per changed module; if it fails too, re-shape |
| RISK-2 | A run on a large changed module takes many minutes and stalls the stage | medium | medium | Mitigate: changed modules only, the layer's tests first, a time cap the spike sets |
| RISK-3 | Equivalent mutants flood the report | medium | low | Mitigate: one reason per row; the lead decides under the floor |
| RISK-4 | The tool mutates files in place and an interrupted run leaves a mutant in the source | low | high | Mitigate: INV-5; the run works in a copy or restores, the spike checks it |
| RISK-5 | CrossHair (alpha) times out or reports false counterexamples | medium | low | Accept: advisory, never blocks |
| RISK-6 | Few Critical-tier projects exist, so the practice is untested in the field | high | low | Mitigate: the sample skeleton stage proves it; accept the rest |
| RISK-7 | Other EPICs grow the tester brief at the same time (`test-setup-lanes`, `contracts-in-code`) | high | low | Mitigate: the second to land rebases; a line budget for this EPIC's addition |

## Round 1 (sent to the owner through the lead; answered in round 2 below)

Each question had options and a recommendation.

1. **Appetite of the run.** Mutation in a Critical project runs (a) from LARGE up, in the tester's
   run after the riskiest task, as the seed says; (b) in every tester run from MEDIUM up.
   Recommended: (a); MEDIUM Critical EPICs get it by a `D-n`. → DEC-4
2. **The policy row.** The `ADQ` row of `software.md` (a) becomes a check row with a new `CHK-` id,
   which also needs one row in `inventory.md` and a delta to the `test-strategy` living spec (both
   required by `tests/test_test_strategy.py` and the spec); (b) stays `accepted` with a new
   reason ("off below the Critical tier") and no `CHK-` id. Recommended: (a); it is one check and
   the test forces the inventory row. → DEC-9
3. **Where CrossHair and beartype are pinned.** (a) the test group of `pyproject.toml.tmpl` in every
   tier, as the seed says; (b) only in the Critical tier, if `assurance-profile` renders dependencies
   by tier; (c) not pinned, run with `uv run --with <pin>` from a pin in `Makefile.tmpl`.
   Recommended: (a) for the mutation tool, (c) for CrossHair and beartype, so a Standard project
   installs no alpha tool. → DEC-10
4. **The spike's fallback.** If no tool meets every criterion: (a) pin mutmut 3 per changed module,
   the seed's default; (b) stop and re-shape. Recommended: (a) when it meets the safety and timing
   criteria, else (b). → DEC-2
5. **Timing measure.** "Near the minute" becomes (a) at most 2 minutes wall-clock on the sample's
   domain layer; (b) at most the spike's measured time plus 50 %. Recommended: (a). → success
   measure SM-2
6. **Scenario and invariant drafts above.** Confirm, cut or add. Recommended: confirm all eleven
   scenarios and the five invariants.
7. **Risks above.** Accept RISK-5 and RISK-6 as written; mitigate the rest. Recommended: yes.

## Round 2 (owner, 2026-12-19, through the lead; brief decisions 10 to 16)

## Q: Round 1, question 2: the policy row
- Answer: option (b), owner decision 12. The row stays `accepted` with a new reason naming the tester's run on changed code in the Critical tier, and no check id; no `inventory.md` row, no delta to the `test-strategy` living spec. The new reason keeps "weekly mutation runs dropped", so the living spec's scenario still holds.
- → DEC-9 (rewritten)

## Q: Round 1, questions 1, 3, 4, 5, 6 and 7
- Answer: adopted by the lead for the owner, 2026-12-19, as recommended (decision 15): from LARGE up after the riskiest task, MEDIUM only by a `D-n`; the mutation tool in the test group, CrossHair and beartype pinned in `Makefile.tmpl` and run with `uv run --with`; the mutmut 3 fallback; at most 2 minutes wall-clock; the eleven scenarios, five invariants and seven risks confirmed, RISK-5 and RISK-6 accepted.
- → DEC-4, DEC-10, DEC-2, SM-2

## Q: Where does the tier registry put a check with no make target?
- Asked because: the clash with `conformance-and-drift`'s profile check found in round 1.
- Answer: settled in `assurance-profile` D-10, point 2; cited, not restated.
- → DEC-1

## Q: Which suppression marker does `integrity-guard` count for mutation?
- Answer: the marker of the tool this EPIC's spike pins; the spike reports it (decision 16).
- → DEC-2

## Q: Where may this EPIC's prose go?
- Answer: no net prose growth in `project-setup` (decision 10); what a script can carry goes into the target or a script (decision 11); the reading rules stay in `measuring.md`, which has room.
- → DEC-11

## Q: How is the EPIC proven?
- Answer: pytest on a sample fixture (decision 13). The tester's report format is a behaviour change of an agent brief that decision 13's list does not name, so one paid scenario run is planned as a task marked "show the owner before starting"; the owner keeps or cuts it.
- → DEC-12

## Q: Does this EPIC leave any core text inaccurate (decision 12)?
- Answer: no. The only core edit is the reason cell of the mutation row; CHK-17 and CHK-153 stay accurate, since the tester condition is unchanged.
