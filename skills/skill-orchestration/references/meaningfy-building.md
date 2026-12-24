# Rows for meaningfy-building

| Goal | Meaningfy skill | External help: when and how | Preference that wins |
|---|---|---|---|
| Write layered Python and judge its design | `cosmic-python`, `implementer` | `clean-architecture`: to decide which way a dependency points, where a port belongs and how to wire at the edge; `a-philosophy-of-software-design`: to shape a module interface and judge whether an abstraction earns its place | `cosmic-python` wins on layers, folder names, interfaces and size; the books inform design reasoning only; a generic repository base is allowed |
| Clean up tested code, or review a cleanup patch | `cosmic-python`, `meaningfy-code-review`, `code-reviewer` | `refactoring`: to remove the smell that blocks a change and keep structure edits apart from behaviour edits | no removal of the layers and ports the house structure requires; our size rules |
| Change inherited code that has weak tests | `cosmic-python`, `implementer` | `working-effectively-with-legacy-code`: to capture what the code does, find a seam and break the one blocking dependency. Not for new code, not a licence for a rewrite | tests first; `cosmic-python` wins on structure |
| Brainstorm a product with its business user and sketch its screens, before an EPIC is shaped | `product-discovery` | | |
| Choose a repository's development style, or pass its promotion gate | `development-style` | | |
| Set up, build or operate Appsmith, NocoDB or n8n with their state in git | `platform-realisation` | | |
| Shape an EPIC and gate its plan | `epic-planning`, `clarity-gate`, `epic-planner`, `plan-attacker`, `gate-runner` | | |
| Deliver a gated plan with a lean team; check a stage; review a session | `epic-delivery`, `team-lead`, `stage-check`, `verifier`, `session-retrospective` | | |
| Keep the living specs: archive, merge, groom | `spec-stewardship` | | |
| Review all open EPICs together: overlaps, stale status | `epic-portfolio-review`, `epic-planner` | | |
| Place a contract for an `INV-` row or a port | `design-by-contract`, `implementer` | | `cosmic-python` wins on layers |
| Write feature files and UI tests; shrink a slow suite | `bdd-gherkin`, `ui-testing`, `test-suite-care` | | |
| Review a change before a pull request | `meaningfy-code-review`, `code-reviewer` | | |
| Scaffold or modernise a repository | `project-setup` | | |
| Choose or change a project's assurance tier and its checks | `assurance-profile` | | |
| Set up deploy and image publishing | `ci-cd-delivery` | | |
| Cut a release: version, branches, changelog, publish | `meaningfy-release`, `release-manager` | | the changelog comes from Conventional Commits through release-please |
