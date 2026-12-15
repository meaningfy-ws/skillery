# EPIC: economy-rules — the token-economy rules get their owners

**Starts after:** none

Coordinates with `evidence-scope` (gated, open), which adds a rule and touches `test-strategy` and
`guardrails` neighbours: both start, the second to land rebases.

Golden-thread parents: the Skillery token economy handbook and the audit findings of 2026-12-14
(`inputs/seeds/`), the re-check of that audit at `820f3c6f`/`ec3fab29`
([`inputs/reaudit-2026-12-15.md`](inputs/reaudit-2026-12-15.md)), and the archived EPICs
`stage-sessions` and `lead-economy`. The initiative's slicing record is
[`inputs/slicing-qa.md`](inputs/slicing-qa.md); the binding decisions X-1..X-10 are
[`inputs/cross-cutting-decisions.md`](inputs/cross-cutting-decisions.md); this shaping record is
[`inputs/qa.md`](inputs/qa.md). The owner was away: every DEC below marked "(by recommendation)" is
to be validated by the owner.

## Appetite

**LARGE** (MEDIUM was provisional). Three stages: the catalogue and the rules, the adversarial
reader under R1 and R2 (F-11), and the docs. F-11 reaches four profile homes in the core, sales,
legal and consulting bundles, three agents with their Gherkin, and five living specs (DEC-3).

## Why

The handbook states the rules that keep the method cheap (the meta principle, R1, R2, the four skill
types, the SK/BU/CO/SY/C/LI requirements), but they live only in a document outside the repository.
No skill owns them, no check can cite them, and the next seven EPICs each need to cite an id. The
adversarial reader still waits for the owner before drafting and skips unattended runs, against R1
and R2 (F-11). The single-source rule (`AGENTS.md`) forbids putting the rules in a doc.

## Solution outline

Outcome: every rule of the handbook has one owner in the catalogue, every requirement has an id a
check can cite, and the reader obeys R1 and R2.

1. **Rules in `guardrails`.** R1 in §1, R2 as §5's four-eyes bullet, the meta principle and MP-1..MP-4
   as §6's preamble (DEC-7); §6's idle wording and the stage-merge remnants corrected (DEC-9, DEC-13).
2. **Requirement ids in one data file** (`guardrails/assets/requirements.yaml`, X-1), with the four
   types, guarded by a data test (DEC-4, DEC-5, DEC-15).
3. **The reader under R1 and R2.** Criteria come from the owning Review profile and travel with the
   draft; unattended runs are read too; a profile may name several roles (DEC-10..DEC-12).
4. **The handbook as a doc** that cites ids (DEC-17), and the method's iteration contract and DoD
   lines (DEC-14).

## Key decisions

- **DEC-1** The handbook lands as a doc plus rules in their owners, never verbatim (owner, slicing
  Q-2); rejected: the doc as is, which restates rules and drifts.
- **DEC-2** The dated decisions in the handbook (2026-12-14: four skill types, models yes and token
  budgets no, test-driven skill development, skills first and bots second, R1, R2) are owner
  decisions, recorded as given.
- **DEC-3** (by recommendation) LARGE, three stages, F-11 kept in scope; rejected: cutting or
  splitting F-11, a scope change R1 escalates.
- **DEC-4** (by recommendation) The catalogue is `skills/guardrails/assets/requirements.yaml` (X-1),
  entry form in [design D-1](design.md#d-1); check levels stay in lint-contract's registry (X-4).
- **DEC-5** (by recommendation) Ids keep the handbook's names (X-3); MP-1..MP-4 and SK-12 (named
  models) are assigned; SK-5..SK-8 and BU-1..BU-5 are proposed by the lead from the seeds and marked
  `proposed`, for the owner to accept or reject (owner, X-13); no id is left unassigned.
- **DEC-6** (by recommendation) The four types are defined in the catalogue only; the facet change is
  `skill-types`' (X-5).
- **DEC-7** (by recommendation) R1 in `guardrails` §1, with the owner's no-spend rule: a model spend
  is always escalated, the lead proposes and the owner accepts or rejects (owner, X-12, X-19); R2 replaces §5's four-eyes bullet, the meta
  principle and MP-1..MP-4 open §6; no section is renumbered.
- **DEC-8** (by recommendation) The budget is met by offsets inside the touched text; failing that, a
  `guardrails` `over_budget` entry citing this EPIC and `core-lean`.
- **DEC-9** (by recommendation) `idle_reset_minutes` stays 60 (the subscription cache lifetime,
  `docs/environment/context-commands.md`); only §6's wording changes. Assumed: subscription sessions.
- **DEC-10** (by recommendation) Nobody confirms the reader's criteria before drafting; the owner
  sees them at hand-over ([design D-7](design.md#d-7)).
- **DEC-11** (by recommendation) An unattended run starts the reader and never sends; its draft is
  read or marked *unread*.
- **DEC-12** (by recommendation) One profile per piece; a profile may name several reader roles, each
  read by its own fresh reader; adding roles is `commercial-opponents`'.
- **DEC-13** (by recommendation) The stage-merge remnants (re-audit 1.2) close here: `guardrails` §6,
  `rule-learner` L-10, `flow-delivery.feature`, the text test and the living requirement.
- **DEC-14** (by recommendation) Method principle 13 "One session, one goal"; DoD lines for the
  iteration contract and for scenario evidence where a scenario exists, with a model spend only once
  the owner accepts the lead's proposal (X-12).
- **DEC-15** (by recommendation) The catalogue is guarded by a pytest data test, not a lint check.
- **DEC-16** (by recommendation) The spec deltas are written inline at LARGE.
- **DEC-17** (by recommendation) `docs/development/token-economy.md` cites ids only and is registered
  in the method's §8.

## Rabbit-holes

- Rewriting `guardrails` while adding to it: its size is `core-lean`'s.
- Defining the workflow or agent schema: `workflow-contract` and `agent-contract`.
- Adding reader roles to profiles: `commercial-opponents`.

## No-gos

- No skill migrated to a type, no facet change, no workflow field, no `repo_lint` check.
- No Orca, scenario-runner or telemetry work; no navigator change (X-10).
- No token or money budget in any skill or agent (X-6).
- Internal pieces keep "reader on request"; F-11 names only the three conflicts.

---

## What Changes

- `guardrails`: `SKILL.md` §1, §5, §6, Quick Start; `references/adversarial-reader.md`;
  `assets/requirements.yaml` (new).
- Profile homes: `proposal-writing`, `contract-practice`, `executive-communication`,
  `meaningfy-voice` (LinkedIn channel); `test-strategy` generic-writing rows.
- Agents `sales-agent`, `proposal-writer`, `lawyer` and their features; `adversarial-reader.feature`.
- `rule-learner` L-10 and approval card; `flow-delivery.feature`; `tests/test_flow_delivery_text.py`;
  `tests/test_requirements_catalogue.py` (new); `tests/ownership.yaml`.
- `docs/development/token-economy.md` (new), `README.md`, `governance.md`, `roadmap.md`; CHANGELOG.

## Capabilities

### New Capabilities

- `economy-rules`: the meta principle, R1, R2, the four skill types and the requirement ids.

### Modified Capabilities

- `subagent-dispatch`: the reader under R1 and R2; a stage merge is a task boundary.
- `company-voice`, `sales-method-ownership`, `legal-contract-practice`, `executive-communication`:
  criteria from the profile, unattended reads.

## Impact

Core, sales, legal and consulting bundles; Skillery's own docs. Every later EPIC of the initiative
cites the ids. Scheduled sales runs start one reader per draft.
