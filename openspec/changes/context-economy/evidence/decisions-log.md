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
