# Check-scope measurement (stage 6, `A-3`)

Verdict: **not measured**. Nothing was spent under `A-3` (0 of 36 runs, $0 of the $0.50 ceiling). D-43
closes tasks 6.3 and 6.4 "skipped"; D-44 keeps all five cases.

## INV-5 row (task 6.2, D-34)

| Item | Value |
|---|---|
| X | `c51b3a249fe1b4f17ed4f7e04c94c02ff22e2e76`, head of `feature/scenario-runner` after stage 4 and 5 |
| CLI version | `claude --version` = 2.1.349; `A-3` pins none, so the check passes vacuously |
| Command | `git log 6c68f77a^..X -- <F>` (F: the ten files of `tasks.md` 6.2) |
| Allowed | only this change's commits (and `6c68f77a`, the one reversed) |
| Plugins built | no: the condition below failed first, so no `diff -rq` was run |

| Commit | Subject | Change | Files of F | This change's? |
|---|---|---|---|---|
| `6c68f77a` | feat: teach the review skills to state what a check covers | evidence-scope 1.3 | all ten | the base of the reversal |
| `34e96f79` | fix: accept stage gate evidence from an earlier commit | scenario-runner 4.5 (a) | `stage-check/SKILL.md` | yes |
| `037329c5` | feat: tighten the check-scope text from the evidence-scope verdicts | scenario-runner 4.5 to 4.7 | `builder-brief.md`, `formal-reasoning/SKILL.md`, `test-strategy/references/check-scope.md` | yes |
| `a5e1e45c` | feat: shrink epic-planning and add its plan shapes | lean-shaping-planning 3.1 | `epic-planning/SKILL.md` | **no** |
| `be2ddce7` | docs: write the roadmap lead's loop and the claim rules | roadmap-lead 4.4, 4.5 | `epic-planning/SKILL.md` | **no** |
| `3a098fdd` | docs: move the acceptance report and the close-out into the close | roadmap-lead 5.3 to 5.5 | `epic-delivery/references/team-and-briefs.md` | **no** |

Result: three commits of other changes lie in F, so *before* and *after* would differ beyond this
change (INV-5 breaks). D-34: no spend; D-43 names them.

## Verdicts (task 6.5, D-35, `evidence-scope` D-7)

| Case | Line it could remove | Verdict |
|---|---|---|
| C-1 | the `Substituted:` line | not measured: kept |
| C-2 | each of the three "no" items | not measured: kept |
| C-3 | the sentence on tuned scores | not measured: kept |
| C-4 | the mistake row on references | not measured: kept |
| C-5 | the `Substituted:` line (with C-1, `tasks.md` 6.5) | not measured: kept |

`evidence-scope` D-7's untested lines are "not measured": no *before* or *after* score exists for
any of them. No line is removed or reworded.
