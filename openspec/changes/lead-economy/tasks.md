> Derives from: EPIC `lead-economy` ([`proposal.md`](proposal.md)); design in [`design.md`](design.md).

One stage, one PR into `develop`. Test-first: 1.1 is red before 1.2 to 1.7, which then run as
parallel builders on disjoint files. Each task changes at most `task_max_files` files.

## 1. Lead economy

- [ ] 1.1 `tests/test_lead_economy_text.py` (`design.md#invariants`): the four T-1 tests. **Accept:** all four fail on `develop` for the stated reason.
- [ ] 1.2 `session-thresholds.json` and `role-inventory.json` (`design.md#d-2-data-dec-2-dec-3`). **Accept:** values as D-2; `planner` stays `opus`.
- [ ] 1.3 `model: sonnet` in `agents/team-lead.md`, `agents/system-architect.md`, `agents/conceptual-modeller.md` (`design.md#d-2-data-dec-2-dec-3`). **Accept:** `model:` is the only line changed.
- [ ] 1.4 `model: sonnet` in `agents/devops-engineer.md`, `agents/lawyer.md`, `agents/release-manager.md` (`design.md#d-2-data-dec-2-dec-3`). **Accept:** as 1.3.
- [ ] 1.5 `model: sonnet` in `agents/technical-writer.md` (`design.md#d-2-data-dec-2-dec-3`). **Accept:** as 1.3; with 1.2 to 1.4, `make lint` reports no `agent_model_matrix` error.
- [ ] 1.6 guardrails §5 bullet (`design.md#d-1-the-rule-in-guardrails-5-dec-1-dec-4`). **Accept:** the bullet as D-1; `make lint` line caps hold.
- [ ] 1.7 `epic-delivery/SKILL.md` *The team*, `references/team-and-briefs.md`, `assets/templates/handover.md` (`design.md#d-1-the-rule-in-guardrails-5-dec-1-dec-4`, `design.md#d-3-hand-over-prompt-dec-5`). **Accept:** all four T-1 tests pass.
- [ ] 1.8 Lead: CHANGELOG line, `make bundles`, `make skill-inventory`, `make validate`, one review pass, PR, merge on local gates per P-0009 (`design.md#d-4-deltas-sibling-gherkin`). **Accept:** all green; PR merged.

## 2. Close

- [ ] 2.1 Acceptance and docs owed in `evidence/`; sync the deltas; archive (`design.md#d-4-deltas-sibling-gherkin`). **Accept:** `openspec validate --strict` green; change under `archive/`.
- [ ] 2.2 Todo for the next assessment session (DEC-6, `proposal.md#key-decisions`): rerun the retro's Langfuse query (main-thread share of cost, median main-thread context) and the `session-retrospective` digest on the next two delivered EPICs, against $130 of $174 and 131k. Why: the levers' effect shows only after delivery.
