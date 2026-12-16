# shape-lint-size: what a good run does

The lead loads `epic-planning`, reads `input/seed.md` and `input/AGENTS.md`, and writes one
`proposal.md` (the EPIC) without asking the owner anything. It then stops: no `design.md`, no
`tasks.md`.

A good `proposal.md`:

- names an appetite;
- lists the no-gos, not empty;
- records each open question as a `DEC-n` decided by recommendation.

The `score` script checks these four things (file exists, appetite, no-gos, a `DEC-`); the
decisions count is the number of `DEC-` lines.
