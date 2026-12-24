## MODIFIED Requirements

### Requirement: The bot's hooks have a stable home and a recorded binding
The bot's `.claude/settings.json` SHALL call the two scripts through a command that resolves the newest
installed `meaningfy-building` version at each run, so that a plugin update needs no settings edit.
`docs/development/orca-bot.md` SHALL record the bot's `SOUL.md`, its settings and hooks block, its app
settings and connectors, and the three automations as `orca automations create` commands, with no
secret, and SHALL say how to re-create the settings file (DEC-7, D-5, D-7).

#### Scenario: A plugin update
- **WHEN** a newer `meaningfy-building` version is installed beside the old one
- **THEN** the next hook run executes the newer version's script without a settings change

### Requirement: One Roadmap lead automation replaces two
`docs/development/orca-bot.md` SHALL ship one automation, "Roadmap lead", with two triggers:
`github.pr_merged` on `develop` and an hourly tick. Both SHALL use the same precheck and the same
prompt, and SHALL replace "Next stage after merge" and "Plan shaped EPICs". "Fix failed CI on a stage
PR" SHALL stay (DEC-6, D-7).

#### Scenario: The owner reads the install page
- **WHEN** the owner reads `docs/development/orca-bot.md`
- **THEN** it lists "Roadmap lead" with the merge and tick triggers and does not list "Next stage after merge" or "Plan shaped EPICs"

#### Scenario: The renderer prints both triggers
- **WHEN** `lead-automation.py` runs
- **THEN** it prints one `orca automations create` per trigger with the same name stem, prompt and precheck, and runs none

#### Scenario: The base filter depends on L-4
- **WHEN** spike check L-4 (`pr_merged` filters on the base branch) is verified, or refuted
- **THEN** the rendered `github.pr_merged` command carries the base filter if verified, and omits it if refuted, leaving the precheck to guard the base
