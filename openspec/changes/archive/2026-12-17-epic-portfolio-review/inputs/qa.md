# Q&A record: epic-portfolio-review (shaping, 2026-12-16)

**Secondary input, never groomed.** The EPIC (`../proposal.md`) supersedes this record. Shaped in a
subagent session that cannot ask: every answer is decided by recommendation, 2026-12-16, to validate
(R-0027); no question was put to the owner. Sources: [`seeds.md`](seeds.md).

## Round 1: the boundary

## Q1: A new skill, or a section of `spec-stewardship` or `epic-planning`?
- Asked because: the sketch rejected extending `spec-stewardship`; the brief asked to re-check.
- Options: (a) a new skill; (b) a section of `spec-stewardship`; (c) a section of `epic-planning`.
- Answer: Decided by recommendation, 2026-12-16, to validate: (a). `spec-stewardship` owns the care
  of one change after authoring and of `specs/`; its triggers ("archive", "groom the specs") would
  collide with "review the open EPICs", and it would turn from a practice into a methodology.
  `epic-planning` is at 16.8 KB of a 24 KB budget (P-0003) and shapes one EPIC or one initiative, not
  the whole open set. The owner prefers small focused skills. Rejected: (b), (c).
- → DEC-1

## Q2: Methodology or practice; with a workflow file or without?
- Asked because: the sketch named a methodology with a workflow file under `workflow-contract`'s schema.
- Options: (a) methodology with its own workflow file; (b) methodology without one; (c) practice;
  (d) a `portfolio` variant of `epic-shaping.workflow.json`.
- Answer: Decided by recommendation, 2026-12-16, to validate: (b). The work has an order, a goal and
  an opponent (`facets.yaml`: methodology), and is loaded by the coordinator. (a) is blocked by
  `workflow_lead`: a workflow needs exactly one lead whose primary skill is its host; `epic-planner`'s
  primary is `epic-planning`, so (a) forces a new agent. (d) edits the file `workflow-contract` task
  3.1 migrates, and so starts after that EPIC. A methodology without a workflow is allowed
  (`skill-types`; `rulebook`, `rule-steward`, `session-retrospective`). Rejected: (a) a new agent;
  (c) the phases and the owner's gate are not a craft; (d) now, kept as a later EPIC.
- → DEC-2

## Q3: Which agent leads the review?
- Asked because: the sketch gives `epic-planner` a third session kind (a description change).
- Options: (a) `epic-planner`, third session kind; (b) a new agent; (c) `team-lead`; (d) no agent,
  the main session.
- Answer: Decided by recommendation, 2026-12-16, to validate: (a), the skill loaded on demand, not
  preloaded (a preload would cost every shaping and planning session). Governance rule 2 keeps a new
  agent only for a named worker others dispatch, a runtime type or a pin: none applies. `team-lead`
  delivers a gated PLAN. The agent's `Goal` must name phase ids of `epic-shaping`: the review session
  names `explore` and `decide`, which hold its work (reading and the owner's decision). Rejected:
  (b), (c); (d) loses the refusals (no code, no commit) the planner carries.
- → DEC-3

## Q4: Does the review session also re-shape the clusters and integrate?
- Asked because: the trace dispatched one re-shape agent per cluster, then integrated (steps 9 to 12).
- Options: (a) the skill runs re-shape and integration; (b) the session ends at the applied decision
  and one hand-over note per cluster; each re-shape is an ordinary shaping session.
- Answer: Decided by recommendation, 2026-12-16, to validate: (b). `epic-planner` refuses handing the
  shaping to another agent; `epic-planning` makes a fresh session per EPIC mandatory; principle 13 is
  one session, one goal. Parallel re-shapes stay possible through the existing initiative flow
  (fresh sessions, or planner subagents the main session dispatches, `epic-shape`). Integration
  dissolves: the decision is applied to the roadmap before the re-shapes, each re-shape writes only
  its folder and its roadmap entry, and cross-folder id renames are forbidden in a re-shape (cite
  ids; a rename is a follow-up). Rejected: (a), the trace's steps 9 to 12 inside one session.
- → DEC-4

## Q5: Where does the review's record live?
- Options: (a) a new folder (`openspec/reviews/`); (b) each cluster's part in its main EPIC's
  `inputs/`, housekeeping as roadmap tickets or archive requests; (c) `openspec/roadmap.yaml` notes.
- Answer: Decided by recommendation, 2026-12-16, to validate: (b). A re-shape is logged in the EPIC's
  decisions and inputs already (`epic-planning`, freeze vs re-shape); no new store. Rejected: (a) a
  new convention; (c) the roadmap holds order and grouping only.
- → DEC-5

## Round 2: the facts script

## Q6: What does the script check, and what stays judgment?
- Asked because: each stale claim of the seed must be catchable or explicitly out of scope.
- Answer: Decided by recommendation, 2026-12-16, to validate: eight checks, each tied to a seed item:

| Check | Fact compared | Seed item it catches (fixture `f6274ee9`) |
|---|---|---|
| PF-1 | Status header vs gate log and ticks | `dependency-lint` "gate wait" with run 2 9.0 pass; `evaluate-catalogue` "not yet gated" with 9.25 pass and 8 ticks |
| PF-2 | Work landed, folder open: all tasks ticked, or a commit tracing `Refs: <id>` touches files outside `openspec/` while no task is ticked | `roadmap-status-label` (8179cb04, no `tasks.md`) |
| PF-3 | An open change names an archived change (with its archive date) | `evidence-scope` naming `delivery-economy`, `workflow-engine`, `agent-runtime` |
| PF-4 | Archived since this change was shaped, and never named by it | `orca-binding` and `hook-driven-sessions` |
| PF-5 | A roadmap ticket whose title names a path a later commit touched | `navigator-doc-stage-merge` (ticket 1ed56ff5, fix 201ac9a5) |
| PF-6 | A folder under `changes/` with no `proposal.md` | `stage-sessions` (`deviations.md` left) |
| PF-7 | An agent or skill name in a cited path that does not exist | `tests/features/agents/checker.feature` in `evidence-scope` |
| PF-8 | `handover.md` `## Next` names a ticked task | `evidence-scope` handover names 1.5, ticked |

  Out of scope, judgment while reading: what another EPIC really delivered (`context-economy` "moved
  to agent-contract"); a mechanism claim ("runs on that runner", `evaluate-catalogue`); work merged
  outside its protocol (6c68f77a); every row of the overlap taxonomy. The script also prints per
  change the shaping date, last touch, and the count of decisions "by recommendation, to validate".
  Rejected: an LLM step in the script; checks without a seed item (R-0021).
- → DEC-6

## Q7: Where do positions come from?
- Options: (a) import `skillery_roadmap` for every check; (b) re-implement the position rule; (c) the
  checks use raw facts; the derived position is a display column from `skillery_roadmap` when
  importable.
- Answer: Decided by recommendation, 2026-12-16, to validate: (c). No check needs a position: PF-1
  compares the header with the gate log and the ticks themselves. `position()` keeps one owner
  (`roadmap` spec); a plugin script cannot import skillery's `tools/`, and `skillery_roadmap` is
  installed only where someone installed it. Rejected: (a) couples every check to an internal
  function; (b) a second owner of the position rule.
- → DEC-7

## Q8: How does the script behave without a roadmap, without git or without a spine?
- Answer: Decided by recommendation, 2026-12-16, to validate: no `openspec/changes/`: it stops with a
  message and a non-zero code. No `openspec/roadmap.yaml`, or no YAML reader: PF-5 and the position
  column are listed as skipped with the reason. No git history: PF-2 (commit half), PF-4 and PF-5 are
  listed as skipped with the reason. Never a silent gap (INV-4).
- → DEC-8

## Round 3: proof, authority, size and order

## Q9: What is the acceptance test of the script?
- Answer: Decided by recommendation, 2026-12-16, to validate: a frozen fixture built from commit
  `f6274ee9` (the state before the review's corrections), trimmed to the files the checks read, with a
  small git history replayed at test time (the commits of Q6 with their messages, paths and dates).
  The test asserts every Q6 row is flagged with its evidence, and that a clean control change in the
  fixture is not flagged (precision). Rejected: reading the live `openspec/changes/` (it moves).
- → DEC-9

## Q10: What proves the methodology itself?
- Answer: Decided by recommendation, 2026-12-16, to validate: (1) one scenario folder under
  `tests/scenarios/meaningfy-building/epic-portfolio-review/`, its input the same fixture, its score
  the presence of the clusters and the flagged claims in the review's output; run with and without
  the skill (the baseline principle 5 asks), only under the owner's dated approval row (X-12);
  (2) a Gherkin scenario in `tests/features/agents/epic-planner.feature` for the third session kind;
  (3) probes: positive "review all the open EPICs for overlaps and stale status", near-miss "groom
  the specs" (`spec-stewardship`). The trial run is a real portfolio review in skillery
  (`evidence/acceptance.md`).
- → DEC-10

## Q11: Who decides a merge, a deferral or a re-shape?
- Answer: Decided by recommendation, 2026-12-16, to validate: the owner, always: a merge or a
  deferral changes scope, the exception P-0010 keeps. Status corrections that only make text agree
  with facts (a header, a fixed ticket, a leftover folder sent to `spec-stewardship`) are applied by
  the session and listed. With the owner away, a merge is proposed and recorded, not applied.
- → DEC-11

## Q12: Which opponent opposes the review?
- Answer: Decided by recommendation, 2026-12-16, to validate: the facts report opposes the status
  prose, and the owner's decision round opposes the diagnosis. Each re-shape keeps its own opponents
  (`plan-attacker`, `gate-runner`) in its own session. No new opponent. Rejected: an
  `adversarial-reader` pass on the diagnosis (no observed failure it would have caught).
- → DEC-12

## Q13: Appetite?
- Answer: Decided by recommendation, 2026-12-16, to validate: MEDIUM (the lead's estimate holds). One
  new capability: one skill (body, one reference, two templates), one script with its fixture test,
  one agent description change with its scenario and probes, one scenario folder. Cut line: no
  workflow file, no navigator change, no auto-apply of a merge, no new opponent, no check without a
  seed item. A ninth check or a roadmap schema change is another EPIC (R-0022).
- → DEC-13

## Q14: Where does it sit, and what does it start after?
- Answer: Decided by recommendation, 2026-12-16, to validate: `Starts after: none`. It needs no
  workflow field (DEC-2) and the scenario layout exists (`scenario-runner` stage 1). It shares
  `bundles.yaml`, the generated `bundles/` tree, `tests/trigger_probes.yaml`, `tests/ownership.yaml`,
  `docs/skill-inventory.md` and `CHANGELOG.md` with every EPIC in flight: all start, the later lands
  and rebases. The roadmap entry is proposed to the lead (`proposal.md` Impact); this session edits no
  roadmap file.
- → DEC-14

## Q15: The name?
- Options: (a) `epic-portfolio-review`; (b) `epic-stewardship` (the owner's first words).
- Answer: Decided by recommendation, 2026-12-16, to validate: (a). "stewardship" invites the
  `spec-stewardship` triggers; "portfolio review" names the open set and the act.
- → DEC-15

## Invariants (the facts that must stay true)
- INV-1, the script is read-only. Holds: two runs leave `git status` unchanged. Breaks: a run
  writes a cache file into `openspec/`.
- INV-2, the report is deterministic. Holds: the same tree and history give byte-equal output.
  Breaks: rows in directory-listing order.
- INV-3, every flag names its evidence (a file and line, or a commit). Holds: PF-5 prints 201ac9a5.
  Breaks: "ticket may be fixed" with no commit.
- INV-4, a check that cannot run is listed as skipped with its reason. Holds: no roadmap file, PF-5
  "skipped: no openspec/roadmap.yaml". Breaks: PF-5 missing from the report.
- INV-5, no merge, deferral or re-shape is applied without a recorded owner decision. Holds: the
  deferral note cites the decision's date and words. Breaks: a deferred header with no decision.

## Risks
- RISK-1 (likely, low): headers are free text, so PF-1's phrase list misses some. Mitigation: the
  report always prints the header next to the facts; the list grows only with a seed case.
- RISK-2 (possible, medium): the fixture drifts from the format of change folders. Accepted: it is
  frozen on purpose; a format change is a new fixture case.
- RISK-3 (possible, medium): another repository does not write `Refs: <id>` trace lines; PF-2's commit
  half finds nothing. Mitigation: the report says how many commits carried a trace line.
- RISK-4 (likely, low): the baseline needs model spend and waits for the owner's approval row (X-12).
  Accepted: the fixture test proves the script without spend.
- RISK-5 (possible, low): PF-4 lists many changes for an old EPIC. Accepted; rabbit-hole: no ranking.

## Test-scenario interview (what the EPIC must prove)
- The script flags all eight seed rows on the fixture, with evidence, and leaves the control clean.
- Without a roadmap, without git, without a spine: the three behaviours of DEC-8.
- `epic-planner` in a review session ends at the applied decision and the hand-over notes, and
  refuses to re-shape a cluster in the same session.
- The trigger probes: the positive and the near-miss of DEC-10.
