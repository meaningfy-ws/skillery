<!-- STATUS 2026-12-15: SHAPED and PLAN gated (owner present; decisions by recommendation, to validate).
     Stage 2 added by the owner while stage 1 is delivered (DEC-15 to DEC-18).
     Roadmap: docs/development/roadmap.md. Q&A: inputs/qa.md. -->

# EPIC: initiative-flow — shape an initiative on one branch, deliver each EPIC on its own

**Starts after:** none

Wave 1, beside `economy-rules`: both start. They share `CHANGELOG.md` only; the second to land
rebases. Later EPICs that edit the same files (`workflow-contract`: `docs/development/workflows.md`;
`orca-binding`: `skills/epic-delivery/SKILL.md`, `references/stage-loop.md`; `roadmap-spine`:
`skills/epic-planning/SKILL.md`) rebase when they land second (`design.md#risks--trade-offs`, RISK-1).

Golden-thread parents: the owner's decisions X-16, X-17 and X-19
(`../economy-rules/inputs/cross-cutting-decisions.md`); the live example, branch
`feature/token-economy-roadmap` (PR #539) and `../economy-rules/inputs/slicing-qa.md`; the living
specs `epic-shape` and `epic-delivery`.

## Appetite

**MEDIUM.** One new capability, how an initiative flows through branches and how notes pass between
sessions, written into sections of three skills, with a text test, scenarios and two docs. No owner
boundary moves; nothing migrates.

## Why

Tonight eight EPICs were shaped and planned on one branch, and the method had no words for it:
`epic-planning` assumes one EPIC per planning session, `epic-delivery`'s merge command deletes the
branch at every stage, and nothing says where a note for the next session lives. The owner wants
shaping and planning together, so the roadmap is assessed as a whole, then each EPIC built start to
finish on its own branch, in parallel (X-16), with notes kept in files (X-17), all inside the skills
(X-19).

## Solution outline

Outcome: a lead who shapes an initiative, and a lead who delivers one of its EPICs, each find in the
skills which branch to use, where to leave notes and what to check before the branch merges.

1. An initiative's EPICs are shaped and planned on one branch, which holds spine files only and
   merges once every PLAN on it is gated and the PLANs are checked together (DEC-1, DEC-8).
2. Each EPIC is then delivered from stage 1 to archive on its own branch and worktree; stages merge
   without deleting the branch, EPICs run in parallel (DEC-2, DEC-3, DEC-4).
3. What the next session or agent needs is a file on the branch; commits and PRs trace and point
   (DEC-5).
4. Tonight's lessons become rules: the main session dispatches the named agents planner subagents
   cannot start; PLANs validate with the pinned OpenSpec; a PLAN planned ahead of its predecessor is
   re-read at its first stage (DEC-7, DEC-11, DEC-12).

## Key decisions

DEC-1, DEC-2 and DEC-14 are the owner's (X-16, X-19); the rest are by recommendation (R-0027), to
validate; reasons in `inputs/qa.md`.

- **DEC-1** An initiative's EPICs are shaped and planned on one branch, the initiative's, holding
  spine files only (`openspec/` and the roadmap); its one PR merges when every PLAN on it is gated — the roadmap is assessed whole
  (X-16); rejected: a branch per EPIC from shaping on.
- **DEC-2** Each EPIC is delivered start to finish on its own branch in its own worktree, off
  `develop` once its PLAN is there and its `Starts after:` is met; all its stage PRs come from it (X-16).
- **DEC-3** (by recommendation) Merge commands drop `--delete-branch`; the assessment session deletes
  the branches and worktrees of archived EPICs only — the next stage continues on the branch; rejected:
  delete and re-push at each stage; one PR per EPIC (loses the stage review).
- **DEC-4** (by recommendation) Stage n>1 starts by fast-forwarding the branch to `develop`; when that
  refuses, rebase (`meaningfy-git-workflow`); rejected: merging `develop` into the branch.
- **DEC-5** (by recommendation) The notes rule (X-17) lives in `epic-delivery` *Sessions*, which owns
  the hand-over note; `guardrails` §5 and §6 already hold the agent and generic halves and are cited,
  not edited — 91 bytes left there and `economy-rules` edits it; rejected: a `guardrails` §6 bullet.
- **DEC-6** (by recommendation) A lone EPIC is shaped, planned and delivered on its own branch;
  rejected: a shaping branch for one EPIC.
- **DEC-7** (by recommendation) When planners run as subagents, the main session dispatches the
  `plan-attacker` and `gate-runner` of each LARGE PLAN: a subagent cannot start another (observed
  2026-12-15); rejected: planners skipping the attack.
- **DEC-8** (by recommendation) Before the initiative's PR, the lead checks all its PLANs together
  for three clashes; fixes go into the PLANs, the check is one line in the initiative's record;
  rejected: a lint check (it would read git and several changes).
- **DEC-9** (by recommendation) The initiative's record (slicing Q&A, cross-cutting decisions, the
  cross-check line) stays in the `inputs/` of its first EPIC in order; rejected: a new folder kind.
- **DEC-10** (by recommendation) `roadmap-spine` owns the roadmap file, its format, generator and
  views; this EPIC names "the roadmap" as a carrier of state only and edits neither
  `docs/development/roadmap.md` nor `openspec/roadmap.yaml`; rejected: defining the file here.
- **DEC-11** (by recommendation) A PLAN gated before an EPIC it starts after was archived is re-read
  at its stage 1 Prepare against that EPIC's archived design; a change inside the PLAN is a `D-n`, one
  that breaks the bet is a stop; rejected: planning just in time only (X-16 plans ahead).
- **DEC-12** (by recommendation) Changes are validated with the repository's pinned OpenSpec, never
  a global one; rejected: leaving it to the doc.
- **DEC-13** (by recommendation) No lint check; one text test pins the rules (R-0021); rejected: a
  branch-name check.
- **DEC-14** The method lives in the skills; no rulebook rule (X-19).
- **DEC-15** (owner, 2026-12-15, stage 2) A pull request that adds, edits or archives a change folder
  names `openspec/changes/<id>` in its body (its Trace); the owner of the rule is
  `meaningfy-git-workflow`. Why: the bot's "Next stage after merge" wakes on every merge; the event
  carries only the title and body, so a filter on that text is safe only when the text is reliable.
- **DEC-16** (by recommendation) The convention is enforced by one CI workflow,
  `.github/workflows/pr-trace.yml`, that also runs when the body is edited; it amends the no-go on
  workflow files and scripts for this one check; rejected: the convention by memory (a missed name
  stalls an EPIC silently), a check inside `validate.yml` (it does not run on a body edit).
- **DEC-17** (by recommendation) Once stage 2 merges, the lead adds `contains="openspec/changes/"` to
  the event of "Next stage after merge" only; "Plan shaped EPICs" keeps its `contains="EPIC"` filter,
  since a shaping PR (#537) need not name a folder at opening; rejected: filtering both.
- **DEC-18** (owner, 2026-12-15, stage 2) A hand-over's *Open* lists only what blocks the next stage,
  or "none"; checks the owner makes after the fact (validations, sign-offs, a render check on the
  next PR) stay in `tasks.md` *Open todos*. Why: the bot starts the next stage only when *Open* is
  "none", and roadmap-spine's stage 1 note listed three non-blocking checks there; rejected: a sixth
  heading in the note.

## Rabbit-holes

- The roadmap file's format and generator: `roadmap-spine`'s (DEC-10).
- Navigator reading branches or worktrees: out (X-10).
- Automating the cross-check: a later EPIC if the manual pass misses a clash.

## No-gos

- No edit to `skills/guardrails/` (DEC-5).
- No edit to `docs/development/roadmap.md`, `openspec/roadmap.yaml` or the existing workflow files.
- No new lint check, hook or script; `merge-ready.sh` unchanged. Exception: the PR trace check of
  DEC-16 (`tools/pr_trace.py`, `.github/workflows/pr-trace.yml`).
- No change to the session rules: one session per stage, shaping and planning in separate sessions.
- No rulebook rule (X-19).

---

## What Changes

- `skills/meaningfy-git-workflow/SKILL.md`: the two branch names of the spine flow.
- `skills/epic-planning/SKILL.md` (*The shaping session*): the initiative branch, the dispatch of the
  named agents, the cross-check, the pinned OpenSpec.
- `skills/epic-delivery/SKILL.md` (*Sessions*): one EPIC, one branch; notes in files; the
  assessment cleans up archived EPICs only. `assets/templates/handover.md`: the Prompt names the branch.
  `references/stage-loop.md`: the branch at Prepare, the stage 1 re-read, merge commands keep the branch.
- `docs/development/workflows.md`, `docs/development/spine.md`; `tests/test_initiative_flow_text.py`;
  `tests/features/initiative-flow.feature`; `CHANGELOG.md`.
- Stage 2 (DEC-15 to DEC-18): `skills/meaningfy-git-workflow/SKILL.md` (the PR names its change
  folder); `tools/pr_trace.py`, `tests/test_pr_trace.py`, `.github/workflows/pr-trace.yml`; the bot's
  event filter, outside the repository; the hand-over template's *Open* and `stage-loop.md`'s note
  on long briefs (blockers only).

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `epic-shape`: an initiative is shaped and planned on one branch, checked together.
- `epic-delivery`: an EPIC is delivered on its own branch; notes live in files; merges keep the branch.

## Impact

Every EPIC delivered after this one; the eight MVP EPICs follow X-16 and X-17 already.
