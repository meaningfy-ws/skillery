## ADDED Requirements

### Requirement: The bot's session start shows the census line

At the first prompt of a bot session started by a merge event, the stage feed SHALL print one census
line after the hand-over text: `branches: clean`, or the number of findings and `run make branches`.
A census that cannot run SHALL add one `stage-feed: <reason>` line on stderr and print nothing else
(DEC-3).

#### Scenario: A merge event with strays

- **WHEN** a merge-event prompt arrives and the census finds two strays
- **THEN** the feed prints the hand-over text, if any, and then the line `branches: 2 findings, run make branches`

#### Scenario: A merge event that is not a stage

- **WHEN** a merge-event prompt arrives for a pull request that is not a stage PR
- **THEN** the feed prints only the census line

### Requirement: The bot's branch rule lives in the skill

The bot's prompt SHALL carry no branch or worktree rule beyond a pointer to `meaningfy-git-workflow`;
`docs/environment/orca-bot.md` SHALL ship the shorter prompt and the `SOUL.md` lines for the owner to
install (DEC-7).

#### Scenario: The owner installs the prompt

- **WHEN** the owner reads `docs/environment/orca-bot.md`
- **THEN** the prompt text names `meaningfy-git-workflow` for branches and worktrees and states no prefix, location or deletion rule

### Requirement: Bot sessions claim first and wake only on a shaping PR

The bot's planner and stage sessions SHALL take the worktree claim before their first write and stop
when another session holds it. The "Plan shaped EPICs" automation shipped in
`docs/environment/orca-bot.md` SHALL wake only on a pull request titled `docs: shape the`, which a
shaping session opens last, after releasing its claim (DEC-13).

#### Scenario: A PR that only mentions an EPIC
- **WHEN** a pull request titled `fix: …` whose body mentions "EPIC" is opened
- **THEN** the shipped automation filter does not match it

#### Scenario: A shaping PR
- **WHEN** a shaping session commits, pushes, releases its claim and then opens `docs: shape the x EPIC`
- **THEN** the filter matches and the planner takes the free claim
