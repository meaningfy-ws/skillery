# lean-shaping-planning: delivery findings and the skillery-lead bot (2026-12-16)

Temporary notes. Not in the repository. Sources: `orca automations list|show|runs`, `gh pr list`,
`git log origin/develop`, the change folders on `origin/develop` (d8d2b590). "Verified" = read in a
file or command output; "Inferred" = my reading, not run.

## 1. How the EPIC was executed

| Step | Who | Evidence |
|---|---|---|
| Shape and plan in one session; PR #611 | manual session (this one) | commit 03476055 |
| #611 opened | bot, "Plan shaped EPICs" run 29 | stopped: PLAN already gated; "merging is for you" |
| #611 merged | bot, "Next stage after merge" run 60 | stood back: a manual session was already delivering |
| Stage 1 (tasks 1.1 to 1.4), PR #612 | manual session | review found a Critical (D-14), fixed |
| #612 merged | bot run 61 | started the stage 2 coordinator on `feature/lean-shaping-planning`, overriding the hand-over's `-stage-2` branch |
| Stage 2, PR #614 | bot's coordinator | small stage, review skipped, checker pass |
| #614 merged | bot run 62 | started stage 3 (session "Lean-shaping-planning stage 3 delivery") |
| CI failures, runs 53 to 57 | bot, "Fix failed CI" | each time no action: failures were on merged PRs or on `develop` |

Verified: the hand-off works. A stage merge plus a valid `handover.md` starts the next stage in a fresh
session, with no second coordinator.

## 2. Divergences found

1. **Branch rule lives only in the bot's prompt** (one `feature/<id>` branch and worktree per EPIC, no
   `--delete-branch`). The skills do not say it. The manual session made a branch and a worktree per
   stage; the bot overrode the hand-over's branch name. Owner: `branch-discipline` (not yet delivered).
2. **`develop` is red, and a hole in the method causes it.** `tools/roadmap/derive.py:443`
   (`handover_state`) reads each change's `handover.md`. The method commits the note after the full
   gates and `merge-ready.sh` lets a note-only commit through. So the note makes the generated roadmap
   stale: `test_committed_html_page_is_fresh` passes at dc5dafe1 and fails at c8228c68 (my hand-over).
   Verified by running it. Under `merge-on: local-gates` CI is advisory, so it merged anyway.
   Stage 2's hand-over did the same. Nobody owns it: "Fix failed CI" acts only on open stage PRs.
3. **Two homes for coordinator rules:** skills (generic) and three Orca automation prompts (branch rule,
   acceptance report, "name `openspec/changes/<id>` in every PR body"). The doc says the prompts are
   "reconstructed, not verified" (`docs/environment/orca-bot.md`).

## 3. What the bot cannot do today: start a planned EPIC by itself

The three automations (verified, `orca automations show`): "Fix failed CI on a stage PR",
"Next stage after merge" (on `pr_merged` containing `openspec/changes/`), "Plan shaped EPICs"
(on `pr_opened` containing `EPIC`, from the owner).

Gaps, for "a complete planned EPIC lands in develop, is on the roadmap, its dependencies are fulfilled":

- **G1. Nobody merges a plan PR that already holds a gated PLAN.** Run 29 stopped for this. The
  planner path merges only plans its own workers made, after an order decision. After
  `lean-shaping-planning` (one session shapes and plans) this is the normal case. The PR then
  waits for a person, and "Next stage after merge" never fires.
- **G2. The bot reads prose, not the roadmap.** It never consults `openspec/roadmap.yaml`: not that the
  EPIC is listed, not that its group is active or deferred. The roadmap tool already derives `ready`
  (gated and every `starts_after` finished, `derive.py:482`), and INV-5 keeps the yaml and each
  proposal's `Starts after:` line equal, but `ready` is only shown on the page. There is no
  `--ready --json` the bot can call.
- **G3. Several dependencies.** Trigger (1) looks for proposals whose first lines say
  `Starts after: <id> archived`. Real proposals write `**Starts after:** \`a\` archived and \`b\` archived`
  (`dependency-lint`, `orca-binding`), and the prompt never says to check the others. Inferred from the
  prompt text; not run.
- **G4. Red `develop` and the hand-over hole (section 2.2)** need an owner and a fix, or every later
  stage starts on a red base. `orca-binding` DEC-7 would refuse to start on one.
- **G5. No claim.** "Never start a second coordinator" rests on judgement (run 60 stood back because it
  noticed a session). `branch-discipline` DEC-13 adds the claim; not delivered.
- **G6. The "Plan shaped EPICs" prompt assumes two sessions** (shape PR, then a planning worker).
  `lean-shaping-planning` makes it one, so that worker is redundant. The prompt is installed by the
  owner; no agent edits it (`branch-discipline` no-go).
- **G7. Local only.** The automations run on this machine (`host: self`); nothing runs when Orca is
  closed, and nothing finds an EPIC that stalled. `orca-binding`'s stall sweep targets that.

## 4. Open EPICs that touch this

| EPIC | State | What it covers | What it leaves |
|---|---|---|---|
| `branch-discipline` | LARGE, gated 9.2, no stage yet | branch rule out of the prompt (DEC-7), claim and census (DEC-13), one branch per EPIC | **No-go (verified, proposal line 189): "No bot that takes EPICs from the roadmap and delivers them stage by stage. That is a later EPIC the owner will specify, after `orca-binding`."** |
| `orca-binding` | LARGE, gated 9.0, starts after `workflow-contract` and `agent-contract` archived | scheduled precheck, claim, stall sweep that "starts an eligible EPIC nothing is writing on", with caps | chooses a schedule over the live `pr_merged` bot (DEC-5, DEC-14); I did not read how it defines "eligible" (`design.md#d-9`); blocked behind two EPICs |
| `roadmap-dates`, `roadmap-status-label` | planned | dates and a label on the roadmap | not the bot (not read in depth) |
| `epic-portfolio-review` | local unpushed commit 1ab93eaf | merges and defers open EPICs | not the bot |
| `lean-shaping-planning` | stage 3 running | one-session shape and plan | creates G1 and G6 as a side effect |

Answer: no open EPIC plans it. The owner reserved it as "a later EPIC, after `orca-binding`".
`orca-binding` covers part of G5 and G7.

## 5. Suggested shape of that later EPIC (a proposal, not decided)

1. `python -m tools.roadmap --ready --json`: the list of EPICs that are gated, listed in an active
   group, and whose `starts_after` are all archived. The bot calls it; it parses no prose (G2, G3).
2. A rule for a plan PR: gated PLAN, signed closing round, local gates green, so the bot merges it (G1).
3. The hand-over commit runs `make roadmap`, or `merge-ready.sh` refuses a stale roadmap (G4). This one
   is small and can be fixed now, independently.
4. The shorter prompts and `SOUL.md` lines in `docs/environment/orca-bot.md`; the owner installs them (G6).
5. Start after `branch-discipline` (claim) and `orca-binding`, or fold into the latter.
