# Q&A record: initiative-flow

Secondary, preserved, never groomed. The owner was present but prefers decisions by
recommendation (R-0027): every open point below was decided by the planner's recommendation and is
marked so, for the owner to validate. The cross-cutting decisions X-1 to X-19
(`../../economy-rules/inputs/cross-cutting-decisions.md`) are binding and are cited, not re-asked.

## Seeds (2026-12-15, the owner's words in substance)

- S-1 (X-17): "we need to know what mechanism we use to leave notes between sessions and agents, for
  example we would use the git commits and PR messages for that, or we can use the files in special
  places... and we can use conventions, for example each epic must be executed A-Z in a dedicated
  branch".
- S-2 (X-16): "yes sometimes we need to shape more than one epic, so we need to adapt the skill to
  handle such a work... perhaps it is better to do shaping and planning in one common branch, and
  then execution in dedicated parallel branches. yeah better. because like this also the overall
  roadmap can also be assessed."
- S-3 (X-19): "all three rules must be in fact baked into the skillery skills" (no rulebook rule).
- S-4, the lead's proposal for notes (X-17): what the next session or agent needs lives in a file on
  the branch (`handover.md`, `tasks.md`, `inputs/`, `evidence/`, the roadmap file); commits and PRs
  trace and point, never replace it.
- S-5, lessons of the night of 2026-12-15 (lead's report): planner subagents could not dispatch
  `plan-attacker` or `gate-runner`, so the lead did; cross-EPIC clashes (the schema validator) were
  caught only because the PLANs shared a branch; planners validated with an unpinned OpenSpec.

## Inputs read (2026-12-15)

- Live example: branch `feature/token-economy-roadmap` (PR #539), eight EPICs shaped and planned
  together; `docs/development/roadmap.md`; `../economy-rules/inputs/slicing-qa.md`,
  `cross-cutting-decisions.md`, `../economy-rules/handover.md`, `../economy-rules/design.md`
  (`guardrails` 91 bytes left, R2 and §6 edits), `../lint-contract/` (layout, check contract).
- Skills: `skills/epic-planning/SKILL.md` (*The shaping session*, step 6 `Starts after:`),
  `skills/epic-delivery/SKILL.md` (*Sessions*, *Authority*), `references/stage-loop.md` (Prepare,
  Merge: both merge commands carry `--delete-branch`), `references/team-and-briefs.md`
  (*Worktrees*), `assets/templates/handover.md`, `skills/meaningfy-git-workflow/SKILL.md` (*Branch
  naming*), `skills/guardrails/SKILL.md` §5, §6.
- Docs: `docs/development/spine.md`, `docs/development/workflows.md` (merge example with
  `--delete-branch`, *Work shaping*).
- Specs: `openspec/specs/epic-shape/spec.md` (*The PLAN is derived and gated while shaping*),
  `openspec/specs/epic-delivery/spec.md` (*A pull request is watched and merged by one command*,
  *One session runs one stage*); open deltas of `evidence-scope` and `orca-binding` on
  `epic-delivery` (ADDED only).
- Tests: `tests/test_flow_delivery_text.py` (forbidden phrases), `tests/features/flow-delivery.feature`
  (economy-rules removes scenarios), `tests/features/agents/epic-planner.feature` ("Shaping and
  planning are two sessions").
- Measured (2026-12-15, the `prose_budget` way): `epic-planning` 22,985 of 24,576 bytes (1,591
  left); `guardrails` 24,484 (92 left); `meaningfy-git-workflow` 7,869; `epic-delivery` exempt in
  `skill-budget.yaml`. GitHub: `delete_branch_on_merge: false`, `allow_merge_commit: true`, default
  branch `develop` (`gh api repos/meaningfy-ws/skillery`).

## Findings that shaped the EPIC

- F-a: both merge commands in `stage-loop.md` delete the branch at every stage merge, so a branch
  cannot carry an EPIC "A-Z" as the skill stands.
- F-b: `epic-planning` says "the PLAN is derived and gated in a fresh planning session" and
  `roadmap.md` says "PLANs are derived just in time"; X-16 plans the initiative's EPICs together.
  Sessions stay separate (stage-sessions DEC-10); the branch is shared.
- F-c: `guardrails` §6 already says "decisions in the change" before a reset and §5 says a brief
  gives inputs as paths: the agent half of X-17 is in place.
- F-d: no skill names the pinned OpenSpec; only `docs/development/spine.md` and `project-setup`'s
  projection do.

## Questions, decided by recommendation (R-0027)

| Q | Question | Decision | Rejected |
|---|---|---|---|
| Q-1 | Appetite? | MEDIUM: one new capability (the initiative flow) across three skills' sections, a text test and docs; no boundary moves | LARGE (no owner changes, no migration) |
| Q-2 | How does a stage PR keep the EPIC's branch? | Merge commands drop `--delete-branch`; the assessment session deletes merged branches and worktrees, as it already does → DEC-3 | Delete and re-push at each stage; one PR per EPIC |
| Q-3 | How does stage n>1 start? | Fast-forward the branch to `develop`; rebase when that refuses → DEC-4 | Merge `develop` into the branch |
| Q-4 | Where does the notes rule live? | `epic-delivery` *Sessions* (owns the hand-over note and the sessions); `guardrails` cited, not edited → DEC-5 | `guardrails` §6 (91 bytes, economy-rules edits it) |
| Q-5 | A lone EPIC? | Shaped, planned and delivered on its own branch → DEC-6 | A shaping branch for one EPIC |
| Q-6 | Planner subagents at LARGE? | The main session dispatches attack and gate run 1 → DEC-7 | Planners skip the attack |
| Q-7 | The cross-EPIC check? | One pass by the lead before the initiative PR, three clash kinds, one line in the record → DEC-8 | A lint check (needs git and several changes) |
| Q-8 | Where is the initiative's record? | `inputs/` of its first EPIC in order, as now → DEC-9 | A new folder kind |
| Q-9 | Boundary with `roadmap-spine`? | It owns the roadmap file; this EPIC names it as a carrier only → DEC-10 | Defining the file here |
| Q-10 | A PLAN planned before its predecessor landed? | Re-read at stage 1 Prepare → DEC-11 | Plan just in time only |
| Q-11 | A check? | A text test, no lint check (R-0021) → DEC-13 | A branch-name check |

## Invariants (asked; answered by recommendation)

- INV-1 the branch patterns live in `meaningfy-git-workflow` only. Holds: `epic-planning` says "the
  initiative's branch (`meaningfy-git-workflow`)". Breaks: `epic-delivery` writes `feature/<epic-id>`.
- INV-2 no merge command of the delivery method deletes the EPIC's branch. Holds: `gh pr merge <n>
  --match-head-commit "$sha" --admin --merge`. Breaks: `--delete-branch` restored by a rebase.
- INV-3 a fresh session resumes from files on the branch only. Holds: Prompt plus change folder reach
  the first brief. Breaks: the next step is written only in the PR body.
- INV-4 the initiative branch merges only with every PLAN on it gated and the cross-check logged.
  Holds: eight `evidence/clarity-gate.md` with a pass line. Breaks: an EPIC added late, ungated.

## Risks (asked; answered by recommendation)

- Collisions with sibling EPICs on shared files (likely, low): the second to land rebases.
- The owner rejects a DEC taken by recommendation (possible, low): a logged re-shape.
- The other EPICs start delivery before this text lands (certain, low): X-16 and X-17 already bind.
- A text phrase collides with `tests/test_flow_delivery_text.py`'s forbidden list (possible, low).

## Test scenarios the EPIC must prove

Eight `@manual` scenarios in `tests/features/initiative-flow.feature` (`../design.md#d-6`), and the
text test `tests/test_initiative_flow_text.py` for INV-1 and INV-2.
