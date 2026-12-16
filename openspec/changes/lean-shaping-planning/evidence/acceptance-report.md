# Acceptance report: lean-shaping-planning

Written 2026-12-16 for the owner. The change lives in `openspec/changes/lean-shaping-planning`
(an OpenSpec change folder: the EPIC, its plan and its evidence). An EPIC is a shaped piece of
work; its PLAN is the design and task list that a team delivers.

## 1 In short

EPICs and plans in this repository had grown long: at the LARGE size (the second-largest of five
effort sizes) proposal, design and tasks together ran to 36 to 49 KB, of which about a third was
history and repeated facts. Only `design.md` had a size limit, so overflow moved into the files
with none. Now one size limit covers all three files, history lives in a separate decisions log,
every entry follows a fixed shape, the quality gate (the 9-out-of-10 check before delivery)
asks whether each part is necessary, and one session both shapes and plans. All twelve other
active changes were rewritten to the new shape, and the old design-only check and its exempt
lists are gone.

## 2 What was done

- **Shaping and plan** (#611): the EPIC, its plan, the gate record and the owner's answers.
- **Stage 1, the checks** (#612): `change_budget` (whole-change size by appetite) and `plan_lint`
  (finds history banners, "superseded" notes, unresolved decision ids), plus
  `tools/migration_facts.py`, which proves a rewrite kept every fact.
- **Stage 2, the gate** (#614): a new item "Necessary", no item count stated outside the
  checklist, and a "Surplus" list for the plan attacker.
- **Stage 3, the text** (#615): `epic-planning` shrank to 15,329 bytes with a new skeleton
  reference; the planner works in one session; templates updated; delivery decisions moved to
  the log; both checks became blocking. Related: #616 (a merge is refused when the roadmap
  pages are stale), found on the way.
- **Stage 4, migration** (one pull request each): `stage-sessions` #617, `roadmap-status-label`
  #618, `context-economy` #619, `orca-binding` #620, `workflow-contract` #621, `evidence-scope`
  #622, `evaluate-catalogue` #623, `dependency-lint` #624, `scenario-runner` #625,
  `commercial-portfolio` #626, `roadmap-dates` #628. `branch-discipline` needed none: it was
  parked into `roadmap-lead` (#627); #629 was closed unmerged.
- **Clean-up** (#630): the old `design_budget` check, its size file and both exempt lists were
  deleted; a test guards that they stay gone.

## 3 How it was done

Four stages, test first, each checked and merged on local gates (CI lanes partial, rule P-0009).
Stages 1 to 3 built the checks, gate and text while the checks were only advisory; the checks
became blocking once the text stated their rules. A pending list held the unmigrated changes
until each was rewritten and verified by its fact checklist, `make lint` and `openspec validate`.

## 4 Decisions to vet

All of D-13 to D-28 are in `evidence/decisions-log.md`; the owner confirmed the shaping DEC-1 to
DEC-5, DEC-12 and the "by recommendation" group DEC-6 to DEC-11 in the Q&A (round 2).
Unvalidated:

- **D-24** `commercial-portfolio` was migrated as an active change although its DEC-15 says
  "deferred"; its later PRs (#593, #605) delivered work. Consequence: its PLAN is kept, DEC-15
  contradicts it. Recommend: confirm it is active and correct DEC-15.
- **D-25** The raise of `branch-discipline` to VERY LARGE never reached develop (parked, #629
  closed). Consequence: no trace of the raise remains. Recommend: accept; nothing is wanted.
- **D-28** The epic-end review (correctness and design) was read inline by the lead, not by
  review agents. Consequence: less independent than the method requires. Recommend: accept, as
  the change is documents plus two checks with tests; or run one review pass on #630.
- **D-21** Migration PRs had no lens review, only the fact check and gates. Recommend: accept.
- **D-22** A migration rewrote only what the lint flags; other prose stayed. Recommend: accept.
- **D-16 and D-17** No agent trigger probes were added, since the probe file holds skills only.
  Recommend: accept; add agent probes when the file takes agents.
- **D-13 to D-15, D-18 to D-20, D-23, D-26, D-27** are small implementation choices, each with an
  undo in the log. Recommend: accept.
- **design.md** D-1 to D-12 were taken by recommendation in planning and signed off at the
  planning round, as were RISK-5 and the merge-on-local-gates choice. None else is open.

## 5 Demo and assessment

The EPIC changes a use case (the planner's session), so the demo is mandatory at LARGE.
Success measure: the four proofs of `inputs/qa.md`. I could not run the `@manual` scenario "The
planner asks for /compact at the shape-to-plan boundary"
(`tests/features/agents/epic-planner.feature:49`) live: it needs a fresh planner session, and
I am a worker. What I checked instead:

1. This EPIC fits LARGE (27,460 of 32,768 bytes) and passed the gate at 9.2/10 (run 2). Proved.
2. The plan lint fails on a banner, a superseded decision, an unresolved id and an over-budget
   change: covered by `tests/test_plan_shape.py` (green in the stage gates). Proved by tests.
3. Each migrated change passed its fact checklist and `openspec validate <id> --strict` at its
   PR. Not re-run here for all twelve. **Finding:** today
   `openspec validate lean-shaping-planning --strict` fails with two errors: the deltas for
   `epic-shape` ("The PLAN is derived and gated while shaping", "A PLAN has a size budget by
   appetite") omit scenarios that `develop` added when `initiative-flow` was archived. Archiving
   as it stands would drop those scenarios. The change's own `make lint` passes.
4. The manual scenario: not run; its text and the planner's wording are in the repository.

Assessment: delivered and working for 1 to 3 apart from the spec-delta defect; proof 4 needs
your run of the scenario.

## 6 Measurements

The PLAN defines one measure, the whole-change budget. This change: 27,460 of 32,768 bytes.
Active changes now (proposal+design+tasks): `roadmap-lead` 43,926 and `scenario-runner` 43,631
of the VERY LARGE 45,056; `workflow-contract` 42,180; `commercial-portfolio` 31,741 and
`epic-portfolio-review` 31,139; others lower. The blocking
`make lint` passes, so every change fits its own appetite. `epic-planning` SKILL.md: 15,329
against the 16,797 ceiling. Checklist: 3,741 of 4,096.

## 7 Left open

- `openspec validate lean-shaping-planning --strict` fails (section 5); repair the two
  `epic-shape` deltas before archive.
- The flaky `mods/navigator/lib/gate-check.test.ts:116` belongs to the mod owner.
- `roadmap-status-label` was delivered in 8179cb04; its acceptance and archive are still open.
- RISK-3: the budgets are to be reviewed after three EPICs have been shaped under them.
- Still to do at the close: the CHANGELOG line, pages naming the old lists, the archive.

## 8 Your answer

Reply `accept lean-shaping-planning` or `reject lean-shaping-planning: <what is wrong>`.
My recommendation: accept, with the spec-delta repair done in the docs step before the archive.
