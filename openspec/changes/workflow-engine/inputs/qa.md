# Q&A record: workflow-engine

**Secondary input, never groomed or deleted.** Rounds are capped at four (appetite LARGE, proposed).
Q-1, Q-2 and Q-4 carry `agent-runtime`'s Q-28, Q-29 and Q-31, which moved here unanswered.

## Round 1 (2026-12-11)

## Q-1: The opt-out of strict mode (was `agent-runtime` Q-28)
- Asked because: strict becomes the default; a repository without the spine, and the person, need a
  way out, and the model must not take it.
- Options: (a) a repository's own workflow file names `"mode": "loose"`, or the person runs a session
  command; the refusal text no longer names it; the model may not write the file. (b) no opt-out,
  only logged per-gate deviations. (c) loose by the person's command only.
- Recommendation: (a).
- Answer: (a) (owner, 2026-12-11).
- → DEC-3

## Q-2: Release (was `agent-runtime` Q-29)
- Asked because: strict by default and removing the display change behaviour.
- Options: (a) MAJOR 4.0.0 with a CHANGELOG naming the change and the opt-out; (b) a MINOR that warns
  first, strict in a later MINOR.
- Recommendation: (a). The owner is the only installer.
- Answer: (a), MAJOR 4.0.0 when this EPIC ships; `agent-runtime` then needs no MAJOR of its own
  (owner, 2026-12-11, `agent-runtime` round 4).
- → DEC-5

## Q-3: Appetite and cut rule
- Asked because: as a stand-alone EPIC the work is reworking one system, not cutting across the
  method.
- Options: (a) LARGE, the hardening limited to confirmed gaps, more than six goes back as a logged
  re-shape; (b) VERY LARGE, no cut; (c) MEDIUM: gates and strict default only, the report and the
  other ten workflows as follow-ups.
- Recommendation: (a).
- Answer: (a), LARGE with the cut rule (owner, 2026-12-11).
- → Appetite, DEC-10

## Q-4: The progress report (was `agent-runtime` Q-31)
- Asked because: a hook probably cannot draw into an Orca reply.
- Options: (a) trigger on a phase change, a gate result, a stage end; the engine hands the data to the
  model, which renders the card or line; (b) also on drift warnings.
- Recommendation: (a), and accept the report is advisory.
- Answer: (a) as asked: a progress card after a phase transition, a gate result or a stage end;
  inline HTML in Orca, one text line elsewhere; the model renders it from engine data (owner,
  2026-12-11, `agent-runtime` round 4).
- → DEC-2

## Q-5: Gates check results (new, from the seed conversation)
- Asked because: several gates pass on a typed command, not its result; a check the engine runs can
  be slow (`make validate`) or need the network (`gh api`).
- Options: (a) the engine runs the check at the transition and caches the result per commit; a slow
  check may instead read a saved result file written by the check itself, never by the model;
  (b) the engine runs every check live, every time; (c) keep command-matching, add result checks only
  to the gates that guard a commit, a merge, a publish or an archive.
- Recommendation: (a), applied first to the gates that guard commit, merge, publish and archive.
- Answer: (a) (owner, 2026-12-11).
- → DEC-7

## Q-6: One writer of state and human gates (new)
- Asked because: today the state is derived from events and files (a strength the comparison
  notes); a human gate must not be passable by the model.
- Options: (a) keep derived state; transitions are requested and checked by the engine; a human gate
  clears only on the person's own prompt (read by a UserPromptSubmit hook); (b) an explicit state file
  written only by the engine.
- Recommendation: (a): keep what works, add the human gate.
- Answer:

## Q-7: Which workflow goes first (new)
- Asked because: one workflow proved end to end limits RISK-5.
- Options: (a) release: clear states, every check scriptable; (b) epic-delivery: the most used, the
  richest, the riskiest; (c) all eleven at once.
- Recommendation: (a), then epic-delivery.
- Answer: (c), all eleven at once (owner, 2026-12-11), against the recommendation.
- → DEC-9, RISK-5 re-written

## Q-8: Where the hardened engine runs (new, from the shaper's finding)
- Asked because: `mods/navigator/hooks.json` is `{"hooks": {}, "modules": ["./register.tsx"]}`: the
  engine is wired only as an in-app module, while command-hook mods such as `no-shell-edits` and
  `quiet-tools` fire in Orca and in subagents.
- Options: (a) keep the in-app module only; (b) command hooks over a small engine library do the
  enforcing; (c) both.
- Recommendation: (b) or (c).
- Answer: both (c): command hooks over a small engine library enforce, in CLI, desktop, Orca and
  subagents; the in-app module stays as an optional extra (owner, 2026-12-11, `agent-runtime` round 4).
- → DEC-12

Asked by the dialog in round 1: Q-1, Q-3, Q-5, Q-7. Answered in `agent-runtime` round 4: Q-2, Q-4,
Q-8. Q-6 (one writer of state and human gates) is still open.

## Round 2 (2026-12-11)

Asked: Q-6; the six proof items drafted in `proposal.md`; risks beyond RISK-1 to RISK-6.
Answer (owner, verbatim): "as you recommend".

- **Q-6:** (a): keep state derived from events and files; transitions are requested and checked by
  the engine; a human gate clears only on the person's own prompt. → DEC-8
- **Proofs:** the six items stand as drafted. → "What the EPIC must prove"
- **Risks:** none added beyond RISK-1 to RISK-6.

Shaping closed after round 2 of four.

## Round 3 (2026-12-12, raised by the attack on the PLAN)

Asked after gate run 1 (`evidence/attack-gate-run1.md`, H4, M9, M10, H9). The owner took the
recommended option each time.

- **Q-9, the spawn rule** when the in-app module stops deciding: keep the denial in the command hook,
  drop the silent model rewrite. Rejected: drop both; keep both. → DEC-13
  *Correction to the question as asked:* it described the rule as denying a model that is not
  allowed. In the code the denial is for over-spawn, and a model above the caller's is rewritten. The
  PLAN denies both cases.
- **Q-10, consent:** a command that needs consent is a guarded action, denied until the person answers
  the card. Rejected: warn only. → DEC-14
- **Q-11, work in progress:** only ship points are guarded; a feature-branch push and a draft pull
  request pass. Rejected: every push. → DEC-15
- **Q-12, engine failure before the mode is known:** deny guarded actions in a repository with
  `openspec/` or `docs/navigator/`, allow elsewhere. Rejected: always allow. → DEC-16

## Open, from sibling EPICs (2026-12-12)

Q-13 is open and not in the PLAN. Q-14 is answered and in the PLAN. Both touch design D-3.

- **Q-13, a clean exit with nothing in it** (from `evidence-scope`). D-3 says `ok` = exit 0. In
  <https://arxiv.org/html/2612.07506v1> (15.2) a tool exits 0 with an empty result on input it cannot
  parse, and the harness counted an answer. A test command that selects no test can do the same.
  Options: (a) the `run` command itself must fail when it checked nothing, and the guide says so;
  (b) the runner judges the output. Recommendation: (a), no engine change. Answer: open.
- **Q-14, the hand-over note changes the tree** (from `delivery-economy` O-1). The note is committed
  after the full gates, so the merge gate's key no longer matches and a strict repository cannot
  merge. The owner answered there on 2026-12-12: the merge gate's key leaves out
  `openspec/changes/*/handover.md`. The file is taken out of the copied index before `write-tree`, and
  out of the action's tree the same way. One key serves every gate, because `full-gates` guards both
  ship and merge. → D-3, task 2.4, and the scenario *A hand-over note after the
  check* in `workflow-definitions`.
