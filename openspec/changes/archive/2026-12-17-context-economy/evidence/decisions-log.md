# Decisions log: context-economy

## Shaping and planning

2026-12-14 · owner · Compact window 250000 → 100000; session model `sonnet` · applied by the owner.
2026-12-14 · owner · Global `CLAUDE.md` 1,749 → 362 words, with commit and spine rules in a path-scoped rule (loads on touching an `openspec/` file). First call 56,291 → 53,062 tokens (−5.7 %) · applied by the owner.
2026-12-14 · owner · Connectors off in the project-local settings: first call 53,062 → 47,017 tokens (−6,045, −11.4 %) · applied by the owner.
2026-12-14 · owner · `omitClaudeMd` on a scratch plugin subagent: first call 9,506 → 3,651 tokens (−5,855), one run each · applied by the owner.
2026-12-15 · scope · The `omitClaudeMd` question per agent moved to the EPIC `agent-contract`; the measurements became `scenario-runner`'s first baseline · roadmap order.
2026-12-16 · migration · Rewritten to the lean shape (`lean-shaping-planning` D-9): Why, Appetite, Open, No-gos, then the evidence as a pointer list; the owner's applied settings moved here · the skeletons of `plan-shapes.md`.
2026-12-16 · parked · Merged into `scenario-runner` (its DEC-21 to DEC-29, by recommendation, to validate): the 47,017-token first call is its reference (its DEC-12; the spike read `start_tokens` 21,054 in a scratch home, its `evidence/spike.md`); the evidence files, `token_anatomy.py`, `specs/`, the re-measure due about 2026-12-21 and the lever choice stay here · the owner asked for one main EPIC for the measurement group.
2026-12-16 · correction · The `omitClaudeMd` question did not finish in `agent-contract` (archived 2026-12-15): it shipped the key and its lint only; its verification (task 4.1) was blocked by the spend freeze (X-12) and the adoption on the four read-only agents skipped (its D-19). The verification is a model run under approval and stays here as a todo, not in `scenario-runner` (an agent change; R-0022) · found while merging.
2026-12-16 · parked form · The todos file the portfolio review added (`tasks.md`, at `1ab93eaf`) became the list under Open in `proposal.md`, since a parked change keeps no `tasks.md` · the parked-EPIC form of `plan-shapes.md`.
2026-12-17 · resumed · Unparked as the one EPIC for the start-up load; the parked banner ("Merged into `scenario-runner` … resumes when the owner chooses a lever or says yes to the `omitClaudeMd` verification") and the Open list (T-1 to T-4) left `proposal.md` · owner request, `inputs/seeds/owner-request-2026-12-17.md`.
2026-12-17 · T-1 · Re-measured from transcripts, no spend: `evidence/token-anatomy-2026-12-17.md` · the owner's order, T-1 first.
2026-12-17 · DEC-1 · `core-lean` folded in, its roadmap row removed · owner request.
2026-12-17 · T-2 → DEC-3, DEC-4, DEC-5 · Levers chosen in the one question round · `inputs/qa.md`.
2026-12-17 · DEC-5 · 44 listed skills, not the 50 of the question: the 6 procedures are never listed · the planner's correction, from `tools/repo_lint/checks/listing.py` (hidden skills are not listed).
2026-12-17 · T-3 → DEC-8 · Out; no yes to the spend · owner's scope rule.
2026-12-17 · T-4 · The path-scoped rule question is not needed by any lever chosen; the compact-window question is not a start-up cost; both are left unproven and out of this EPIC · YAGNI.
2026-12-17 · attack · Inline (MEDIUM): "before" pinned to `5d3bd8a1`, equal-length probe folders, M-3 by day · a merge-base would hold the cut after stages 1 to 3 merge.
2026-12-17 · closing round · answered: no gate gaps (9.2); scenario sign-off skipped (R-0033); RISK-1 accepted by the owner's lever choice, RISK-2 to RISK-5 accepted by recommendation (R-0027), shown at the close; merge policy is the repository's; no external library · the owner asked for one question round only.

## Delivery decisions

2026-12-17 D-1 applied: key set in the bot settings, backup settings.json.bak-20261217-ce; M-3 counts bot sessions whose first call is on 2026-12-18 or later; undo: copy the backup back.

2026-12-17 D-7 (stage 3): D-4's premise (43 of 44 edited skills have a near-miss probe) is wrong: 30 of 44 do at `5d3bd8a1` (list in `start-up-probe-2026-12-17.md`). Took the PLAN's scope: only `vault-planning`'s probe (3.9) added; the other 13 near-misses are not added (YAGNI, tasks.md names none), though `AGENTS.md` *Proven triggers* asks one per description change. Owner decides; undo: add 13 `near_miss_of` probes in a direct PR. Review of stage 3 (one `code-reviewer` pass, correctness + design): no Critical. Under the floor, not fixed (the cut is the point; restore any in a direct PR, RISK-1): `epic-delivery` lost triggers "how many reviewers" and "can I work around this library" (probes at lines 44, 84, 111, 117); `vault-capture` lost "call notes" and "file these notes"; `rule-learner` lost "from now on" and "prefer" (probes 244, 299); `sales-conversations` lost "Drafts only, never sent"; `cosmic-python` no longer says it covers what each layer's tests check; `code-reviewer` agent no longer names the group correctness+design; `adversarial-reader` agent lost its artefacts (offer, contract, post); notes: `gate-runner`, `plan-attacker` and `verifier` lost their appetite conditions, `proposal-writing`, `semantic-consulting-coach`, `conceptual-modelling`, `meaningfy-code-review` and `vault-resume` lost secondary wording. `rule-learner` keeps "in any session" because `tests/test_rulebook.py` requires it.
Also: 3.9's new probe is `expect: vault-planning`, `near_miss_of: vault-daily`, following the file's convention.

2026-12-17 D-8 (close): the owner accepted the M-1 miss (−1,783 against −2,000) and the M-2 miss (0 against −6,000) as measured, with no further lever, and restored no cut floor-list trigger (the list under D-7 stays as the record); the developer's `accept` for those two items is given. Undo: a direct PR restoring a description or another lever.

2026-12-17 follow-up, M-3 open: n = 0 today (the first counting day is 2026-12-18), so M-3 is provisional and does not block the close. After 2026-12-18, re-run `python3 -I evidence/token_anatomy.py 2026-12-17 rows.json` (in the archived change's `evidence/`), record the median and n, and judge the connectors key (M-2's probe showed no effect) against bot sessions; provisional while n is under 10. Owner: the developer.
