# Shaping record

fit: 4 · general (a change to the method's scripts and skills) · consulted: `openspec/specs/session-retrospective`, `architecture/` (no record names Langfuse)

## Read

- The six seeds (`seeds/owner-2026-12-24.md`) and the lead's analysis in the shaping brief.
- `skills/session-retrospective` (SKILL, `epic_report.py`, `langfuse-report.md`).
- `docs/modules/ROOT/pages/environment/langfuse-setup.adoc`, the mark and result lines in `epic-delivery`.
- The plugin hook `langfuse_hook.py` (version 1.2.2), the docstrings of the four Langfuse tools.
- The Langfuse server and a 30-day local digest, read-only, on 2026-12-24.

## Baseline (the recorded failure)

The question: **where did the time of the delivered EPIC `architecture-as-docs` go, per stage and
role, split into model, tools and waiting, and what was each stage's outcome?** Today's records
cannot answer it.

| Source | What it gives | What fails |
|---|---|---|
| Local digest and `epic_report.py`, 30 days, one machine | Estimated cost per phase and stage; Bash hours; time waiting on a question | No model time, no tool time beyond Bash, no other idle time. The EPIC is split over 9 rows: two spellings of its id, six further worktree folder names counted as repositories. Over all sessions 47% of cost has a guessed phase, and there are 374 malformed mark lines. This machine only. |
| Langfuse, turn traces of 2026-12-23 and 24 | 1,700 turns in 541 sessions, with span durations | 1,022 turns (60%) report `git_branch` `HEAD`, most of them from bots, so no EPIC can be read from the branch. No stage, role or outcome field. |

## The lead's analysis, checked

| Claim | Finding |
|---|---|
| A trace is one turn with `cwd`, `git_branch`, `project`, `session_id` | Confirmed on the server. |
| No trace says which EPIC, stage or role | No field does. A `mark:` line reaches the server inside the model's output (found in 1 of 8 feature-branch turns sampled), so EPIC and stage are readable where a lead wrote one. Subagent spans carry `agent_type` (setup page). |
| Idle time is not recorded anywhere | No field, but turn start and end times are on the server, so gaps can be computed. A question to the person is a span; a wait for a coordinator or a permission prompt is not marked. |
| One tag variable; the nearest settings file replaces the rest; version tags go stale | The setup page says tags are fixed at session start. On the server `skillery:3.25.0` is still the largest version tag of the last fortnight. Replacement between settings files was not tested. |
| The plugin reads parent-trace and trace-seed variables | Confirmed in the hook. Whether they can join a worker to its lead is still untested. |
| Repository tools already write to Langfuse | `trigger_upload.py`, `outcome_upload.py` and `scenario_run.py upload` write test experiments with scores; `langfuse_route.py` is their shared client. None records a delivery. |
| Outcomes are not recorded | Not on the server. Git already holds most: `result:` lines, `evidence/clarity-gate.md`, stage PRs and their checks, the acceptance record. |

Not checked: the server's score API, and scores on a session.

## Round 1: answered by the owner on 2026-12-24, "Confirm all four"

The four recommendations stand: Q1 (a), Q2 (b), Q3 (a), Q4 (a).

## Re-shape to TINY, 2026-12-24

The owner asked for a tiny EPIC (seeds 7 to 9). The digest of `session_digest.py` already holds a
duration for every model call, tool call and question, and the gap before every prompt, for all
sessions on this machine, the bots' included. So the baseline question is answered for one EPIC by
one new table in `epic_report.py`, with no read from Langfuse. What the cut costs:

- Sessions on another machine are not counted.
- Outcomes are not joined to the time: review rounds stay in `rounds.tsv`, the gate, the checks and
  the acceptance stay in the change folder and the pull requests.
- Idle time is the gap before each prompt in a session; gaps between sessions are not counted.
- A session with no mark keeps a guessed phase and stage `-`, as today.

Q2 (b) and Q4 (a) hold in this form: nothing is written to Langfuse, and the table has rows for every
EPIC of the digest.

## Q1: Where does the reliable setup across machines, team members, bots and repositories go (seeds 3 to 5)?
- Asked because: it was discussed but not accepted, and it is a second capability.
- Options: (a) a follow-up EPIC `telemetry-setup` (install script, session-start check, standard tag list); (b) inside this EPIC, which makes it LARGE; (c) no tool, only the setup page.
- Recommendation: (a). The report needs little from each machine, and it prints what it could not attribute, which gives the follow-up its baseline.
- Answer: (a), confirmed by the owner.
- → No-gos

## Q2: Where should EPIC, stage and role show up?
- Asked because: the plugin fixes tags when a session starts, and one lead session runs several stages, so a tag sent with the trace cannot carry the stage.
- Options: (a) the report works them out afterwards and writes them back to Langfuse as scores, so the web pages can filter on them; (b) they appear only in the report; (c) tags sent with the trace for one-stage worker sessions only.
- Recommendation: (b). Changed from (a) on 2026-12-24, when the owner asked for the minimum necessary and sufficient: the report alone answers the baseline question. Seed 6 accepted tags and outcome scores, so (a) stays open to the owner.
- Answer: (b), confirmed by the owner.
- → DEC-1

## Q3: May the report break time and outcomes down by person?
- Asked because: team members' traces carry a user id, and a per-person table is performance data.
- Options: (a) never by person, only by role, stage and tool; (b) by machine; (c) by person.
- Recommendation: (a). The seeds ask to improve workflows, skills and tools.
- Answer: (a), confirmed by the owner.
- → No-gos

## Q4: What does "project execution time" need now?
- Asked because: seed 2 names it beside EPIC time.
- Options: (a) one summary line per EPIC of a repository over a date window, from the same report; (b) a project view of its own with branches and overlaps; (c) per EPIC and stage only for now.
- Recommendation: (a).
- Answer: (a), confirmed by the owner.
- → DEC-2

## Invariants and test scenarios

Invariants: none, the planner's answer, confirmed by the lead in the closing round of 2026-12-24. `time.tsv` is
derived afresh from the digest on every run and nothing else writes it, so no stored fact can drift.
That no second is lost in the sums is a test of the table (design D-2), not an invariant.

Scenarios: `features/delivery-telemetry.feature`.
