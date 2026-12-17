> Derives from: EPIC `context-economy` (`proposal.md`), DEC-1 to DEC-9; design D-1 to D-6. Each task: at most three files (generated files aside), one outcome, one Done-when line. `· small <n>` marks a task a builder may share, `n` the estimated added lines outside tests and docs. Impact (GitNexus, 2026-12-17): no task changes a symbol in the indexed scope (code in `tools/`, `tests/`, skills' `scripts/`); `tests/trigger_probes.yaml` is data. So there are no impact lines. Riskiest task: 2.1. Spend: only 4.1 (DEC-7).

## 1. Stage 1: the bot's connectors off (DEC-3)

- [x] 1.1 Connectors off in the bot home, and its row in the bot page · D-1 · DEC-3 · small 2
  Files: `~/.orca/bots/skillery-lead/.claude/settings.json` (outside the repository), `docs/environment/orca-bot.md`
  Steps: INV-4's JSON comparison first, failing on an unchanged copy; the backup; the key; a row `Connectors in the session` in *App settings and connectors*; the change date in `evidence/decisions-log.md` (M-3 counts from the next day).
  Keep: the `hooks` block, the other `env` keys, `.bak-20261217`. Done when: the comparison prints exactly one added key and `python3 -m json.tool` accepts the file.

## 2. Stage 2: `AGENTS.md` cut (DEC-4)

- [ ] 2.1 Cut `AGENTS.md` to 5,000 characters or fewer · D-2 · DEC-4
  Files: `AGENTS.md`
  Steps: INV-5's comparison first (links and the GitNexus block against `git show 5d3bd8a1:AGENTS.md`); cut per D-2; `make lint`, then `make validate`.
  Keep: every mandate and link; the GitNexus block; `CLAUDE.md`. Done when: `wc -c AGENTS.md` ≤ 5,000 (or D-2's stop rule, logged as a D-n), INV-5 passes, `make validate` is green.

## 3. Stage 3: descriptions cut to 250 characters (DEC-5)

Each of 3.1 to 3.21 edits only the `description:` line of the files it names (`S/<n>` is
`skills/<n>/SKILL.md`, `A/<n>` is `agents/<n>.md`), per D-3. Steps: INV-2's count on the files first
(it fails: each is over 250); edit; `make lint`. Keep: every other line. Done when: each description is
1 to 250 characters, keeps its `Not for` or neighbour clause, and `make lint` is green.

- [ ] 3.1 S/`corpus-repository`, `explanatory-writing`, `meaningfy-git-workflow` · D-3 · DEC-5 · small 3
- [ ] 3.2 S/`rule-learner`, `rulebook`, `skill-orchestration` · D-3 · DEC-5 · small 3
- [ ] 3.3 S/`skillery-feedback`, `systematic-debugging`, `technical-writing` · D-3 · DEC-5, DEC-6 · small 3
- [ ] 3.4 S/`test-driven-development`, `test-strategy`, `verification-before-completion` · D-3 · DEC-5, DEC-6 · small 3
- [ ] 3.5 S/`bdd-gherkin`, `ci-cd-delivery`, `clarity-gate` · D-3 · DEC-5 · small 3
- [ ] 3.6 S/`cosmic-python`, `epic-delivery`, `epic-planning` · D-3 · DEC-5 · small 3
- [ ] 3.7 S/`meaningfy-code-review`, `meaningfy-release`, `project-setup` · D-3 · DEC-5 · small 3
- [ ] 3.8 S/`spec-stewardship`, `test-suite-care`, `ui-testing` · D-3 · DEC-5 · small 3
- [ ] 3.9 S/`linkml-engineering`, `vault-planning`, and `tests/trigger_probes.yaml` · D-3, D-4 · DEC-5 · small 5
  Also: the probe `expect: vault-planning`, `near_miss_of: vault-daily`; `make validate` green.
- [ ] 3.10 S/`architecture`, `conceptual-modelling`, `formal-reasoning` · D-3 · DEC-5 · small 3
- [ ] 3.11 S/`estimation`, `proposal-writing`, `sales-conversations` · D-3 · DEC-5 · small 3
- [ ] 3.12 S/`sales-operations`, `sales-qualification`, `contract-practice` · D-3 · DEC-5 · small 3
- [ ] 3.13 S/`decision-package`, `executive-communication`, `semantic-consulting-coach` · D-3 · DEC-5 · small 3
- [ ] 3.14 S/`infrastructure-operations`, `service-reliability`, `stack-operations` · D-3 · DEC-5 · small 3
- [ ] 3.15 S/`vault-capture`, `vault-project`, `vault-resume` · D-3 · DEC-5 · small 3
- [ ] 3.16 A/`adversarial-reader`, `code-reviewer`, `conceptual-modeller` · D-3 · DEC-5 · small 3
- [ ] 3.17 A/`devops-engineer`, `epic-planner`, `gate-runner` · D-3 · DEC-5 · small 3
- [ ] 3.18 A/`implementer`, `infra-reviewer`, `lawyer` · D-3 · DEC-5 · small 3
- [ ] 3.19 A/`ops-watch`, `plan-attacker`, `proposal-writer` · D-3 · DEC-5 · small 3
- [ ] 3.20 A/`release-manager`, `sales-agent`, `system-architect` · D-3 · DEC-5 · small 3
- [ ] 3.21 A/`team-lead`, `technical-writer`, `verifier` · D-3 · DEC-5 · small 3
- [ ] 3.22 Regenerate, record and check the invariants · D-3, D-6 · DEC-5 · small 1
  Files: `CHANGELOG.md` (plus generated `bundles/`, `.claude-plugin/marketplace.json`, `docs/skill-inventory.md`)
  Steps: the INV-1 to INV-3 command against `5d3bd8a1` first; `make bundles`; `make skill-inventory`; one CHANGELOG line; the command and its output into `evidence/start-up-probe-<date>.md`.
  Keep: no hand edit in generated files. Done when: the command reports no difference and `make validate` is green.

## 4. Stage 4: measure after (DEC-2, DEC-7)

- [ ] 4.1 The four probes · D-5 · DEC-7
  Files: `evidence/start-up-probe-<date>.md`
  Steps: `<P>` outside the repository; S-before, S-after, B-before, B-after per D-5; each transcript checked against [`design.md#error-matrix`](design.md#error-matrix) before its figure counts.
  Keep: the eight-call cap; paths shortened to `~`. Done when: the file holds four totals, the two differences against M-1 and M-2 (met or missed, as measured), the commands and *Not proven*.
- [ ] 4.2 The bot's transcript figure and the user doc · D-1, D-5 · DEC-2, DEC-7 · small 0
  Files: `evidence/start-up-probe-<date>.md`, `docs/environment/token-setup.md`
  Steps: INV-4's comparison again; `token_anatomy.py` for M-3 with n, per M-3's day rule; the bot's row and the new medians in `token-setup.md`.
  Keep: the owner's earlier rows. Done when: M-3 is recorded with n (provisional under 10) and `make validate` is green.

## Roadmap

<!-- Stage 1 first, so bot sessions feed M-3 while the rest is built. Stage 3's tasks share one
     builder (about 70 added lines, under small_stage.max_added_lines). One PR per stage. -->
- [x] 1.1
- [ ] 2.1
- [ ] 3.1 to 3.22
- [ ] 4.1
- [ ] 4.2

## Verification

`evidence/start-up-probe-<date>.md` holds the four totals and M-3; `make validate` is green on the last
stage's PR.
