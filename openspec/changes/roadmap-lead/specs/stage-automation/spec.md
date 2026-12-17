## ADDED Requirements

### Requirement: One Roadmap lead automation replaces two
`docs/environment/orca-bot.md` SHALL ship one automation, "Roadmap lead", with two triggers:
`github.pr_merged` on `develop` and an hourly tick. Both SHALL use the same precheck and the same
prompt, and SHALL replace "Next stage after merge" and "Plan shaped EPICs". "Fix failed CI on a stage
PR" SHALL stay (DEC-6, D-7).

#### Scenario: The owner reads the install page
- **WHEN** the owner reads `docs/environment/orca-bot.md`
- **THEN** it lists "Roadmap lead" with the merge and tick triggers and does not list "Next stage after merge" or "Plan shaped EPICs"

#### Scenario: The renderer prints both triggers
- **WHEN** `lead-automation.py` runs
- **THEN** it prints one `orca automations create` per trigger with the same name stem, prompt and precheck, and runs none

#### Scenario: The base filter depends on L-4
- **WHEN** spike check L-4 (`pr_merged` filters on the base branch) is verified, or refuted
- **THEN** the rendered `github.pr_merged` command carries the base filter if verified, and omits it if refuted, leaving the precheck to guard the base

### Requirement: The prompt points to the skill
The prompt SHALL be `Act as the roadmap lead: follow skills/epic-delivery/references/roadmap-lead.md;
unattended run.`, carrying no branch or worktree rule beyond pointers to `meaningfy-git-workflow`; the
owner installs it and no agent edits the bot (DEC-11, D-7).

#### Scenario: The prompt text
- **WHEN** the rendered prompt is read
- **THEN** it names `roadmap-lead.md` and states no prefix, location or deletion rule

### Requirement: Every starter claims first
Every starter, whether the merge event, the tick or a manual Prompt, SHALL take the worktree claim
before its first write (the event and the tick after the precheck) and stop when another session
holds it (DEC-7, INV-2).

#### Scenario: A merge event and a tick together
- **WHEN** both pass the precheck at once
- **THEN** one takes the claim and the other ends naming the holder

### Requirement: The session start shows the census line
At the first prompt of a bot session started by a merge event, the stage feed SHALL print one census
line after the hand-over text: `branches: clean`, or the number of findings and `run make branches`.
A census that cannot run SHALL add one `stage-feed: <reason>` line on stderr and print nothing else
(`branch-discipline` DEC-3, D-7).

#### Scenario: A merge event with strays
- **WHEN** a merge-event prompt arrives and the census finds two strays
- **THEN** the feed prints the hand-over text, if any, and then `branches: 2 findings, run make branches`

#### Scenario: A merge event that is not a stage
- **WHEN** a merge-event prompt arrives for a pull request that is not a stage PR
- **THEN** the feed prints only the census line
