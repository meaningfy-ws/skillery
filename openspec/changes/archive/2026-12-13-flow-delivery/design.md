> Derives from: EPIC `flow-delivery` ([`proposal.md`](proposal.md)).

## Context

The skills end the session at each stage merge, ask before a commit or merge unless granted, and ask
at several stage-loop points. The planner has no rule against cross-EPIC stage dependencies and no
task-size check. The retro (`../archive/2026-12-13-delivery-economy/evidence/retro-2026-12-13.md`) measured the cost.
P-0009 and P-0010 fix this repository by rule; this EPIC puts the behaviour in the skills.

Siblings at planning (2026-12-13): `delivery-economy` is archived after its stage 1; its
delta modified *A pull request is watched and merged by one command*; `evidence-scope` adds
requirements to `epic-delivery` and `subagent-dispatch`; `workflow-engine` owns the navigator.

## Goals / Non-Goals

**Goals:** the EPIC's five outcomes in the files of D-1 to D-8; no live text left with the old rule
(INV-1). **Non-Goals:** the navigator (DEC-9); review sets and merge mechanism (`delivery-economy`);
any requirement a sibling delta modifies (D-9).

## Decisions

The wording to write is the spec deltas' (`specs/`); each D- says where it goes.

### D-1 The dependency rule in `epic-planning` (DEC-2)

*Shaping session* step 6 (*Order*) states the rule of *EPICs depend on EPICs, never stages on
stages*. *Before you hand over* gains the row "Does a task name another EPIC's stage or task? → split
it off or set `Starts after:`". The proposal template
(`skills/project-setup/assets/openspec-schema/meaningfy/templates/proposal.md`) gains
`**Starts after:** <EPIC id> archived | none` under the title.

### D-2 The task-size check in `epic-planning` (DEC-6)

Step 6 (*Derive the PLAN*) states *An oversized task is split at planning time*: at most
`task_max_files` files, generated files aside; one behaviour (one scenario, or one outcome of the
EPIC's solution outline, checked by one acceptance line); no HIGH or CRITICAL impact where a code
index exists (the planner runs `impact`). *Before you hand over* gains "Is every task within the size
limits?". The clarity gate is not edited.

### D-3 The closing decision round in `epic-planning` (DEC-5)

Step 8 ends with *Planning closes with one decision round*, its five items, in `epic-delivery`'s
question format. It counts against the elicitation cap only for a question beyond those five.

### D-4 One session per EPIC in `epic-delivery` (DEC-3)

- `SKILL.md` *Sessions*: the paragraph under the table states *One session runs an EPIC from its
  first stage to its archive*, with the offered compaction of D-11.
- `stage-loop.md` step 6: "Then the session ends, no compaction; ..." and the session-hygiene
  conflict note go; the step ends with the offer and the next stage's Prepare; after the last build
  stage, accept, docs and archive follow in the same session. The LARGE example reads "an offered
  compaction" for "a fresh session".
- `assets/templates/handover.md` Prompt comment: "the prompt that resumes this EPIC in a fresh session
  if this one ends".

### D-5 Building asks nothing in `epic-delivery` (DEC-4, DEC-5)

`SKILL.md` *Authority* opens with the grant held by default and its withdrawal for one named EPIC;
the existing limits stay. *Questions to the developer* opens with: questions belong to planning; in
building only a scope change or a breaking change to a public interface is asked; any other choice is
a `D-n` with its undo. A stage that cannot finish inside the PLAN is a **stop**, not a question: the
note's *Open*, commit, push, end the session. The Quick Start loses the developer's approvals. The
question points get these defaults:

| Point | Today | Default |
|---|---|---|
| Prepare: impact HIGH or CRITICAL | to the developer first | split the task, `D-n` (D-6) |
| Prepare: merge-policy values disagree | reported | unchanged: a report |
| Step 4: after a `blocked` fixer | fresh fixer or a question | one fresh fixer; blocked again: a stop |
| Step 5: unmet item, disputed re-label, late tester finding | a question | fix now as a `D-n` (one fixer, one full-gates run); fails again: a follow-up issue, or a stop if Critical |
| Step 6: third refused merge | asks | a stop |
| `dependencies.md`: external gap met in building | the developer decides | the lead's recommendation as a `D-n`; a new dependency or a fork is asked |

*Unattended* keeps its text; it now covers the two questions left and the stops.

### D-6 One task per brief (DEC-6)

`SKILL.md` *The team*: a builder takes exactly one task of `tasks.md` per brief. `stage-loop.md`
Prepare: HIGH or CRITICAL impact splits the task as a `D-n`. Build: a brief past
`task_target_minutes` or `task_target_tool_calls` goes under *Open* in the note.
`session-thresholds.json` gains `"task_max_files": 3`, `"task_target_minutes": 10`,
`"task_target_tool_calls": 60` after `lookup_max_tool_calls`; no existing key changes (DEC-9); the
navigator keeps unknown keys (`mods/navigator/lib/hygiene.ts`, `thresholdsFrom`).

### D-7 The Assessment session (DEC-7)

`SKILL.md` *Sessions*: the *Validation review* row becomes **Assessment** with the content of *The
assessment session assesses and routes no work*; the team paragraph's "runs the validation review"
becomes "runs the assessment session". `verification-validation.md` keeps its heading and gains "It
runs inside the assessment session". CHK-69 keeps its id and name.

### D-8 `guardrails`, `rule-learner`, agents, docs (DEC-3)

- `guardrails` §6: "Between stages, a fresh session, not a compaction" becomes "Inside an EPIC, a
  stage merge is a compaction, not a fresh session" (offer, no wait, D-11); the first bullet excepts a
  stage merge inside an EPIC; "Never leave it to the automatic compaction" excepts the time after a
  stage merge; "Session hygiene wins over a repository rule that keeps a session past a stage
  boundary ..." goes.
- `rule-learner` L-10 and `references/approval-card.md` (Warnings cell, example row 7): the flagged
  candidate becomes one that restarts the session at each stage merge.
- `agents/team-lead.md` *Glue* 2: ask nothing in building except the two exceptions; after each
  merge offer the compaction and go on. `agents/epic-planner.md` *Glue* 2: stop when the closing round
  is answered and the gate passed or was accepted below it.
- `docs/development/workflows.md`:54: the fresh-session sentence becomes D-4's.

### D-9 Deltas avoid what siblings modify

The deltas REMOVE and ADD, and MODIFY only *Dependencies are handled by ownership*, which no sibling
touches. *A pull request is watched and merged by one command* (`delivery-economy`'s) stays: its
"Without the developer's grant" reads true under *The lead holds the grant by default*.
`dependencies.md` *External library*: "The developer decides" becomes the planning-or-building split.

### D-10 The follow-up seed (DEC-9)

`openspec/changes/session-boundary-navigator/inputs/seed.md`, `Starts after: workflow-engine
archived`: drop `pr-merged` from `task_boundary` or skip the offer at a stage merge inside an EPIC;
the fresh-session lines of `docs/environment/navigator.md` (245 to 251); the test owed.

### D-11 The lead offers the compaction; it cannot run it (found by the attack)

In Claude Code `/compact` is the developer's command (`docs/environment/context-commands.md`). The
lead writes one line offering `/compact <note path, next stage, open D-n>` and goes on. A present
developer types it; otherwise the automatic compaction applies at the limit, acceptable after a stage
merge because the state is in the note and the commits: a mid-step compaction drops at most the
current step's detail, re-read from the task. Rejected: waiting for `/compact` (the wait again); a
fresh session per stage (DEC-3). Logged as a narrowing in the EPIC; in the closing round.

## Algorithm / approach

**Before.** Stage 1 merges after "yes, push"; the session ends; the developer pastes the prompt hours
later; stage 2's Prepare finds a HIGH impact and asks; a blocked fixer asks.

**After.** Planning's closing round settled policy, risks and sign-off. Stage 1 merges with nobody
asked; the lead offers `/compact` and starts stage 2's Prepare; HIGH impact splits task 2.3 into 2.3a
and 2.3b as `D-2`; a blocked fixer gets one fresh fixer, which passes; stage 3 merges; the same
session runs the demo, `evidence/docs-owed.md` and the archive. The developer reads three PRs and two
`D-n` afterwards.

**A stop.** A Critical stays open after two fixers: *Open* in the note, commit, push, end; the
developer answers in a session started from the note.

Idempotency: text only; a repeated offer is harmless; the note is rewritten, never appended.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Write "3 files" or "10 minutes" in skill prose | Name the key | One home for numbers (INV-2) |
| MODIFY a requirement a sibling delta modifies | REMOVE and ADD, or ADD beside it (D-9) | Collides at archive |
| Restate P-0010 in the skill | State the behaviour | One owner per fact |
| Edit `navigator.md` or `task_boundary` | The follow-up seed (D-10) | `workflow-engine` owns them |
| Leave "ask the developer" at a stage-loop point | The D-5 default | A stray question re-creates the wait |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | No live text says a stage merge ends the session or the next stage starts in a fresh session | holds: "a stage merge is a compaction, not a fresh session"; breaks: "the session ends, no compaction" | create: a new page; update: the files of D-4 to D-8; replace, delete, bulk or import, internal: none | `tests/test_flow_delivery_text.py::test_no_fresh_session_between_stages`: `skills/`, `agents/`, `docs/` (not `navigator.md`) and `tests/features/`, case-insensitive, for `between stages, a fresh session`, `session ends after the merge`, `session ends, no compaction`, `next starts fresh`, `next stage starts in a fresh session`, `next session starts from its prompt`, `ends the session after the merge`, `instead of compacting`; a hit names file and line. "Fresh session" alone stays legal |
| INV-2 | Task-size numbers appear in skills only as the three key names, and the keys exist | holds: "at most `task_max_files` files"; breaks: "at most 3 files" | create: the keys; update: `epic-planning`, `epic-delivery`; delete: a key removed; replace, bulk or import, internal: none | `tests/test_flow_delivery_text.py::test_task_size_keys` |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| The session ends mid-stage | No note for the current stage | Resume from the last note and `tasks.md` ticks; redo uncommitted work |
| A compaction drops an open `D-n` | A brief misses a decision | The offer's focus names it (D-11); the checker fails the item |
| A building choice is wrong | The developer reads the `D-n` after the merge | Its undo; a fix stage if needed |
| A scope change is taken as a plain `D-n` | The checker finds a `D-n` that moves a no-go | The checker fails it; the lead asks |
| A planner leaves a five-file task | *Before you hand over*; the gate | Split before the gate |
| Impact turns HIGH only at stage start | The lead's impact run | Split as a `D-n` |
| A sibling lands first on the same lines | Rebase conflict | Rebase, keep both intents, name the sibling in the PR |
| No CI under `merge-on: ci` | Three refusals of `merge-ready.sh ci` | A stop; the developer sets `local-gates` |
| Nobody types the offered `/compact` | Context past `compact_offer_tokens` | Automatic compaction (D-11) |
| An external gap met in building needs a fork | The options in `design.md` | Asked, as a scope change |

## Risks / Trade-offs

RISK-1 to RISK-4 are in the EPIC. **RISK-5** (attack): a lead reads "asks nothing" as licence to skip
a stop. Low, high. Mitigate: the D-5 table names each stop; a stop scenario in the feature.

## Open Questions

None: the closing round answered them.

## Delivery decisions

- **D-12**: the floor requirement keeps its questions (D-9); the skill follows D-5; handed to
  `review-restructure` (`inputs/from-flow-delivery.md`). Undo: delete that file.
- **D-13**: three more feature rows, *Libraries* and the Quick Start output follow D-5. Undo: revert.
- **D-14** (review, re-labelled Critical: each breaks a limit of this EPIC): an upstream contribution
  in building is asked (it leaves the company; delta and `dependencies.md`); `AGENTS.md` impact
  bullet, `team-and-briefs.md` gate item and `build-lifecycle.md` rows no longer ask in building;
  `team-lead` glue points to the stops (RISK-5). The rest is under the floor, listed in PR #491. Undo:
  revert the fix commit.
- **D-15** (checker): `dependencies.md` steps 6 and the blocked stage follow the stop rule;
  *Libraries* asks an upstream contribution too. The ADR finding at the docs stage stays the
  developer's: it is after building and changes architecture. Undo: revert the commit.
- **D-16** (close): the developer ordered the archive in this session, so the lead records its
  demo verdicts and archives; the developer's acceptance is read after the merge, and a rejection
  opens a fix stage. Undo: restore the change from the archive and reopen it.
