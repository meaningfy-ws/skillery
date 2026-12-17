# Q&A record: phase-opponents (shaping, 2026-12-16)

**Secondary input, never groomed.** The EPIC (`../proposal.md`) supersedes this record. Shaped in a
subagent session with the owner away: every answer is decided by recommendation, 2026-12-16, to
validate (R-0027); no question was put to the owner. Sources: `seeds.md`.

## Q1: Do the three SMALL candidates and `design-opponents` merge into one EPIC?
- Asked because: the lead's read was that they share one shape; R-0022 prefers another EPIC over
  growing one.
- Answer: Decided by recommendation, 2026-12-16, to validate: merge. All four replace
  `workflow-contract` placeholders with an opponent from existing roles, under one brief rule and one
  acceptance pattern; merged they are MEDIUM, less than three SMALL plus one MEDIUM, and each
  separate EPIC would re-decide the reader's trigger. R-0022 is not broken: the merge shrinks the
  total, no EPIC grows past its appetite. Rejected: four EPICs.
- → DEC-1

## Q2: Is a per-phase opponent agent allowed?
- Asked because: the candidates' summaries say "an opponent for each phase".
- Answer: Decided by recommendation, 2026-12-16, to validate: no. Governance rule 2 keeps an agent
  only as a named worker, a runtime type, or a model or tool pin; an agent carries no knowledge, and
  `agent-template.md` adds a role only when a real job needs it. A phase opponent is a role plus a
  brief; the knowledge is the phase's criteria. Rejected: an agent per phase or per workflow.
- → DEC-2

## Q3: Which existing opponent is the generic one?
- Asked because: `adversarial-reader` (role `cold-reader`) and `plan-attacker` (role `attacker`) both
  attack prose.
- Answer: Decided by recommendation, 2026-12-16, to validate: `adversarial-reader`. Its contract is
  "a draft, a role, the criteria its brief gives", which the phase criteria fill; `plan-attacker` is
  scoped to a PLAN's `design.md` and `tasks.md`. Rejected: widening `plan-attacker` to ADRs.
- → DEC-3

## Q4: The reader is limited to what leaves the company. How does a phase use it?
- Asked because: `guardrails` `references/adversarial-reader.md` §1 and the `subagent-dispatch`
  requirement exclude a changelog, release notes and public documentation, which is where FC-2 and
  FC-3 sit.
- Answer: Decided by recommendation, 2026-12-16, to validate: add a second trigger, "a workflow
  phase names `cold-reader` as its opponent"; keep §1 as it is. The existing changelog scenario stays
  true (that requirement does not require a reader; the phase does). Rejected: widening the four
  kinds.
- → DEC-4

## Q5: Is `review-profiles` a prerequisite, or absorbed?
- Asked because: the roadmap lists it as a start condition of `design-opponents`.
- Answer: Decided by recommendation, 2026-12-16, to validate: neither. The phase's
  `criteria.succeeds` and `criteria.fails` already exist on every phase (audit F-2) and serve as the
  reader's criteria. SK-5's practice row (a Review profile) is `review-profiles`' scope; the
  methodology row (an opponent per phase in the workflow file) is this EPIC's. A methodology skill's
  Review profile, when one exists, adds its attack lines. Rejected: waiting for 56 profiles.
- → DEC-5, DEC-10

## Q6: Does every phase need its own read?
- Asked because: 23 placeholders; a read per phase costs a fresh context each (handbook, *Agents*;
  audit F-6 on setup cost); the audit says release needs "none beyond the schema entry".
- Answer: Decided by recommendation, 2026-12-16, to validate: no. One read per activity hand-over
  covers the phases whose output it sees, and those phases name its opponent; a phase passed by a
  person through a gate names that person; at most one new agent read per workflow run. Rejected:
  23 reads.
- → DEC-6

## Q7: The recommended phase-by-phase map (for the PLAN to settle)
- Asked because: the EPIC must say what success looks like per phase without doing the PLAN's work.
- Answer: Decided by recommendation, 2026-12-16, to validate, as the PLAN's starting point. "New
  read" marks the one agent read a workflow adds.

| Workflow | Phase | Opponent | Source |
|---|---|---|---|
| release | `branch` | `{human: developer}` | release PR four-eyes reads the base (`meaningfy-release` step 4; `approved` gate) |
| release | `bump` | `{role: cold-reader}`, **new read** | FC-2; reads the changelog section and notes against the merged changes |
| release | `validate` | `{human: developer}` | the saved gate output in the release PR, four-eyes |
| release | `merge` | `{human: developer}` | `approved` gate |
| release | `publish` | `{human: developer}` | publishing escalates (`workflow-contract` tasks 3.6) |
| release | `back-merge` | `{human: developer}` | the back-merge PR (`back` gate); **assumption**, no failure recorded |
| documentation | `inventory` | `{role: cold-reader}`, **new read** | FC-3; reads `docs-owed.md` against the change's diff and the docs tree |
| documentation | `write` | `{role: cold-reader}` | the `cold-read` phase's read sees the written pages |
| documentation | `verify` | `{human: developer}` | the docs gate output in the PR (publish `succeeds`) |
| documentation | `publish` | `{human: developer}` | publishing escalates (`workflow-contract` tasks 3.3) |
| devops | `read` | `{role: reviewer-single}` | `infra-reviewer` reads both repositories and the live state at the plan review |
| devops | `triage` | `{human: developer}` | the incident issue; **assumption**, source to confirm |
| devops | `check` | `{human: developer}` | the pinned check-up log; **assumption**, source to confirm |
| devops | `dry-run` | `{role: reviewer-single}` | `infra-reviewer` takes the saved dry-run output |
| devops | `card` | `{human: developer}` | `consent` gate shows `^DECIDE:` (D-6 rule for a consent gate) |
| devops | `verify` | `{role: watch}` | `ops-watch`'s next scheduled check is independent of the engineer's verify; **assumption** |
| devops | `record` | `{role: reviewer-single}` | `infra-reviewer` "before merging" (its description) |
| architecting | `use-cases`, `c4`, `decide` | `{role: cold-reader}`, **new read** at `decide` | audit "an attack on each ADR"; each phase's `fails` line is a criterion |
| architecting | `domain` | `{role: cold-reader}` | the modelling read below |
| modelling | `model` | `{role: cold-reader}`, **new read** | audit "an agent opponent before the domain expert's time is spent" |
| modelling | `generate` | `{role: reviewer-single}` | `code-reviewer` reads the generated diff (`fails`: hand edits, unexpected modules); **assumption** |

## Q8: May the schema gain a `{gate: <id>}` opponent for mechanical phases?
- Asked because: `branch`, `validate`, `publish` are checked by gates, not by a reader.
- Answer: Decided by recommendation, 2026-12-16, to validate: no; the person who passes the gate is
  the opponent. Rejected: reopening `workflow-contract` DEC-5 and the navigator pin.
- → DEC-7

## Q9: Which facts must stay true (invariants)?
- Answer: Decided by recommendation, 2026-12-16, to validate:
  - **INV-1** In the five files no phase's opponent is `none_yet`. Holds: release `bump` →
    `{role: cold-reader}`. Breaks: `{none_yet: phase-opponents}` left after the EPIC.
  - **INV-2** A phase's opponent role differs from its proponent role. Holds: proponent `lead`,
    opponent `reviewer-single`. Breaks: opponent `{role: lead}`.
  - **INV-3** Every opponent role is read-only: its `tools.allow` in `role-inventory.json` holds no
    `Edit` or `Write`. Holds: `cold-reader` (Read, Grep, Glob). Breaks: `{role: builder}`.
- → DEC-8; the PLAN writes the `## Invariants` section.

## Q10: What could go wrong in the world around the EPIC (risks)?
- Answer: Decided by recommendation, 2026-12-16, to validate:
  - **RISK-1** The design reads rest on an audit gap, not an observed failure (medium, small):
    accept; their acceptance is a fixture built from the phase's own `fails` line; they are the first
    scope cut if the appetite is exceeded.
  - **RISK-2** `workflow-contract` lands with the old ids, which fail to resolve once removed from
    the roadmap (high, small): the lead renames them in `workflow-contract` or keeps the old ids in
    the roadmap until this EPIC lands (report to the lead).
  - **RISK-3** A named opponent never runs (a paper opponent) (medium, medium): each skill states
    where its read runs; the scenario checks the read happens.
  - **RISK-4** The reader's description widens and starts firing on other prose (low, small): a
    near-miss trigger probe.

## Q11: Test scenarios the EPIC must prove
- Answer: Decided by recommendation, 2026-12-16, to validate:
  - FC-1: a data test fails on any `none_yet` in the five files, and on INV-2 and INV-3.
  - FC-2 `@manual`: the reader, briefed from release `bump`'s criteria and the merged changes of
    4.1.0, quotes "delivery runs one session per EPIC" as a finding.
  - FC-3 `@manual`: the reader, briefed from documentation `inventory`'s criteria, the
    `stage-sessions` diff and the pre-201ac9a5 `docs/environment/navigator.md`, names the missing
    page.
  - Design `@manual`: an ADR fixture with one option and no consequences is found at `decide`; a
    model fixture with an undefined class is found at `model`.
  - Near-miss probe: a request to rewrite a changelog does not start the reader.

## Q12: What happens to `commercial-opponents` and `decision-package-method`?
- Answer: Decided by recommendation, 2026-12-16, to validate: deferred with `commercial-portfolio`
  (see DEC-9). Their ids stay in the roadmap's deferred group, so `{none_yet: commercial-opponents}`
  in the sales and contract workflows still resolves. The contract reads per party do not depend on
  the portfolio; splitting them out of `commercial-opponents` is left to the owner.
- → DEC-9

## Strengthening pass, 2026-12-16

The planning session read the shaped EPIC as its opponent before deriving the PLAN (lead's request).
No question went to the owner (R-0027); each finding is decided by recommendation, 2026-12-16, to
validate, and logged as a DEC in `../proposal.md`. Evidence read: the five workflow files,
`role-inventory.json`, `skills/infrastructure-operations/references/safe-change-protocol.md` and
`interventions.md`, `skills/service-reliability/SKILL.md` Quick Start, `docs/development/releasing.md`
step 6, `skills/technical-writing/SKILL.md` *The cold reader*, `agents/adversarial-reader.md`,
`tests/trigger_probes.yaml` and `tools/repo_lint/checks/probe_coverage.py`, `tools/repo_lint/lint.py`
`workflow_criteria`, the stage-sessions archive (`evidence/docs-owed.md`, `proposal.md` DEC-1 and
DEC-2), `git show 201ac9a5` and `git show 0618da7b:docs/environment/navigator.md`, `CHANGELOG.md`
lines 73 to 100, `openspec/changes/scenario-runner/proposal.md`, the live `workflow-contract` folder.

### S1: Is FC-3 an `inventory` failure?
- Finding: no. The stage-sessions `docs-owed.md` says "`docs/environment/navigator.md` was updated
  with D-39": the inventory held the page. The paragraph on stage merges (line 208 at 0618da7b) kept
  "offers no fresh session" against stage-sessions DEC-2. `inventory`'s `fails` ("a page ... is
  missing") would not fire, nor would `write`'s ("a row ... has no matching page change"): the page
  had a change.
- Answer: relocate FC-3 to `write`, add a `fails` clause there; keep the case (the fix in 201ac9a5
  does not unmake the observed failure; the fixture is the page at 0618da7b). → DEC-12

### S2: Does every opponent in the Q7 draft actually run?
- Finding: three would not. `write` "covered by the cold-read": the cold read carries out how-to
  pages and checks stuck steps, never `write`'s `fails`. Architecting `domain` "covered by the
  modelling read": another workflow's run. Modelling `generate` → `reviewer-single`: a second agent
  read in the modelling run, which DEC-6 caps at one.
- Answer: one covering read per workflow at the latest phase it covers. → DEC-13

### S3: Are the devops opponents sourced?
- Finding: `infra-reviewer` is a MUST only for non-trivial changes (protocol, *Non-trivial
  changes*), so `read`, `dry-run` and `record` → `reviewer-single` leave trivial runs unopposed;
  `verify` → `watch` makes `ops-watch` oppose its own fix in the incident variant. The developer
  already receives each output: the consent card (steps 1 and 4), the `#infra-alerts` notice
  (interventions.md *Notification*; service-reliability step 5), the record's PR or issue.
  `check`'s missing report notifies nobody: an assumption.
- Answer: devops names the developer throughout and adds no read. → DEC-14

### S4: Is the phase data a safe trigger for the reader?
- Finding: no. Documentation `cold-read` already names `cold-reader` (`workflow-contract` task 3.3),
  but its read is the carry-out cold read the agent's description excludes. A data trigger would
  start the adversarial reader there.
- Answer: the skill line is the trigger. → DEC-15

### S5: Can the reader see what FC-2 and FC-3 are read against?
- Finding: the brief says "work from this brief and the draft only; open no other file", and the
  reader has no `Bash`. FC-2 needs the merged changes, FC-3 the change's decisions and the docs tree.
- Answer: a phase brief names its inputs as paths; the author saves command output. → DEC-16

### S6: Can the probes AGENTS.md asks for target the agent?
- Finding: no. `probe_coverage` rejects an `expect` that is not a skill. The existing reader probe
  expects `guardrails`, its near-miss `technical-writing`.
- Answer: two probes on `guardrails`; the agent change is proven by Gherkin. → DEC-17

### S7: Smaller questions the shaper handed on
- `release-lifecycle` and `documentation-workflow` deltas: none needed. → DEC-18
- `@manual` and `scenario-runner`: do not wait; agent cases are `evaluate-catalogue`'s (deferred). → DEC-19
- RISK-1 and failure-first: the design reads keep FC-1 as their recorded failure and stay the first
  cut; every opponent cites a source that exists today. → DEC-20
- The moving dependency: plan on the lead's rename to `phase-opponents`. → DEC-21
- Appetite: stays MEDIUM, scope slightly smaller (devops gains no skill line).
- DEC-4 widening an agent's trigger is a boundary move: routed here as an EPIC (AGENTS.md), with
  probes (DEC-17) and a Gherkin scenario.
