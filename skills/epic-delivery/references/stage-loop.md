# The stage loop in detail

The six steps of a stage and the ledger that gives every check one moment and one owner. The
review set of each appetite is in
[`epic-delivery.workflow.json`](../assets/workflows/epic-delivery.workflow.json).

## The steps

1. **Prepare.**
   - **Is there a roadmap lead?** An interactive session looks before it claims for an unattended lead
     of this repository: an enabled entry of `orca automations list --json`, or a script named in
     `crontab -l`, whose prompt says "Act as the roadmap lead" and names the repository or its
     checkout; or a line in `AGENTS.md`. A missing command counts as none. Where one runs, the session
     says so and asks once, unless the developer already chose: hand the stage over (recommended: the
     next tick takes it, or `orca automations run <id>` now, and this session ends), or lead it here.
   - **A hold.** While a change under the note's `## Held until` is not archived, no stage starts:
     the session names it and ends.
   - **Claim first.** Before any write the lead takes the worktree's claim, `worktree_claim.py take
     stage --task <n.m>`, and releases it before the merge command of step 6 (`meaningfy-git-workflow`,
     `references/branch-lifecycle.md`, *One writer per worktree*). A refused claim ends the session
     in one line naming the holder.
   - Every change the stage needs in one of our libraries is merged upstream and the lock is
     refreshed. A missing one blocks the stage ([`dependencies.md`](dependencies.md)).
   - Every external-library decision the stage needs is recorded in `design.md`.
   - **Branch.** The lead checks `git branch --show-current` against the note's branch and switches
     if it differs (a stop if the session holds uncommitted work). Stage 1 runs
     `git switch -c <branch> origin/develop` in the EPIC's worktree and re-reads the PLAN against
     the archived `design.md` and the *Delivery decisions* of its `evidence/decisions-log.md` of any EPIC it starts after that was archived
     after the PLAN was gated: a change inside the PLAN is a `D-n`, one that breaks the bet a stop.
     Stage n>1 runs `git fetch origin && git merge --ff-only origin/develop`; when it refuses, rebase
     onto `origin/develop`. In a repository that squashes, `git switch -C <branch> origin/develop`
     (every commit is merged, the note last, except a pushed *Standing acceptance* line, which the
     lead cherry-picks back). The resync after a stage merge and the stop on a
     commit outside a PR are `meaningfy-git-workflow`'s (`references/branch-lifecycle.md`, *The EPIC
     branch*).
   - **Merge policy.** The lead searches `AGENTS.md` and the repository's rules once for `merge-on:`
     and `ci-lanes:` (`- **Merge policy:** merge-on: local-gates; ci-lanes: partial`) and writes both
     values in the PR body. No parser. A missing `merge-on` is `local-gates`, a missing `ci-lanes` is
     `partial`. A value outside the list is the default, and the developer is told it is not one of
     the allowed values. Two places that disagree: use `ci` and report the disagreement with both
     places named. `local-gates` with `all`: tell the developer `all` has no effect.
   - **Setup check.** Where the `Makefile` has `check-setup`, the lead runs it in stage 1, and again
     in a stage whose sync changed the `QUALITY_VERSION` line (`git diff` of the sync on `Makefile`);
     its lines go to the PR body as follow-ups, asking nobody. Without the target, one line says so
     (`assurance-profile`).
   - The lead runs no `impact` and no `detect_changes` at stage start. Each task's impact lines
     (at most ten) were pasted into `tasks.md` at planning; the lead copies a task's lines into
     that task's brief. A HIGH or CRITICAL line splits the task: the lead records the split as a
     `D-n` and briefs the parts, without asking.
   - **Seed.** Before the briefs, the lead starts the repository's seed target
     (`make test-seed`) in the background, only where a builder will run the selection: with no
     builder, or no seed target, it does not seed. It seeds again after it syncs the environment.
   - **Security surface**, judged in every stage: the diff touches access control, input parsing at
     a trust boundary, secrets, a subprocess, or serving files. The PR body gets one line,
     `security surface: yes, <reason>` or `security surface: no, <reason>`; the checker tests it
     against the diff. No `security` lens run is added for it: the tester covers it.
   - **Tester condition** (defined here only; the tester is opt-in): from MEDIUM up, the stage
     touches a security surface, or it changed code and either a PLAN `## Invariants` row for it
     has a *Test* cell starting `tester`, or the lead records a `D-n` asking for it. A PLAN with no
     `## Invariants` section has the tester on every stage from LARGE up, and below that only on a
     security surface. Otherwise none runs. The PR body gets `tester: yes, <INV-n, D-n or security
     surface>` or `tester: no, <reason>`. When the surface makes it hold, the tester's brief carries
     the security checklist of the `security` lens's region and asks for the attacks as tests.
   - **Small-stage count**, for appetites whose workflow file has a `small_stage`: the lead sums the
     added column of `git diff --numstat <mb>...HEAD`, `<mb>` the merge base with the PR's base
     branch, over the paths outside the folders of `small_stage.exclude`; a binary file counts 0.
     The stage has no review run when it is not the last build stage, has no recorded risk and no
     security surface, and its count is at most `max_added_lines`; the checker still runs. The PR
     body gets the count, the command and, when skipped, `review: skipped (small stage)`. The
     lead's count rules over the navigator's, which only shows the allowance.
   - **Riskiest task** (LARGE and up, when the tester condition holds): the lead names the stage's
     riskiest task in Prepare, the task that adds an invariant, a write order, concurrent writes or
     a security boundary, and records it with the tester line (`riskiest: T-n, <why>`). The tester
     runs right after that task's commit (step 2).
   - A stage risk not in the PLAN's `RISK-` rows is recorded as a `D-n`.
   - Scenarios: the developer is not asked to sign them off (R-0033); the traceability check and
     the acceptance demo see a scenario changed in building.
2. **Build.**
   - Builders and reviewers run no GitNexus tool; the brief carries the task's impact lines, and
     the `design` lens takes the blast radius from the brief. The lead runs no `impact` or
     `detect_changes` before the stage commit. A new impact run happens only when a task's scope
     moves, never per edit or per lens.
   - One task of `tasks.md` per brief, except a bundle: `tasks.md` marks a small task with a
     trailing `· small <n>` (`n` the estimated added lines outside tests and docs), and the lead
     sends consecutive marked tasks of a stage to one builder while the sum of `n` stays within
     `small_stage.max_added_lines` of the workflow file. The riskiest task and any unmarked task keep
     their own builder. The bundle's report has one section per task, and the lead commits one
     commit per task. A brief that runs past
     `task_target_minutes` or `task_target_tool_calls` (`guardrails`
     `assets/session-thresholds.json`) is noted under *Done* in `handover.md`, never under *Open*; nothing stops the
     builder mid-run.
   - Builders take the tasks one at a time, test-first. Parallel builders only on disjoint files;
     otherwise one after another, or in separate worktrees. Parallel builders in one worktree give one
     test run per stage, with a failure found later (builders one after another keep their gate); separate worktrees give each task its gate, each with its
     own environment and selection data. The riskiest task named in Prepare, and a task the lead
     records as needing early feedback (a `D-n`), get their own worktree. The brief says which. A
     builder in its own worktree works on a task branch whose names, child worktree and PR into the
     EPIC's branch are `meaningfy-git-workflow`'s (`references/branch-lifecycle.md`, *Task branches
     and their PR*).
   - The builder also updates the docs its task changed. There is no separate writer.
   - While a task is in progress the builder runs only narrow checks: the edited test file and
     lint, never a lane or a folder.
   - Before it reports, the builder runs the project's task gate once: the tests the change selects
     plus the non-test checks (lint, types, architecture, docs); without a selection, the test files
     the task edited or added plus the non-test checks. The project's `AGENTS.md` may name another.
     The full gates run at Challenge. Builders that run in parallel in one worktree run their narrow
     checks and the non-test checks only; the full gates at Challenge run the stage's tests once.
     A check is re-run only when its result is uncertain (`test-strategy`, *When a check runs*) (rungs: test-strategy references/software.md, The gate ladder).
   - The builder reports every gate run with the *implementing* fields (`guardrails`
     `references/subagent-reports.md`).
   - The lead reads `git diff --stat` and the report only (the verifier reads the fix diff, the accepted findings and the brief items, and the full stage diff only where no review run took place), reads the upstream findings and files the issues they call for,
     and commits the task. Within the stage, once its context passes `compact_offer_tokens` it compacts at the next
     safe point, after a commit (`guardrails` §6). It re-runs a gate only on a trigger, and names it in the
     commit body (`Re-run: T1, <reason>`):
     - **T1** the report lacks a field, or contradicts the diff: tests added but the count
       unchanged; exit 0 with failures listed; no gate for a file type the diff touches; a heavy lane
       or a denied wait shown in it, also where no hook denies it. The lead
       returns the report for the missing field or log path, and re-runs tests only when the log is
       missing or the diff puts the outcome in doubt; non-test checks may be re-run. Example: a
       builder reports `exit 0, 41 passed`, the diff adds two tests and the previous count was 41;
       the commit body reads `Re-run: T1, count unchanged after two added tests`. A one-space
       formatting fix after a green gate puts nothing in doubt: no test re-runs.
     - **T2** parallel builders touched a shared file. The lead runs only the tests that file
       selects (the project's selection on that file, or the tests that import it), unqueued.
     - **T3** the lead's full-gates run after a fix round (step 4). It does not run under
       `merge-on: ci` with `ci-lanes: all`; under `local-gates` it runs when the fix changed code.
   - **Tester after the riskiest task** (LARGE and up, tester condition holds): right after the
     commit of the task Prepare named, the lead runs the tester on that task's diff only (the
     task's commit range), while the builder's context is fresh. Its findings wait for step 4 and
     are decided there with the others, grouped by `file:line`. A Critical one that blocks the
     next task is the exception: the lead sends a fixer before the next brief.
3. **Challenge.**
   - The lead runs the full gates once, unless the last task's report ran them on the commit that
     is the PR's head (same check, same code), through `skills/epic-delivery/scripts/quiet-gate.sh
     .gates/<stage>.log <full-gates command>`, and reads the verdict line only. It records the report, the *implementing* fields,
     in the PR body and opens the PR. The body states `suppressions: <n>` from the integrity
     guard's last line.
   - **Epic end.** At the last build stage the workflow file's epic-end set takes the place of the
     stage's own run, over this input: the stage's own diff; the files listed by at least two of the
     EPIC's PRs, the open one included (`for n in <prs>; do gh pr diff $n --name-only; done | sort
     | uniq -d`, the PRs named in the hand-over note); the full diff of each skipped stage; the
     changed docs; the spec deltas; the accepted findings of earlier stages. A one-stage EPIC has
     only this set, over its whole diff. The PR body lists the input. A recorded risk from LARGE up
     gives the deep review instead, over the same input.
   - Then, in parallel: the appetite's review set (the workflow file; `SKILL.md`, *Review sets*)
     and the tester on its condition. From LARGE up, where the tester already ran after the
     riskiest task (step 2), it runs here again only if the rest of the stage still meets the
     condition; otherwise its first run is the stage's only one.
   - **Parallel spawns:** the lead sends independent spawns in one message: the reviewers of a
     stage, and builders on disjoint files.
   - Reviewers are read-only. They read the gate report in the PR body and never re-run the suite;
     a missing or red run is a finding. Each report ends with its result line.
4. **Decide and fix.**
   - Before the fix round the lead checks that `git status` is clean; an edit made by a reviewer
     is discarded and reported.
   - The lead groups the findings of all reviewers and the tester by `file:line` first: one
     defect raised by several lenses is one decision, at the highest severity any lens gave it.
   - **The floor:** only a Critical finding (`meaningfy-code-review`'s scale) is fixed. The rest
     are rejected "under the floor", one line each in the EPIC's one follow-up issue, which
     `## Delivery decisions` of `evidence/decisions-log.md` links and later stages add to (the
     lines stay there where no issue can be opened); the PR body gives their number. A tester
     test that failed first for one is deleted. A re-label to Critical needs a reason; the label,
     not the lens, decides, and the checker judges it. The developer's option **fix every
     finding** is a `D-n`: every finding the lead accepts is fixed in the one pass, the reviewers'
     briefs say the report cap is lifted, a rejected one is listed with its reason, and the lead's
     result lines carry `critical=<n>`; the option lifts neither the one pass nor the checker.
     Every accepted finding is a fixer brief, one fixer per stage; the lead applies none.
   - Each accepted finding is a logged decision before any code (the Rule of Divergence),
     or an upstream issue when it is our library's. The PR body gets the result lines again, and a
     `role=late` line for each Critical accepted from the tester or CI (`team-and-briefs.md`).
   - **One fix pass:** fixers in one batch, security first, then structure; a fixer re-runs
     only the narrow checks its edit touches and the failing test ids, never the full gates, at most `max_red_runs` red runs (`fixer_max_red_runs`, default 3),
     then stops with a `blocked` report (below); then, only if the fix changed code, the full gates
     once more through `quiet-gate.sh` (T3) and CI; a doc-only or note-only change after the gates
     keeps the verdict, and the `merge-ready.sh` file guard decides (INV-1, INV-2). Under `merge-on: ci` with `ci-lanes: all` there is no T3:
     the lead runs the failing tests, the selected tests and the non-test checks, pushes, and the
     workflow runs on the head commit are the full run, the checker's gate evidence. A red CI run or a
     refused merge is no review round: only that failure is fixed.
   - **After a `blocked` report** the lead sends one fresh fixer briefed with that report, without
     asking. Blocked again on a Critical finding: a stop (`SKILL.md`, *Questions to the
     developer*). Never a third fixer on the same finding; the lead tracks finding ids in the stage's result lines.
     The navigator warns when one subagent runs the full gates more than `fixer_max_red_runs`
     times.
   - A flaky test is quarantined per the testing checklist (`cosmic-python`
     `references/testing-checklist.md`), not chased with re-runs. A project with no quarantine
     marker uses the framework's skip-with-reason plus the issue link.
5. **Check.** From MEDIUM up one fresh verifier (the `verifier` agent running `stage-check`; the
   agent is `verifier`, the role token and the result line stay `checker`, `role=checker`), briefed per `team-and-briefs.md`, runs once, after the fix pass.
   It reads only the fix diff, the accepted findings and the brief items, not the stage's full
   diff: the `correctness` lens carries traceability. Where the stage's review was skipped (small
   stage) it also reads the stage diff. Below MEDIUM the full gates and
   CI, with the single review pass as the four-eyes pass. The checker and the cold reader
   are one run, the checker's, when the stage changed no how-to or tutorial page; when it did, a
   separate cold reader reads that page alone. An unmet item, a disputed re-label or a late tester finding
   is fixed now as a `D-n` (one fixer, one full-gates run, nothing else), without asking; if it
   fails again, a follow-up issue, or a stop when it is Critical. No second fix pass.
6. **Merge.** Within the lead's authority (`SKILL.md`, *Authority*): the lead holds the grant by
   default; only where the developer withdrew it does the developer approve the merge first. The note ([template](../assets/templates/handover.md)) is committed as
   `openspec/changes/<id>/handover.md`, the PR's last commit, with the page `make roadmap` regenerates from it
   in the same commit (`merge-ready.sh` refuses a stale page); a fix after a red check goes before
   it, the note re-committed last, then the command runs again. Never when the PR opens: it
   would merge before the review set and the note. Run one command, in the background, from any
   folder of the repository, after the push. `<n>` is the PR, `<gate-sha>` the commit named in the
   pasted gate result, `<id>` the change, `<scripts>` this skill's `scripts/` folder. The merge
   method (`--merge`) follows the repository. `merge-ready.sh` only reads: it prints the head commit
   that may be merged, and the visible command merges that commit and no other. Under
   `merge-on: ci` (the opt-out):

   ```bash
   sha=$(<scripts>/merge-ready.sh ci <n>) && gh pr merge <n> --match-head-commit "$sha" --merge
   ```

   A stage merge keeps the branch (`meaningfy-git-workflow`, `references/branch-lifecycle.md`,
   *The EPIC branch*); the close-out removes it.

   Under `merge-on: local-gates` (the default), the pasted gate result earns the merge and CI is not waited for:

   ```bash
   sha=$(<scripts>/merge-ready.sh local-gates <n> <gate-sha> <id>) && gh pr merge <n> --match-head-commit "$sha" --admin --merge
   ```

   The script refuses, with the reason, when CI did not pass (`ci`), when a file other than the note
   changed since the gates ran on `<gate-sha>`, or when a review is missing. Under `local-gates` it
   no longer refuses on a red check: it prints one stderr line `ci: green|red|pending|none
   (advisory)`, the PR body records that line, and a red CI later is a follow-up issue, not a block.
   The command's notice is the only wait, never a sleep loop, and a running task's output
   file is never read while it runs. The lead starts the command at most three times; the
   third refusal is a stop (`SKILL.md`, *Questions to the developer*). The merge report says under `local-gates` that CI did
   not run or was not waited for. On a non-zero exit, `gh pr view <n> --json state,mergeStateStatus` and
   `gh pr checks <n>` tell a red check (`ci`), a check not registered or still running, a refused
   merge, or only the local branch left. A check the branch requires holds back `--admin` too: wait with
   `gh pr checks <n> --watch` (with `--required`, for those only; none reported yet: `sleep 20` once first), then start the command again. After a merge of a stage with
   more to build, the lead ends the session and the turn with one line, "stage n merged; start a
   fresh session: <Prompt>" (the note's Prompt), offers no compaction and starts no next Prepare.
   Where Prepare found a roadmap lead, the line is "stage n merged; the roadmap lead takes the next stage".
   After the last build stage, the next session runs [the close](#the-close).

A LARGE EPIC with screens, three stages, runs this way: the scenarios are set at the gate; per
stage, builder tasks, full gates, the PR, then the appetite's review set (a small stage none, the
last stage the epic-end set, a recorded risk the deep review), the UX lens and the tester on its
condition in parallel, the one fix pass, full gates, the checker, the note, the merge, the
one-line advice of a fresh session. After stage 3 the close: the acceptance report with the
mandatory demo, the developer's `accept`, the docs stage when docs are owed (one PR with the LARGE
review set), the archive, the close-out.

## The close

After the last build stage merges, a fresh session runs the close from the note's Prompt (the
`close` item of [`roadmap-lead.md`](roadmap-lead.md)). In this order: the acceptance report, the
developer's answer, the docs stage, the archive, the close-out.

- **Acceptance report.** The lead writes `evidence/acceptance-report.md` on the EPIC's branch,
  commits, pushes and opens the close PR `docs: <id> acceptance report`, its body naming
  `openspec/changes/<id>` and linking the report. It never merges that PR (one exception:
  *Standing acceptance* below) and ends the session: an unanswered close PR keeps the EPIC live. The report is for a reader who has not followed the
  EPIC: plain British English, every id, acronym and file name explained at first use or left out,
  at most two pages, in eight sections:
  1. *In short*: the problem solved and what changed for the people who use it, one paragraph.
  2. *What was done*: each stage in plain words, with its PR link.
  3. *How it was done*: the approach in a few sentences.
  4. *Decisions to vet*: each decision taken by recommendation or in delivery that the developer
     has not validated, one sentence each with its consequence and the lead's recommendation; or
     "none".
  5. *Demo and assessment*: the acceptance demo, by the rule of
     [`verification-validation.md`](verification-validation.md): what was run, what was seen, pass
     or fail against the EPIC's success measure; or why there is no demo.
  6. *Measurements*: the measured value against each target the PLAN defines; or "no measure
     defined".
  7. *Left open*: risks and follow-ups.
  8. *Your answer*: reply `accept <id>` or `reject <id>: <what is wrong>`.
- **`accept <id>`**, the developer's only: the lead adds `evidence/acceptance.md` (what was shown,
  the verdict, the date) to the close PR, merges it after the local gates, then runs the docs
  stage, the archive and the close-out.
- **Standing acceptance** (#707): off unless the owner, in their own message, switches it on for one
  EPIC they name; no setting covers several. The session that gets the message takes the EPIC's claim,
  logs it in that EPIC's `evidence/decisions-log.md` as
  `<date> · standing acceptance · on · <the owner's words>`, commits and pushes the line on
  `feature/<id>` and releases. The last such line rules, `off` withdraws it, and no agent writes one
  unasked. With it on, the lead accepts in the owner's place only when every criterion of the report's
  sections 5 and 6 reads pass, and at least one is there: it adds `evidence/acceptance.md` with what
  was shown, the date and that line quoted as the verdict, says so in section 8, and goes on as after
  `accept <id>`. When the close PR is already open, no later session starts on it, so the session that
  gets the message does this itself before it releases. A criterion that failed, was not run or needs a
  person's eye leaves the close PR open: it waits for the owner's answer, and the lead comments there
  which criterion did not pass and asks for `accept <id>` or `reject <id>: …` (in Orca, also a
  Needs-you item).
- **`reject <id>: …`**: the lead logs the rejection in `evidence/decisions-log.md` and plans a fix
  stage; nothing is archived. A `reject` is also valid before the acceptance report, while a stage PR
  is still open: the lead keeps that PR as a draft (`gh pr ready --undo` when it is ready), clears
  `## Open` of the note, whose Next and Prompt now name the fix stage, and builds the fix on it, with
  no second PR. On that PR the fix stage runs the steps above, except that Prepare neither creates nor syncs the
  branch and Challenge updates the body of that PR instead of opening one. The PR is marked ready just
  before the merge command of step 6. When every stage PR has merged, the fix stage opens its own.
- **Docs stage.** The lead decides at accept. If the EPIC changed a use case, the architecture,
  installation or user-facing behaviour, it loads `technical-writing` first, then writes
  `evidence/docs-owed.md` (the pages owed) during the workflow's *inventory* phase, so the
  documentation workflow sees it. Otherwise it writes "no docs owed" in `evidence/docs-owed.md`
  and archives. As-built that contradicts an ADR is a finding to the lead and the developer
  decides; the page is not edited to match.
- **Archive.** The lead archives the change per `spec-stewardship`; before it, the review-cost
  record, as `session-retrospective`'s *Review cost* says.
- **Close-out.** Once the archive PR has merged, the lead runs `meaningfy-git-workflow`'s
  `scripts/closeout.py <id>` on the main checkout, as its `references/branch-lifecycle.md`
  (*Close-out*) says. A refusal goes to the developer with its reasons; nothing is forced.

In `tasks.md` only the build stages carry checkboxes. The docs stage and the close are plain lines
under their own headings, with no checkbox; the documentation workflow tracks the docs stage. The
navigator places the session in `accept` once every build box is ticked; while the lead has
`technical-writing` loaded mid-build it places it in *documentation*, and loading `epic-delivery`
or `openspec-apply-change` switches back. What it shows and refuses is in
`docs/modules/ROOT/pages/bundles/meaningfy-navigator/navigator.adoc`.

## The check ledger

Every check of a delivery, its one moment and its one owner. No phase of the workflow file repeats
a row.

| Check | Moment | Owner | Re-run only when |
|---|---|---|---|
| Clarity gate (scored once, then a gap check; one unscored pass at `TINY`) | In shaping, before the epic session | Planner; the developer decides gaps | The PLAN is revised (`epic-planning`, step 8) |
| Impact (GitNexus) | At planning: each task's impact lines (≤ 10) pasted into `tasks.md`; the lead copies them into the brief; no run at stage start or before the stage commit | Planner | A task's scope moves |
| Narrow checks (the edited test file, lint) | While a task is in progress | Builder | Each edit |
| Task gate | Once per task, before the report; builders in parallel in one worktree run its non-test part only | Builder | T1, T2 (lead), tests only when the outcome is in doubt |
| Setup check | Prepare of stage 1 | Lead | the pin changes |
| Integrity guard (`assurance-profile`) | Task gate and full gates, in CHECKS from Standard | Builder, lead; the checker runs it | — |
| Diff reading | Each task, before its commit | Lead | — |
| Full gates | Once per stage before the PR (skipped only if the last report ran them on the PR's head commit); once after the fix pass, only if it changed code (not under `ci-lanes: all` with `merge-on: ci`: CI is it) | Lead | T3 is the second |
| Review set of the appetite (incl. `correctness` doc agreement, `meaningfy-code-review`) | Once per stage on the PR, none for a small stage | Reviewers | — |
| Adversarial tester | On its opt-in condition (Prepare, a security surface included): MEDIUM once per stage, at Challenge; LARGE and up right after the riskiest task's commit, and at Challenge again only if the rest of the stage still meets the condition; a Critical finding that blocks the next task goes to a fixer before the next brief | Tester | Mapped per invariant in its report |
| Mutation on changed code, Critical tier (`assurance-profile`), read per `test-suite-care` `references/measuring.md` | In the tester's run right after the riskiest task's commit; MEDIUM: only by a `D-n` | Tester; the lead reads every row and decides the open ones | — |
| Floor and fix pass; failing tests | Once per stage; failing tests after a red run, at most `max_red_runs` | Lead (floor), fixer | — |
| Checker, the verifier from MEDIUM up (also the cold reader when no how-to or tutorial page changed) | Once per stage, after the fix pass; reads the fix diff, accepted findings and brief items (also the stage diff when review was skipped) | Checker | — (unmet → one fix as a `D-n`) |
| Evidence before a claim (`verification-before-completion`) | Before the lead reports a stage done: the T3 or CI report (under `ci-lanes: all`, the CI runs) on the head commit, no new run | Lead | — |
| Cold reader (separate agent) | A how-to or tutorial changed in a stage; every task-oriented page of the docs stage | Cold reader | The page changed again |
| CI | Each push | CI | — |
| Acceptance demo or skip record | The close, in the acceptance report | Developer | Rejection → fix stage |
| Docs-stage verify (snippets, docs gate) | Docs stage | Builder | — |
| `openspec validate --strict` | Archive | Lead | — |
