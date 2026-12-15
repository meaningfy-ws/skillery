> Derives from: EPIC `initiative-flow` (`proposal.md`, DEC-1 to DEC-14); binding X-16, X-17, X-19 of
> `../economy-rules/inputs/cross-cutting-decisions.md`.

## Context

Measured 2026-12-15 the `prose_budget` way: `epic-planning` 22,985 of 24,576 bytes (1,591 left);
`epic-delivery` exempt (`skill-budget.yaml`); `meaningfy-git-workflow` 7,869. Both merge commands in
`skills/epic-delivery/references/stage-loop.md` (step 6) and the example in
`docs/development/workflows.md` carry `--delete-branch`. GitHub: `delete_branch_on_merge: false`,
merge commits allowed. Impact: `tasks.md` header.

**Succeeds when:** each rule of the outline has one home and the text test is green; a lead reading
only the three skills can name the branch, the notes' place and the pre-merge check. **Fails when:**
a branch pattern appears outside `meaningfy-git-workflow`; a merge command deletes the branch;
`epic-planning` exceeds its budget.

## Goals / Non-Goals

Goals: the EPIC's four outcomes, one stage. Non-goals: its no-gos.

## Decisions

### D-1
`meaningfy-git-workflow` (DEC-1, DEC-2, DEC-6), after the temporary-branch table, one paragraph
*Spine work*, at most 450 bytes: `feature/<initiative>` holds the shaping and planning of several
EPICs, spine files only (`openspec/` and the roadmap), one PR; `feature/<epic-id>` holds one EPIC
from its first stage to its archive (a lone EPIC's shaping too), deleted once the EPIC is archived.
`<initiative>` is a short descriptor (`token-economy-roadmap`), `<epic-id>` the change id.

### D-2
`epic-planning` *The shaping session*, net growth at most 1,000 bytes, offset in its own last
paragraph (l.146-147). One paragraph *Branch and checks* says: the initiative's EPICs are shaped and
planned on the initiative's branch (`meaningfy-git-workflow`), spine files only, each EPIC still in
its own fresh session or planner subagent (DEC-1); when planners run as subagents, the main session
starts each LARGE PLAN's `plan-attacker` and `gate-runner`, because a subagent cannot start another
(DEC-7); before the PR, the lead checks the PLANs together for the three clashes of D-3; every change
validates with the pinned OpenSpec, never a global one (DEC-12); the branch's PR merges under the
merge policy once every PLAN is gated and the check logged.

### D-3
The cross-check (DEC-8), one pass by the lead over every PLAN on the branch:

| Clash | Fix |
|---|---|
| A file two EPICs edit | Both proposals name the order (`Starts after:`) or the second to land rebases |
| A definition (schema, data file, id family) two EPICs both create | One EPIC owns it, the other cites its design |
| A skill whose summed edits pass its prose budget | Both PLANs' Risks name it, or an order |

Logged as one line in the slicing record (DEC-9; here `../economy-rules/inputs/slicing-qa.md`):
`cross-check <date>: <n> clashes; fixed in <ids>`.

### D-4
`epic-delivery` *Sessions* (DEC-2, DEC-5), after "An epic session plans nothing" (at most 700 bytes):
*One EPIC, one branch*: delivered on its own branch (`meaningfy-git-workflow`) in its own worktree,
started from `develop` once its PLAN is there and its `Starts after:` is met; EPICs whose turn has
come run in parallel. *Notes live in files*: what the next session or agent needs is on the branch,
`handover.md`, `tasks.md` ticked, `inputs/`, `evidence/` and the roadmap (its format is
`roadmap-spine`'s, DEC-10); a commit message or PR body traces and points, never holds the only copy
of a decision or a next step. Briefs follow `guardrails` §5 (inputs as paths); not restated. The
Assessment row's cleanup reads "branches and worktrees of archived EPICs"; the hand-over template's
Prompt names the branch (`On <branch>:`).

### D-5
`references/stage-loop.md` (DEC-3, DEC-4, DEC-11). Prepare gains a *Branch* bullet: the lead
checks `git branch --show-current` against the note's branch and switches if it differs; stage 1
runs `git switch -c <branch> origin/develop` in the EPIC's worktree; a PLAN gated before an EPIC it starts after was archived is re-read
against that EPIC's archived `design.md` and *Delivery decisions*, a change inside the PLAN a `D-n`,
one that breaks the bet a stop; stage n>1 runs `git fetch origin && git merge --ff-only
origin/develop`; when it refuses, rebase onto `origin/develop`; in a repository that squashes,
`git switch -C <branch> origin/develop` (every commit is merged, the note last). Merge: both commands
lose `--delete-branch`; one sentence: a stage merge keeps the branch, the assessment session deletes
those of archived EPICs.

### D-6
Docs and scenarios. `docs/development/workflows.md` *Work shaping*: four lines narrating the flow and
pointing to the three owners; its merge example loses `--delete-branch`. `docs/development/spine.md`
*Conventions*: one bullet to `workflows.md#work-shaping-seed--gated-plan`.
`tests/features/initiative-flow.feature`, `@manual`, eight scenarios: several EPICs on one branch;
a LARGE planner subagent; the cross-check; two EPICs in parallel; a stage merge keeps the branch;
a fresh session resumes from files (Outline, INV-3); the re-read at stage 1; the initiative branch
merges (Outline, INV-4).

### D-7
`tests/test_initiative_flow_text.py` (DEC-13), over `.md` files, case-insensitive:

| Test | Asserts |
|---|---|
| `test_branch_patterns_single_owner` | `feature/<initiative>` and `feature/<epic-id>` in `skills/meaningfy-git-workflow/SKILL.md`; in no other file under `skills/` or `agents/` |
| `test_no_branch_deleting_merge` | `--delete-branch` in no file under `skills/epic-delivery/` nor `docs/development/workflows.md` |
| `test_required_phrases` | per file of `REQUIRED`, each phrase present |

`REQUIRED`: `skills/epic-planning/SKILL.md`: "spine files only", "a subagent cannot start another",
"checks the plans together", "pinned openspec"; `skills/epic-delivery/SKILL.md`: "on its own branch",
"never holds the only copy", "of archived epics"; its `assets/templates/handover.md`: "on <branch>:";
`references/stage-loop.md`: "--ff-only", "a stage merge keeps the branch". Each task adds its rows
with its text, so `make test` stays green.

### D-8
Deltas: `epic-shape` ADDED four (branch, dispatch, cross-check, pinned CLI); `epic-delivery` ADDED
three (branch, notes, re-read), MODIFIED the merge-command requirement (branch kept).

## Algorithm / approach

Shape on one branch → gate (D-2) → cross-check (D-3) → PR merges → per EPIC: its branch → stages
(D-5) → archive → cleanup.

**Example 1, this initiative.** `feature/token-economy-roadmap` holds eight changes and the roadmap
(PR #539). Planner subagents could not start the attack; the lead did. The cross-check found two
EPICs planning one schema validator (lead's report). PR #539 merges; `economy-rules`
starts on `feature/economy-rules`; `lint-contract` waits for its archive, and its stage 1 Prepare
re-reads `economy-rules`' archived design.

**Example 2, a stage boundary.** Stage 1 of `economy-rules` merges with `gh pr merge <n>
--match-head-commit "$sha" --admin --merge`; the branch stays. The stage 2 session starts from
`handover.md`'s Prompt in the same worktree, runs `git merge --ff-only origin/develop`, and reaches
its first brief without reading the PR body.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Write `feature/<epic-id>` in `epic-delivery` | Name the branch and cite `meaningfy-git-workflow` | One owner (INV-1) |
| Put the next step only in the PR body | Write it in `handover.md` | The next session reads the branch (INV-3) |
| A new branch per stage | The EPIC's branch | X-16 |
| Commit a skill edit on the initiative branch | Spine files only; skills change in delivery | The PR stays a planning review |
| Validate with a global `openspec` | The pinned one (`make validate-spine`) | 1.4.1 reads SHALL in the first sentence only |
| Reuse "the same session goes on" | Phrase the stage boundary as a fresh session | `tests/test_flow_delivery_text.py` forbids it |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | The two branch patterns live in `meaningfy-git-workflow` only | Holds: "the initiative's branch (`meaningfy-git-workflow`)". Breaks: `epic-delivery` writes `feature/<epic-id>` | create: new skill or reference; update: an owner edit restates it; replace: git-workflow renames a pattern; delete: its paragraph removed; bulk: a sibling's rebase brings text in; internal: none, no generated skill text | create, update, bulk: `test_branch_patterns_single_owner`'s absence property; replace, delete: its presence assertion |
| INV-2 | No merge command of the method deletes the branch | Holds: `--admin --merge`. Breaks: `--delete-branch` back | create: a new command (`orca-binding` edits `stage-loop.md`); update: a command edited; replace: `workflows.md` example rewritten (`workflow-contract` 4.2); delete: none, removing a command adds no flag; bulk: a rebase restores old text; internal: none | `test_no_branch_deleting_merge`, one property over every path |
| INV-3 | A fresh session resumes from files on the branch only | Holds: Prompt and change folder reach the first brief. Breaks: next step only in the PR body | create: first stage's note; update: note re-committed after a fix; replace: a logged re-shape; delete: none, the note moves whole at archive; bulk: two EPICs in parallel; internal: idle reset | `initiative-flow.feature` Outline "A fresh session resumes from files", one row per path |
| INV-4 | The initiative branch merges only with every PLAN gated and the check logged | Holds: eight passing gate logs and the line. Breaks: an EPIC added late, ungated | create: an EPIC added late; update: a PLAN revised after its gate; replace: a re-shape; delete: an EPIC dropped; bulk: many planners at once; internal: none | `initiative-flow.feature` Outline "The initiative branch merges", one row per path |

## Error matrix

| Failure mode | How it is detected | Expected handling | Fallback |
|---|---|---|---|
| `--ff-only` refuses | git exit non-zero | rebase onto `origin/develop` | a generated-file conflict: regenerate (`meaningfy-git-workflow`) |
| The repository squashes | Prepare reads the merge method | `git switch -C <branch> origin/develop` (D-5) | none needed |
| Remote branch deleted between stages | push creates it anew | push, open the stage PR | none needed |
| A session opens on another branch | Prepare's `git branch --show-current` | switch to the note's branch | a stop if it has uncommitted work |
| A planner subagent cannot start the attack | no agent tool in the subagent | it returns "attack and gate run 1 pending" | the main session runs them (D-2) |
| Two EPICs define one file | cross-check (D-3) | one owns, the other cites | the owner's closing round |
| The predecessor's archived design changes a task | stage 1 re-read (D-5) | a `D-n` | a stop and a logged re-shape |
| Global CLI passes, CI fails | `make validate-spine` | SHALL in each requirement's first sentence | none needed |
| `epic-planning` over budget | `make lint` `prose_budget` | offset in the shaping session's text | the clause of D-2 shortened to a pointer |

## Risks / Trade-offs

- **RISK-1** Shared files with siblings (likely, low): `CHANGELOG.md` (`economy-rules`), `stage-loop.md`
  and `SKILL.md` (`orca-binding`), `workflows.md` (`workflow-contract`) → the second to land rebases;
  INV-2's test catches a restored flag.
- **RISK-2** `roadmap-spine` edits the same paragraph (likely, medium) → second rebases; this text
  names "the roadmap" only (DEC-10); the 1,591 bytes left are shared: the second re-measures (D-2).
- **RISK-3** The owner rejects a DEC by recommendation (possible, low) → a logged re-shape.
- **RISK-4** Planning ahead goes stale (likely, low) → the stage 1 re-read (DEC-11).
- **RISK-5** Siblings deliver before this lands (certain, low) → X-16, X-17 bind already.

## Open Questions

- **OQ-1** The owner validates DEC-3 to DEC-13.
- **OQ-2** `docs/development/roadmap.md` *How the initiative runs* says "PLANs are derived just in
  time", against X-16: `roadmap-spine` replaces the page (DEC-10).
- **OQ-3** An automated cross-check: a later EPIC if a clash slips past D-3.

## Delivery decisions

None yet.
