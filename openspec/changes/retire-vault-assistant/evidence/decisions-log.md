# Decisions log: retire-vault-assistant

## Shaping and planning

2026-12-29 · seeds · issues 688, 830, 831, 832 with comments, and the owner's decisions of 2026-12-25 and 2026-12-29, archived under `inputs/seeds/` · `epic-planning`, step 3
2026-12-29 · survey · 77 files outside the bundle name a vault skill or the bundle; each place of the assessment on issue 688 checked on develop at `6784e568` (`inputs/survey.md`) · the task of the shaping session
2026-12-29 · DEC-1 · two EPICs: this one closes before vaultsmith 0.2.0, `remove-vault-assistant` deletes after it · the coordinator: the release has no date, the wait must cost nothing, two EPICs allowed
2026-12-29 · DEC-1 to DEC-8 · decided by the planner's recommendation, none asked of the owner · the task: decide by recommendation, bring only a scope change or something irreversible
2026-12-29 · question rounds · none sent, of the two that SMALL allows · nothing here is a scope change or irreversible
2026-12-29 · roadmap · `retire-vault-assistant` listed under `other-open`; `remove-vault-assistant` added as a deferred row, not shaped · an open change must be listed; DEC-1
2026-12-29 · EPIC readiness check · pass: kind, success measure with inputs, baseline and what must not be used, a demo the owner can see, no-gos, every key decision decided · `epic-planning`, step 5
2026-12-29 · PLAN · not derived · the task: the plan is a session of its own
2026-12-29 · shaping · the lead accepts the EPIC with DEC-1 to DEC-8 and keeps the id · the task of the planning session
2026-12-29 · PLAN · derived: `design.md`, `tasks.md` and `features/retire-vault-assistant.feature`; three stages, ten tasks, no spec delta · `epic-planning`, step 6; `lean-skill-standard` already holds the fallback scenario
2026-12-29 · vaultsmith facts · five facts from the vaultsmith lead, through the coordinator, recorded in `inputs/vaultsmith-facts.md` with what is done here and what goes to the removal · the coordinator's two messages; they arrived before gate run 1
2026-12-29 · plan attack · by the agent `plan-attacker` on Opus, 17 findings, all taken into the PLAN: the rename of the orchestration reference fails `orchestration_coverage`; the sentence passes the prose budget in `rulebook` and `epic-planning`; the checks could not see uncommitted work, used a broken pattern and unset names; the builder cannot commit the dry run; the sentence inside the Related paragraph corrupts the catalogue map; SMALL has a review pass · `epic-planning`, step 7; the task asks for Opus (P-0006 says inline at SMALL)
2026-12-29 · DEC-4 · re-shaped: the sentence tests a vault skill an agent lists, names the marketplace the plugin needs, and is written in five skills, not six · four vault skills are only typed, so a test on one offers a second copy to a person with the bundle; fact 3; `epic-planning` gets no sentence (DEC-5)
2026-12-29 · DEC-5 · re-shaped: no rename of `skills/skill-orchestration/references/vault-assistant.md`; no bracket on what `vault-conventions` owns; `epic-planning` names the `work-shape` note without a vault skill · the attack (a check ties the file to the bundle's name); facts 1, 2 and 4
2026-12-29 · DEC-3 · re-shaped: the entry's `summary` names the marketplace the plugin needs; `used_by` drops `epic-planning` · fact 3; DEC-5
2026-12-29 · success measure, appetite, outline, What Changes · follow the three re-shaped decisions: 5 of 5 skills carry the sentence; the generated pages are those the trial showed · DEC-3, DEC-4, DEC-5
2026-12-29 · byte budget · the change folder passes the SMALL budget of 14336 bytes (P-0018) · `proposal.md` alone is larger; `design.md` holds the table of sentences and the check commands, so that the builder writes no sentence of its own
2026-12-29 · clarity gate · run 1 by the agent `gate-runner` on Opus: 8.7/10, fail, five gaps; the PLAN revised; gap check inline: 5 of 5 closed, pass (`evidence/clarity-gate.md`) · `epic-planning`, step 8; the task asks for Opus
2026-12-29 · INV-1, INV-2, INV-3 · reworded against `inputs/qa.md`: INV-1 measured per stage branch; INV-2 holds the announcement true until the removal; INV-3 also allows the nine skill names, that the plugin is private, and the marketplace it needs · gate gaps G4 and G5; fact 3
2026-12-29 · closing round · answered, by the planner's recommendation as the task asks, none sent to the owner: (1) no gate gap is open; (2) RISK-1, RISK-5, RISK-7 and RISK-8 accepted, RISK-2, RISK-3 and RISK-4 mitigated, RISK-6 cut, as `design.md` says; (3) the merge policy is the repository's; (4) no external library is chosen. Decided with it: three stages for the five steps of the outline (D-1); the dependency row the generator adds to the page of `meaningfy-sales` is generated output, not an edit of a sales page (D-2); `rulebook` gets a recorded exception of about 330 bytes to the prose budget, not a trim (D-3); the lead runs the dry run (D-7) · `epic-planning`, step 8
2026-12-29 · owner · the plan is approved · "Yes, merge and build"
2026-12-29 · owner · the public announcement of the removal may be made in this project; it belongs to stage 3 · "Yes, announce it in this project"

## Delivery decisions

2026-12-29 · D-8 · stage 1 merges under `merge-on: local-gates`, `ci-lanes: partial`, by `merge-ready.sh local-gates` and `gh pr merge --admin`, without waiting for CI · P-0009, P-0010 and the owner's "Yes, merge and build" · undo: revert the merge commit
2026-12-29 · D-9 · stage 1 runs one builder on Sonnet and one review pass (correctness and design) on Opus, with no separate checker · `design.md`, *Context*: the delivery at SMALL · undo: brief a verifier on the merged stage
2026-12-29 · D-10 · the full gates and the review pass run at the same time on one commit; the lead, not the reviewer, reads the gate verdict before the merge · the owner's task: independent slow parts side by side, no check skipped · undo: run the review after the gates
2026-12-29 · D-11 · stage 1 review: no Critical; one Warning rejected under the floor: the hand-written intro of `docs/modules/ROOT/pages/development/external-dependencies.adoc` (lines 8-12) says the register holds third-party plugins, and `vaultsmith` is a Meaningfy plugin from another repository. It is kept here and not in a follow-up issue, by the owner's rule of no unrequested issues · the floor of `epic-delivery` · undo: reword that sentence in stage 2 or 3
2026-12-29 · D-12 · the first gate run was stopped before its verdict, so that D-11 and the hand-over note are in the commit the gates run on · the merge gate asks for the gates on the head commit · undo: none needed
