# Q&A record: `assurance-profile`

Secondary, preserved, never groomed. The EPIC (`proposal.md`) is the primary truth.

**Read before eliciting (2026-12-19):** the seed `inputs/seeds/handover.md` in full (WP 10, its
row, the tier table, the interview, the profile file and its rules; WP 2, 11 and 12 for the
interfaces); the initiative's shared brief (owner decisions 1 to 9, economy rules, file owners,
no-gos); `skills/project-setup/` (`SKILL.md`, `scripts/scaffold.sh`, `references/interview.md`,
`assets/templates/root/Makefile.tmpl`, `pytest.ini`, `tests/conftest.py`, `tests/unit/test_smoke.py`,
`agentic/AGENTS.md.tmpl`, `agentic/MEMORY.md.tmpl`, `ci/ci.yaml.tmpl`); `tests/test_project_setup_templates.py`;
`docs/development/governance.md`, `creating-skills.md`, `README.md` (principle 5, §9);
`facets.yaml`, `bundles.yaml`, `skill-budget.yaml`, `tests/trigger_probes.yaml`,
`tests/scenarios/README.md`; the draft `integrity-guard/proposal.md` and
`conformance-and-drift/inputs/qa.md`; the lead's message of 2026-12-19 with six interface
requirements from the EPICs that start after this one.

**Seed checks against the worktree.** Every WP 10 file exists. Three seed claims do not hold as
written: `scaffold.sh` has no tier flag and `--minimal` writes only agentic files (owner decision 9:
not the Script tier); the interview's group 6 already says "tiers" for import-linter tiers, so the
word needs a qualifier; and `project-setup`'s prose stands at 24,503 of 24,576 bytes (73 bytes of
headroom), which the seed does not know.

This planner ran as a subagent and could not ask. Answers marked **owner** come from the brief's
decisions of 2026-12-19; the planner's recommendations were adopted by the lead for the owner on
2026-12-19 (round 2, decision 15), and are marked so.

## Q: Which skill owns the tiers, and what does `project-setup` keep?
- Asked because: the seed puts all of WP 10 in `project-setup`.
- Answer (owner, decision 1, option B): a new building skill `assurance-profile` owns the tiers,
  the check each tier enforces, later the integrity guard's rules, conformance and drift.
  `project-setup` stays a scaffolder: the tier flag, the interview group, the templates.
- → DEC-1

## Q: Where do the five questions and the derivation rule live?
- Asked because: decision 1 gives the interview group to `project-setup`, yet the rule that turns
  answers into a tier is a tier fact, and `project-setup` has 73 bytes of prose headroom.
- Answer (adopted by the lead for the owner, 2026-12-19): the questions and the rule live in `assurance-profile`; `project-setup`'s
  interview gets the group as one row that cites them. Round 2 (decision 11): they are data,
  `assets/questions.tsv`, not prose.
- → DEC-2

## Q: Are the tiers and their levels the seed's?
- Asked because: the seed asks the owner to confirm names, default and cells.
- Answer (owner, decision 3): Script, Standard (default), Critical, with the seed's table; a single
  cell may change in planning as a `DEC-`.
- → DEC-3

## Q: What level do the four existing checks the seed's table omits get?
- Asked because: `CHECKS` today also runs `check-bindings`, `check-semgrep`, `check-layout` and
  `check-makefile`; the seed's table names none of them.
- Answer (adopted by the lead for the owner, 2026-12-19): bindings enforced in every tier; Semgrep advisory in Script, enforced above;
  layout and Makefile hygiene off in Script (layout needs `.importlinter`), enforced above.
- → DEC-3

## Q: Where is the map from concept to check, and in what form?
- Asked because: EPICs 4, 6, 8 and 9 read it; `conformance-and-drift` RISK-1 and the lead's point 1
  forbid a map kept in Bash or prose.
- Answer (adopted by the lead for the owner, 2026-12-19): one tab-separated data file, `skills/assurance-profile/assets/tiers.tsv`, one
  row per concept: id, enforcer, make target, a level per tier, the concept's words. The scaffold
  reads it and installs a copy as `scripts/quality/assurance-tiers.tsv`.
- → DEC-4, DEC-10

## Q: How does a row say that something other than `make` enforces a concept?
- Asked because: lead's point 2; mutation is enforced in Critical by the tester and never in a gate.
- Answer (adopted by the lead for the owner, 2026-12-19): an enforcer column, `make`, `tester` or `method`; only `make` rows have a
  target and reach `CHECKS` or `ADVISORY`.
- → DEC-4

## Q: What does `quality-profile.toml` hold?
- Asked because: the seed says "the tier, and each override with its reason"; the lead's points 3
  and 6 add the archetype and an order of levels.
- Answer (adopted by the lead for the owner, 2026-12-19): `archetype`, `tier`, and one `[[override]]` table per override with `check`,
  `level`, `reason` and `decision`; levels order `off < advisory < enforced`, tiers
  `script < standard < critical`.
- → DEC-5

## Q: Is `CHECKS` rendered once by the scaffold, or read from the profile by `make` at run time?
- Asked because: the seed says both "renders the Makefile's `CHECKS` list" and "the profile is what
  runs"; WP 11 checks that `CHECKS` agrees with the profile, which presumes a rendered list.
- Answer (adopted by the lead for the owner, 2026-12-19): rendered by the scaffold into two lines, `CHECKS` (enforced) and `ADVISORY`;
  `make check-all` runs `CHECKS`, then `ADVISORY` without blocking. A later profile change edits
  both files by the skill's procedure; EPIC 9 checks that they agree. Not: run-time reading, because
  `$(shell)` hides a failed read and an empty list would pass `check-all`.
- → DEC-6

## Q: What is the flag called, and which combinations are refused?
- Asked because: "tier" already means import-linter tiers and test tiers in `project-setup`.
- Answer (adopted by the lead for the owner, 2026-12-19): `--assurance script|standard|critical`, default `standard`. Refused with exit
  2: with `doc-only`, with `--minimal`, and Script with `--ui-tool`, `--test-queue`, `--neo4j` or
  `--deployable`.
- → DEC-7

## Q: What does the Script skeleton leave out?
- Asked because: the seed's acceptance: "no `openspec/` and no test tiers".
- Answer (adopted by the lead for the owner, 2026-12-19): no `openspec/`, no `.importlinter`, no layer folders, no `model/`, no test-tier
  folders (one `tests/test_smoke.py`), no `MEMORY.md`, no CI workflow (its spec-check step needs
  `openspec/`); `AGENTS.md` without its spine and layer blocks.
- → DEC-8

## Q: Must a project scaffolded without the flag stay as it is today?
- Asked because: existing users and tests rely on today's `CHECKS`.
- Answer (adopted by the lead for the owner, 2026-12-19): yes. Standard renders today's nine checks in today's order and an empty
  `ADVISORY`; Critical renders the same until later EPICs add rows.
- → DEC-9

## Q: Where is the done statement written in the Script tier, which has no EPIC?
- Asked because: the seed enforces the done statement in every tier; Standard and Critical carry
  it in the EPIC.
- Answer (adopted by the lead for the owner, 2026-12-19): the person states one `Done when:` line before the agent starts; the agent
  repeats it in its first reply and in the pull request body.
- → DEC-12

## Q: How does a later EPIC add a check?
- Asked because: lead's point 5; EPICs 4, 6 and 9 name `check-integrity`, `check-port-contracts`
  and `check-profile`.
- Answer (adopted by the lead for the owner, 2026-12-19): it completes or adds one row of `tiers.tsv` and adds the target to
  `Makefile.tmpl`; nothing in `scaffold.sh` changes. EPIC 6 edits the "Port contract tests" row as
  EPICs 4 and 9 edit theirs.
- → DEC-11

## Test-scenario interview (drafted from the seed's "Done when")

| # | What the EPIC must prove | Edge cases |
|---|---|---|
| S1 | Scaffolding each tier gives a skeleton that passes `make check-all` | Script with an advisory failure still exits 0 |
| S2 | The Script skeleton has no `openspec/` and no test tiers | Script refuses `--ui-tool`, `--test-queue`, `--neo4j`, `--deployable` |
| S3 | `CHECKS` and `ADVISORY` hold exactly the `make` rows of the tier's level | a `tester` or `method` row never appears |
| S4 | No flag gives today's Makefile lists | doc-only and `--minimal` unchanged |
| S5 | The profile, the Makefile lists and the `AGENTS.md` line name one tier | an existing profile with another tier is refused |
| S6 | A row added to the registry appears in its tier's list with no scaffold change | a malformed row fails naming its line |

"Lowering a level without a decision id fails the integrity guard" is EPIC 4's acceptance, not
this EPIC's (brief).

## Invariants (drafted; adopted by the lead for the owner, 2026-12-19)

- **INV-1** For each tier, `CHECKS` lists exactly the registry's `make` rows enforced at that tier,
  and `ADVISORY` exactly those advisory, in registry order. Holds: Script gives
  `lint typecheck check-bindings` and `check-semgrep test`. Breaks: `test` in Script's `CHECKS`.
- **INV-2** Standard renders today's nine checks in today's order. Holds: no flag gives
  `lint typecheck check-architecture check-bindings check-semgrep check-layout check-makefile validate-spine test`.
  Breaks: Standard drops `check-makefile`.
- **INV-3** In every registry row the level never falls from Script to Standard to Critical, and a
  row has a target exactly when its enforcer is `make`. Holds: mutation `off off enforced` by the
  tester with no target. Breaks: mutation with target `mutate-changed`.
- **INV-4** One scaffold run names one tier in `quality-profile.toml`, in the rendered Makefile
  lists and in the `AGENTS.md` line. Breaks: an existing Critical profile kept beside a Script
  Makefile.

## Risk interview (drafted)

| Id | Risk | Likelihood | Impact | Response |
|---|---|---|---|---|
| RISK-1 | `project-setup` prose is 73 bytes under its 24 KB budget; EPICs 1, 2, 3 and 9 all add to it | High | `make validate` fails for the second to land | Mitigate: this EPIC's net change to `project-setup` prose is at most 0 bytes; the lead's cross-check names it |
| RISK-2 | The scaffold reads a file of a sibling skill; split bundles would break it | Low | scaffold fails | Mitigate: a test asserts both skills sit in one bundle; a missing file exits 1 naming it |
| RISK-3 | After an override the hand-edited Makefile lists drift from the profile until EPIC 9 lands | Medium | an enforced check silently missing | Accept: the skill's procedure; EPIC 9's `check_profile.py` closes it |
| RISK-4 | `Makefile.tmpl`, `AGENTS.md.tmpl`, `scaffold.sh` and `project-setup/SKILL.md` are edited by EPICs 1 and 2 in parallel | High | rebase conflicts | Accept: the second to land rebases |
| RISK-5 | A Script project gets no CI workflow | Medium | a shared Script repo has no remote lint | Accept: local gates are the merge gate; the re-assessment rule moves a shared project up |
| RISK-6 | The behavioural baseline a new skill needs costs model spend | Certain | money | Planned as task 3.3, "show the owner before starting" (round 2, decision 13) |
