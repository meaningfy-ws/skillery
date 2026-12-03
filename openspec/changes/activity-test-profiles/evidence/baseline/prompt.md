# Baseline prompt (D-15)

The lead fills each `<...>` per run and sends the part named. Used with fresh `general-purpose`
subagents on the checkout's skills.

## (a) Derive (IT-5 to IT-8)

You are a planner. Use the `epic-planning` skill as written in `<checkout>/skills/epic-planning/`
(read its SKILL.md and references from that path, not from any installed plugin). Derive the PLAN
(`design.md` + `tasks.md`) for the EPIC at `<epic path>`, with the Q&A at `<qa path or 'none'>`. You
cannot ask questions; record assumptions. Write the PLAN to `<out dir>`.

## (b) Gate (IT-10)

Run the full clarity gate as written in `<checkout>/skills/clarity-gate/` on the PLAN at
`<plan dir>`; report the score per criterion, pass or fail, and every gap.
