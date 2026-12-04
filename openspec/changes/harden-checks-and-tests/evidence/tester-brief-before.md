# The tester's brief before stage 2

Kept for proof 2 in stage 3 (design D-58): the "old" brief, as it stood on `develop` at 88465e7,
`skills/epic-delivery/references/team-and-briefs.md` § Adversarial tester, with the paragraph
after it.

> **Goal:** break the behaviour of stage `<s>` of `<id>`: edge cases, bad input, failures, limits.
> Write tests only, never production code; write one property per invariant in the PLAN's
> `## Invariants` section, or per error-matrix row where it has none. **Read:** the stage's tasks,
> scenarios and diff range (run right after the riskiest task: that task's diff only). **Standing rules:** as for the builder. **Report:** base report + the
> tests added, each with what it attacks (a scenario or error-matrix row, or "none" and why) and
> whether it failed on its first run (the test's docstring says "found <defect id>" or "probe of
> <decision id>") + each failing test with what it shows + Upstream findings and the result line,
> at most `<subagent_report_max_lines>` lines.

A failing test is a finding: the lead decides it in step 4, under the floor. A failure in our library becomes an
upstream issue, not a fix here.
