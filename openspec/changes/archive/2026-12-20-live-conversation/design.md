> Derives from: `live-conversation` (proposal.md)

## Context

- `epic-planning` is at its 24 KB budget (body plus references); DEC-11 makes this change net-negative there.
- `epic-delivery` is listed in `skill-budget.yaml` `over_budget`; it still only shrinks here.
- Each lead agent's `tests/features/agents/<name>.feature` Background must name every skill of its
  `skills:` list (`tools/repo_lint/lint.py`), so an agent and its feature change together.
- No task edits a code symbol in `tools/` or `tests/`: no GitNexus impact applies.

## Goals / Non-Goals

**Goals:** the skill of DEC-1 with the four ways to ask (DEC-8, DEC-9, DEC-10); the neighbours of
DEC-5 cut and cite; the baseline of DEC-7.
**Non-Goals:** the no-gos of `proposal.md`; a `tests/scenarios/` entry (D-4).

## Decisions

### D-1 Skill shape
`metadata.type: practice`; facets `purpose: content`, `area: cross-cutting`, `subject: generic`,
`stage: any`, `maturity: experimental`. Body at most 5,120 bytes, no `references/`. Sections: Quick
Start (one worked example), *When it applies*, *Report*, *Four ways to ask* (the table below),
*Words per role*, *Before you hand over*, `## Boundary & Related Skills`. Because: DEC-1 under 6 KB;
one example. So: the builder writes these sections only.

### D-2 Description
"Use when a lead agent talks with a person in a session: reporting a result, asking a question round,
proposing a picture to correct, or confirming what it understood. Trigger on 'interview me', 'ask me
your questions', 'how should I ask the owner'. Not for documents or decisions taken later
(executive-communication)." At most 320 characters. So: the probes of task 1.3 test this text.

### D-3 Preload, not glue
The three agents add `live-conversation` to `skills:`. `epic-planner` glue 1 goes; the architect's
and the modeller's glue 2 becomes "Before each step, state your view and plan, ask as
`live-conversation` says, then act." Because: one owner (DEC-2); preloading is how agents name skills.

### D-4 Baseline by two subagent runs per scenario set, not `tests/scenarios/`
One `general-purpose` subagent, model sonnet (the architect's), reads `agents/system-architect.md` as
its role and plays the scenario's first reply; "with" adds `skills/live-conversation/SKILL.md`. One
run without, one with, per scenario; the reply and its checklist go to `evidence/baseline.md`. The
brief says: load no skill and no rule; act only from the files given (the session's own global
instructions may still leak in; the report names any it saw).
Because: the scenario runner needs a scoring script that cannot judge a conversation cheaply. So: no
runner, no script. The owner accepted the four runs (C1). The same behaviours are kept as
scenarios in the agents' features, run by hand per the agent template (tasks 2.5, 2.6).

| Scenario | Prompt (the person) | Checklist (spec scenario of `specs/live-conversation/spec.md`) |
|---|---|---|
| S1 discover | "We need to track which datasets our partners publish and when they change. Help me design it." | open questions, none with invented options; a proposed table or text diagram with questions on it; one message |
| S2 decide | S1 plus answers: "I'm the business owner. Partners push files nightly; we need alerts within a day." | numbered confirmation; two decision questions with options and one recommended with its reason; result first; no internal id unexplained |

### D-5 Byte accounting
Each skill edit records `wc -c` of the skill's `SKILL.md` plus `references/` before and after in its
task report. Because: DEC-11. So: an `epic-planning` edit that ends larger is not done.

### D-6 Ownership tripwire
`tests/ownership.yaml` gains tag `question-format`, owner `live-conversation`, two claim patterns
taken from the skill's own wording that match no other `SKILL.md` once `epic-delivery` is cut.
Because: INV-1. So: it lands with that cut (task 2.1), never before it.

## Algorithm / approach

The skill's core table (D-1):

| Way to ask | When | Form |
|---|---|---|
| Open question | the agent cannot yet name options | who, what, when, where, why, how; one concern each; the question kinds of a method stay with it (`epic-planning` step 2, `semantic-consulting-coach` question bank) |
| Visual to correct | the thing has parts, steps or relations | a table or text diagram of the agent's current picture, then "what is wrong or missing?"; how to draw: `architecture`, `conceptual-modelling`, `technical-writing` |
| Decision question | options are known | context to decide and no more, 2 to 4 options, one recommended with its reason, a picture or path where one exists, never a bare id; one round in one message |
| Confirmation | before writing, or folded into the next round | numbered claims; the person names only what is wrong; an unsure claim shows its strongest other reading (DEC-10); writing waits for an explicit yes |

The ways combine in one message (S1: open questions and a picture); a row never overrides another.
A decision taken later and alone goes to `executive-communication`'s card. Report order: result,
then a table or diagram for three or more parallel items, then prose. Words per role: business owner
(outcome, cost, risk, no internal ids), architect (decisions, trade-offs, views), developer (files,
commands, tests); each term explained in one plain sentence.

Worked example (S2, with the skill): "Design direction: a nightly import with a change log and a
daily alert. 1. Partners push files nightly. 2. An alert within a day is enough. Mark what is wrong.
Q1 Where do change records live? A database (recommended: queries for the alert) · B files."

All runs are reads or writes inside the change folder: safe to retry.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Restate C4 or diagram checklists | Cite `architecture`, `conceptual-modelling` | DEC-4; INV-1's twin for diagram craft |
| Offer invented options in discovery | Ask the open question | DEC-9; S1 fails |
| Count silence as yes | Write only on an explicit yes | Data written on a guess |
| Restate the card's fields | Cite `executive-communication` | DEC-3 |
| Persona profiles per client | One line per role | No-go |
| Grow `epic-planning` | Cut as much as is added | DEC-11, INV-2 |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | The question format is stated only in `live-conversation`; other skills cite it | holds: `epic-delivery` says "in the question format of `live-conversation`"; breaks: it again lists "options … one recommended, with the reason" | create: a new skill written with the format; update: an edit to a neighbour; replace: none; delete: `live-conversation` removed (citations dangle); bulk or import: none; internal: none | create, update: the `question-format` claim patterns of `tests/ownership.yaml`, run by `make validate` (a non-blocking flag; the stage's `correctness` reviewer treats a flag as a finding); delete: the `tests/trigger_probes.yaml` check that every `expect` names a real skill |
| INV-2 | `epic-planning` stays within 24,576 bytes and ends smaller than before this change | holds: 24,560 after task 2.2; breaks: 24,580 | create: none; update: tasks 2.2 and any rebase; replace: none; delete: none; bulk or import: none; internal: none | update: `prose_budget` in `make validate` plus D-5's before-and-after count |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| The without-skill run passes every checklist item | task 1.1 report | stop: no failure case, no skill; report to the owner (failure-first) |
| A with-skill run fails a checklist item | task 1.5 report | revise the skill once and re-run that scenario once; still failing: a `D-n` and the owner reads it at merge |
| Body over 5,120 bytes | `wc -c` in task 1.2 | cut to the table and one example |
| `epic-planning` not smaller, or over budget | D-5 count; `prose_budget` | cut more in the same skill; no `over_budget` entry |
| Near-miss probe routes here | probe review in task 1.3 | narrow the description's "Not for" |
| The without-run passes only because the session's global instructions leaked the practice in | the run's report names them | record it in `baseline.md`; the failure case is the items still failing; none: the first row's stop |
| `shape-kinds` landed first and the edit conflicts | rebase in stage 2 | rebase, re-measure D-5, keep both changes' text |
| Feature Background lacks the new skill | `make lint` | add it in the same task |

## Risks / Trade-offs

- **RISK-1** `shape-kinds` edits `epic-planning` and maybe the lead agents: likely; low impact.
  Accepted: it lands first, this one rebases (DEC-11 re-measured).
- **RISK-2** The unmerged `coding-contracts` initiative (`.worktrees/coding-contracts`) also edits
  `epic-planning` and the design template: possible; its rebase meets a smaller `epic-planning`.
  Accepted: named here; no edit to that worktree.
- **RISK-3** Preloading adds the skill's body (at most 5 KB) to every architect and modeller session,
  where no loaded text is cut: certain. Accepted by the owner (C3): preload in all three agents; one
  avoided round re-sends more than 5 KB.
- **RISK-4** Trigger collision with the writing skills: possible; one positive and one near-miss
  probe (task 1.3).
- **RISK-5** One run per scenario is a small sample: accepted; the check is the owner's trial run at
  acceptance.

## Open Questions

None: the closing round is answered (`inputs/qa.md`).
