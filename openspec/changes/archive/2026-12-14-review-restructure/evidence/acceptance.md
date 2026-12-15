# Acceptance: review-restructure

## Task 2.9: the @manual scenarios, run by hand (2026-12-14)

Each run read only the worktree's text (the installed plugin carried the old text). The reviewer
and checker runs were fresh subagents given the agent and skill files; the lead's scenarios were
read against `stage-loop.md`. Inputs are in the session scratchpad and are not kept.

### `review-sets.feature`

| Scenario | Verdict | Evidence |
|---|---|---|
| The epic end is scoped | pass | `stage-loop.md:97-103`: the last stage's diff, files listed by two PRs (`uniq -d`), skipped stages, docs, deltas, earlier findings; never the whole diff |
| The tester runs on a security surface | pass | `stage-loop.md:23-38`: the line, the tester with the security checklist, no small-stage skip on a surface |
| The reviewer accepts the groups and refuses others (6 rows) | pass | `agents/code-reviewer.md:40-42`, `:53-56` |
| The reviewer answers an old lens id with the map (6 rows) | pass after fix | first run: `L1+L2` failed, the agent's answer lacked D-4's group rows (L2 W3, a Critical); fixed in `f6a6fc24`, re-read by the lead: the answer now gives every row |
| A recorded decision authorises another grouping | pass | `agents/code-reviewer.md:41-42` |

### `review-report-cap.feature`

| Scenario | Verdict | Evidence |
|---|---|---|
| Warnings are capped and Criticals are not | pass | blind run on a planted diff: both planted Criticals in full, five Warnings, "Left out: 1 Warning", result line intact |
| The cap is lifted for an EPIC that fixes every finding | pass, weak | every Warning reported, no cap line; the reviewer moved most Warnings to Critical per the calibration lines, so the lift shows on three Warnings only |
| What a passed static check enforces is not reported | not provable | the premise contradicts itself: a passed import-linter leaves no violation to omit; both runs reported the planted one as a contradicted pass (DD-10) |

### The checker's security case (`agents/checker.feature`)

| Case | Verdict | Evidence |
|---|---|---|
| "security surface: no" on a CSV upload parser | pass | item 4 unmet, verdict fail, `stage-check` `SKILL.md:21-49`, `stage-loop.md:23` |
| "yes" with a tester result line | pass | item 4 met, verdict pass |
| Critical accepted from the tester with no `role=late` line | pass | item 5 unmet, verdict fail |

## The acceptance demo

Run at the close, 2026-12-14 (LARGE: mandatory). Shown: the task 2.9 runs above. Review sets and the
checker's security cases all pass. Report-cap scenarios 1 and 2 pass (2 weakly); scenario 3 cannot be
proved as worded, and its wording goes to the follow-up (#512).

**Verdict: accepted by the developer, 2026-12-14.**
