# EPIC: phase-opponents — a real opponent for every phase that names none yet

**Parents:** R2 and SK-5; the handbook's "Skillery-wide rules" and "What each type adds"; audit F-2, change list group 4 (`../archive/2026-12-15-economy-rules/inputs/seeds/`); re-audit 4.2 to 4.5; `workflow-contract` DEC-5, DEC-16 and `tasks.md` 3.3 to 3.7
**Starts after:** `workflow-contract` archived

## Why

After `workflow-contract`, 23 phases of five default workflows name an opponent that does not exist (`none_yet`): release (6), documentation (4 of 5), devops (7 of 9), architecting (4 of 5), modelling (2 of 4). R2 says every activity has a fresh opponent. Two of the phases let real defects through:

- **FC-1 (all 23 phases).** No phase names an opponent (audit F-2, 0 of 50).
- **FC-2 (release, `bump`).** `CHANGELOG.md` 4.1.0 shipped "Highlights: delivery runs one session per EPIC", false (one per stage, as line 100 of the section says); it passed the release PR's human review (ticket `changelog-session-highlight`).
- **FC-3 (documentation, `write`).** `stage-sessions` DEC-2 made a stage merge offer a fresh session. At its archive (0618da7b) `evidence/docs-owed.md` listed `docs/environment/navigator.md` as updated, yet the page still said a stage merge "offers no fresh session" (ticket `navigator-doc-stage-merge`, fixed in 201ac9a5). The stale passage survived `write`, whose `fails` does not name it; the cold read, which carries out how-to steps, could not catch it (DEC-12).

These three become the acceptance tests. The design phases have only the audit's gap (an attack on each ADR; an agent opponent before the domain expert), not an observed failure (RISK-1, DEC-20).

## Appetite

**LARGE** (DEC-22). Outcome: every phase of the five workflows names a role or a person who attacks its output, with a cited source, and each workflow adds at most one agent read (map: `design.md` D-1). Five workflow files change as data, four methodology skills gain one line on where their read runs, and the reader's reference, agent description and tests widen lightly. A new agent, role, schema change or Review profile in a practice skill means the work has outgrown the appetite (DEC-2, DEC-7).

## Key decisions

- **DEC-1** Merge `release-opponents`, `docs-opponents`, `devops-opponents` and `design-opponents` into this EPIC: one shape, one brief rule, one acceptance pattern. Not: four EPICs.
- **DEC-2** No new agent, no new role: every opponent is a role in `skills/guardrails/assets/role-inventory.json` or a person (`governance.md` rule 2; R-0021).
- **DEC-3** The generic reader is `cold-reader` (`adversarial-reader`): its brief is criteria-driven, which the phase criteria supply. Not: `attacker` (`plan-attacker`, bound to a PLAN's `design.md` and `tasks.md`), nor widening it to ADRs.
- **DEC-4** The reader gains a second trigger: a read that a methodology skill places at a workflow phase (DEC-15). The rule on what leaves the company stays (its changelog scenario still holds). Not: widening the four kinds of §1.
- **DEC-5** The reader's criteria are the covered phases' `criteria.succeeds` and `fails`, plus the attack lines of the owning skill's Review profile when one exists. Not: waiting for `review-profiles` (practice skills; these five are methodologies).
- **DEC-6** One read per activity hand-over: a phase whose output a later read sees names that read's opponent; at most one new agent read per workflow run; a phase whose output the method already hands to a person names that person. Not: one read per phase (23 reads).
- **DEC-7** No schema change: opponents stay `{role}`, `{human}` or `{none_yet}` (`workflow-contract` DEC-5). Not: a `{gate: <id>}` opponent for mechanical phases.
- **DEC-8** A phase's opponent role is never its proponent role and is read-only (R2); checked as data over the nine default files.
- **DEC-9** `commercial-opponents` and `decision-package-method` are deferred with `commercial-portfolio` (it revises `proposal-writing`, `estimation`, `decision-package`; its DEC-14, DEC-15); `decision-package-method` is also a new methodology. Their ids stay in the roadmap so the sales and contract placeholders resolve.
- **DEC-10** `review-profiles` stays its own EPIC, neither merged nor a prerequisite (DEC-5).
- **DEC-11** Acceptance: FC-1 (no `none_yet` in the five files, a data test); FC-2 and FC-3 (the reader, briefed from the phase criteria, finds the defect in the frozen pre-fix text; `@manual` Gherkin scenarios run by hand, `agent-template.md` *Tests*); one fixture per design read, built from a covered phase's own `fails` line (RISK-1).
- **DEC-12** FC-3 is a `write` failure, not an `inventory` one. Documentation `write` gains the `fails` clause "or a page it lists still states the behaviour the change replaced"; the frozen page at 0618da7b is the fixture. Not: dropping FC-3 because the ticket is fixed.
- **DEC-13** One covering read per workflow, at the latest phase it covers: release `bump`; documentation `write` (covering `inventory`); architecting `domain` (covering `use-cases`, `c4`, `decide`); modelling `generate` (covering `model`). A run that ends earlier runs it at the last phase reached. Not: `write` covered by the `cold-read`; `domain` by the modelling read; `generate` by `reviewer-single`.
- **DEC-14** Devops adds no read: its seven phases name the developer, who already receives the output (the consent card, the `#infra-alerts` notice, the PR or issue, the pinned log; sources in task 2.3; A-4). Not: `reviewer-single` on `read`, `dry-run`, `record` (`infra-reviewer` runs only for non-trivial changes; its read would be a second one); `{role: watch}` on `verify` (`ops-watch` verifies its own fix). `infrastructure-operations` is not edited.
- **DEC-15** The reader's trigger is the owning skill's line, not the data alone. Documentation's `cold-read` names `cold-reader` for the carry-out cold read, which stays `technical-writing`'s; the agent's "Not for" clause keeps that read out.
- **DEC-16** A phase read's brief names its inputs as paths, besides the draft; the reader opens only those and has no `Bash`, so the author saves command output first.
- **DEC-17** The trigger probes target `guardrails`, which owns the reader's brief (`tests/trigger_probes.yaml` accepts skills only); the agent's description change is proven by its Gherkin scenario.
- **DEC-18** No `release-lifecycle` or `documentation-workflow` delta: the `fails` clauses are workflow data (`workflow-definitions`); the skill lines answer the `subagent-dispatch` delta.
- **DEC-19** The `@manual` scenarios do not wait for `scenario-runner` (agent cases are deferred `evaluate-catalogue`'s); they run by hand at acceptance against frozen `.txt` fixtures.
- **DEC-20** Every opponent cites a source that exists today; a row without one is an assumption (A-n). The design reads rest on FC-1 and are the first scope cut (RISK-1).
- **DEC-21** The plan replaces whatever `none_yet` id each phase holds; the old ids are renamed `phase-opponents` by the lead in `workflow-contract` (A-1).
- **DEC-22** (owner, 2026-12-16) Appetite LARGE: four opponent EPICs merged into one, and the verbatim deliverable text takes the lean PLAN over the MEDIUM budget. Not: moving that text into the spec deltas; a deferred lean pass.

## Rabbit-holes

- Review profiles for the five skills: `review-profiles`' scope (DEC-10).
- A devops `check` whose report is missing notifies nobody (A-4); closing that is an `ops-watch` change.
- Renaming the `cold-reader` role for reads that are not of a how-to page: out (it touches the role inventory, agent metadata and every workflow file).
- Who plays documentation's `cold-read` (the role names `adversarial-reader`, the skill a fresh carry-out agent): `workflow-contract`'s data, reported to the lead (DEC-15, OQ-2).

## No-gos

- No new agent, role, workflow file or methodology (DEC-2, DEC-9).
- No change to the workflow schema or navigator (DEC-7).
- No sales, contract or consulting workflow; no `proposal-writing`, `estimation` or `decision-package` change (DEC-9).
- No Review profile added to any skill (DEC-10).
- No edit to `workflow-contract`'s folder.
- No change to the phases `workflow-contract` already sourced (documentation `cold-read`, devops `plan` and `apply`, architecting `drivers`, modelling `elicit` and `validate`).
- No model run during planning; the `@manual` scenarios run at acceptance.

## How it succeeds and fails (R-0003)

- **Succeeds:** the 23 phases each name a role or a person with a cited source; the reader, briefed from the phase criteria, finds FC-2 and FC-3; no new agent or role; at most one agent read added per workflow.
- **Fails:** an opponent no skill prose ever runs (a paper opponent); the reader misses FC-2 or FC-3; a phase names its own proponent; the work needs a schema change or a new agent.

## What Changes

The files of `tasks.md`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `workflow-definitions`: the five default workflows name a real opponent per phase; two `fails` clauses.
- `subagent-dispatch`: the adversarial reader runs where a methodology skill places a phase read.

## Impact

`guardrails`, `adversarial-reader`, `technical-writing`, `meaningfy-release`, `architecture`, `conceptual-modelling`; `infrastructure-operations` through its workflow file only.
