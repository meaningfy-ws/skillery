# Decisions log: own-code-shipped-scripts

## Shaping and planning

2026-12-25 · round 1 · sent with seven questions; a notice of the run told the planner to decide it, and the planner waited · the task forbids shaping on assumed answers
2026-12-25 · DEC-1 to DEC-4 · decided as recommended · the owner answered round 1 "Accept all as recommended (Recommended)"
2026-12-25 · DEC-5 · scope and order written from the assumptions of round 1 · the owner let the listed assumptions stand
2026-12-25 · DEC-6 · four points that wait on earlier EPICs written as assumptions, to be measured again when the PLAN is derived · the coordinator's instruction with the answer
2026-12-25 · DEC-2 · 7 ports, the template's `ConfigResolverABC` left out · assumed, not asked: its implementations are written in scaffolded projects
2026-12-25 · question rounds · closed after one of the four that LARGE allows · round 1 left nothing for the owner to decide
2026-12-25 · EPIC readiness check · pass: kind, success measure with inputs, baseline and what must not be used, a demo the owner can see, no-gos, every key decision decided · `epic-planning`, step 5
2026-12-25 · PLAN · not derived · rule P-0017: derived once `own-code-repository-tools` is archived
2026-12-25 · PLAN · derived now, before `own-code-repository-tools` is archived, a departure from rule P-0017; delivery still starts only after that archive · owner decision, verbatim: "Start shaping them in parallel"; the coordinator's reading: derive the three PLANs now, in parallel, beside the PLAN of `own-code-gate`
2026-12-25 · DEC-6 · its four points and four more stay assumptions A-1 to A-8 of `design.md`, each with what falsifies it; task 1.1 confirms them at the start of delivery · the earlier EPICs are not delivered
2026-12-25 · DEC-3 · its assumption is false: the scaffold's `tests/mutate_changed.py` does not run on this layout; D-2 runs the tool under it, `fermut`, directly on a script · tried on `decide_action.py`, `evidence/baseline.md`; the decision itself stands
2026-12-25 · D-7 · `project-setup`'s 21 scripts other than the guard are three pull requests, smaller than DEC-4's one per skill; each stage is a pins pull request and a cleaning one, as DEC-3 asks, so up to 46 pull requests against DEC-4's "about 20" · 21 scripts in one review defeat DEC-4's reason
2026-12-25 · D-8 · a new feature file is written for this EPIC; the no-go on feature files is read as covering the existing ones · the planning method asks for the scenarios before the gate
2026-12-25 · spec deltas · none, written inline, `skip_specs: true` kept · the EPIC modifies no capability, so there is nothing for a subagent to write
2026-12-25 · attack · by `plan-attacker`, twelve counterexamples, each folded into the PLAN · `evidence/clarity-gate.md`
2026-12-25 · gate · run 1 by `gate-runner` 8.5/10, fail; gap check inline, 10 of 10 gaps closed, pass · `evidence/clarity-gate.md`
2026-12-25 · closing round · written to `inputs/closing-round.md`, eleven questions, not answered · the planner is a worker and cannot ask the owner
2026-12-25 · budget · proposal, design and tasks are about 45 KB, over the 32 KB recommended at LARGE · 25 stages for 63 files in 23 pull requests, and the assumptions table the owner asked for; the two recurring task forms are written once
2026-12-25 · siblings · `own-code-architecture` pushed a PLAN (its rows C-10 to C-25 name skill folders; no file of this PLAN is under them as a new path); the other two had pushed only proposals · read at the fetch before the gate
2026-12-25 · PLAN · held until `own-code-repository-tools` is archived, and derived again then; the closing round is not answered; the proposal is not re-shaped now · owner decision: it is two EPICs away, rests on eight assumptions about EPICs not yet built, and the lead's cross-check found six clashes with the earlier PLANs
2026-12-25 · parked form · `design.md`, `tasks.md` and `tests/features/own-code-shipped-scripts.feature` removed; commit 3155e8be holds them, gated at 8.5 then 10 of 10 gaps closed · the next planner reads them there; the feature file named tasks and tests that no longer exist
2026-12-25 · inputs · kept for the next derivation: `inputs/closing-round.md` (unanswered) and `inputs/held-plan-findings.md` (what corrected the shape, the counts, the six cross-check rows) · the cross-check report is a file outside the repository
2026-12-25 · impact · not run per task · the index was stale and D-3 keeps every imported name; task 1.1 runs it on the names shipped scripts import from each other
