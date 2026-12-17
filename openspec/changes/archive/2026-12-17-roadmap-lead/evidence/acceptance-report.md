# Acceptance report: roadmap-lead

Written 2026-12-17 for the owner. Skillery is the catalogue of skills this repository holds; an EPIC
is one planned piece of work; the lead is the automated session that delivers an EPIC; Orca is the
tool that runs those sessions.

## 1 In short

Until now the lead could only start the next stage of an EPIC already under way. Nobody started a
new, planned EPIC, it read prose pages instead of the roadmap file, two sessions could write the same
EPIC, a stalled EPIC was never noticed, and branches and worktrees piled up (15 on 2026-12-16).
Now the roadmap file (`openspec/roadmap.yaml`) is the one work queue. Once you mark a planned EPIC's
pull request ready, the lead merges it, runs every stage and stops at the acceptance report, which
only you accept. One claim per worktree stops two sessions meeting, an hourly check resumes stalled
work, deferred or waiting EPICs never start, and a close-out removes finished branches.

## 2 What was done

- **Planning, #627:** the EPIC and its plan, merged from three earlier EPICs (`orca-binding`,
  `branch-discipline`, the acceptance-report row).
- **Stage 1, #631:** the branch lifecycle page (one EPIC, one branch, one worktree) and branch-prefix fixes.
- **Stage 2, #634:** the branch census (`make branches`, lists stray branches) and the worktree claim.
- **Stage 3, #636:** `python -m tools.roadmap next`, which prints what may start, in roadmap order.
- **Stage 4, #637:** the lead's loop and its precheck script, which refuses unsafe starts.
- **Stage 5, #638:** the close-out of archived EPICs, and the acceptance report moved into the close.
- **Stage 6, #649:** a worktree setup script and a merge driver that stops roadmap pages conflicting.
- **Stage 7, #653:** the page for installing the bot (`docs/environment/orca-bot.md`), the automation
  renderer, the six manual scenarios, the branch-placement rule, and a changelog line.

## 3 How it was done

Seven stages, each one pull request, each with local gates (`make validate`) green before merge.
From stage 4 on, a reviewer read each large stage; the two stages that touch git deletion and
subprocesses also had an adversarial tester. Critical findings were fixed in their stage (for example a fork
pull request that could run code on the lead's host, a cap bypass, a detached worktree removed with
unsaved commits, a push after fetch deleted). Findings below Critical sit "under the floor" in
`evidence/decisions-log.md` (D-13, D-18, D-23, D-29, D-32).

## 4 Decisions to vet

1. **D-9:** Orca puts worktrees in its own folder, so rule P-0012 now says one place per tool
   (Orca's folder for Orca, `.worktrees/` otherwise). Consequence: two places to look. Recommend: accept.
2. **D-25:** git 2.43 ignores files a merge hook stages, so the roadmap merge fix uses three hooks
   and rewrites the merge commit in place. Consequence: more moving parts. Recommend: accept.
3. **D-30:** the "setup command" requirement is met by the install page naming `make worktree-setup`,
   since that setting lives in Orca, not the repository. Recommend: accept.
4. **D-31:** the demo was split: stage 7 shipped the record table, this close runs what a session can.
   Recommend: accept.
5. **D-32 and earlier:** about 30 minor findings left unfixed (for example, a hostile claim file can
   crash `take`; a squash-merged archive needs a person to delete one remote branch). Recommend:
   one follow-up issue.

## 5 Demo and assessment

The EPIC delivers a use case, and at this size the demo is mandatory. The six manual scenarios
(`tests/features/roadmap-lead.feature`) need your Orca with the released plugins installed, which no
session can set up, so **none was run in Orca**. What a session could run, 2026-12-17, skillery 4.1.3:

- `python -m tools.roadmap next` printed `roadmap-lead close - close` (this EPIC, waiting for you),
  two ready EPICs and one next stage; no deferred or waiting EPIC appeared (scenario 4, partly).
- 247 tests passed: queue, precheck, claim, merge-ready, automation renderer and census.
- `make branches` reported its findings (scenario 6's second line, not the session start).

| Scenario | Result | Date | Versions (Orca, skillery) |
|---|---|---|---|
| A ready plan pull request merges and stage 1 starts | not run (needs Orca) | | |
| A red plan pull request goes back to draft | not run (unit tests only) | | |
| A stall resumes at the tick | not run (unit tests only) | | |
| A deferred EPIC never starts | partly: `next` omits deferred EPICs | 2026-12-17 | none, 4.1.3 |
| A stop leaves a draft pull request and an answer resumes it | not run | | |
| The session start shows the census line | not run (`make branches` only) | | |

**Assessment against "Succeeds when":** the code and tests support it, and the stages of this EPIC
ran under the new method, but "from marked ready to the report with no prompt" is unproven until you
install the bot and run scenario 1. I recommend accepting only after that run, or accepting with it
as a named follow-up.

## 6 Measurements

No measure defined in the plan.

## 7 Left open

- The unproven chain above; the owner must install the bot (RISK-8: it acts as your GitHub account).
- Unverified: Orca's response to precheck exit 2 (D-32 item 2).
- Follow-ups: the minor findings of section 4; `roadmap-dates` and `orca-workers` EPICs wait.

## 8 Your answer

Reply `accept roadmap-lead` or `reject roadmap-lead: <what is wrong>`.
