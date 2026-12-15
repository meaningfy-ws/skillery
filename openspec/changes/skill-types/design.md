> Derives from: EPIC `skill-types` (`proposal.md`, DEC-1 to DEC-10).

## Context

At HEAD (2026-12-15): `metadata.invocation` in 59 skills (44 entry, 9 reference, 6 procedure),
values in `tools/repo_lint/lint.py` `INVOCATIONS` (agent-runtime D-2); `metadata.posture` in 59 skills
and 18 agents, a facet of `facets.yaml`. Readers: `skill_invocation` (pairing with
`disable-model-invocation`), `_procedures` (read by `procedure_preload` and, after `lint-contract`,
`probe_coverage`), `description_caps` (320 entry, 200 reference, 19,000 listed), `facets_declared`,
`tools/skill_inventory.py`. This PLAN assumes `lint-contract` archived: `registry.yaml`, `checks/`,
the fixture harness and the legacy snapshots exist (`../lint-contract/design.md#the-check-contract`);
and **A-1** (assumption): `economy-rules` archived, `skills/guardrails/assets/requirements.yaml` has
`types:` (`../economy-rules/design.md#d-1-the-catalogue-file`).
References: `X-n` are rows of `../economy-rules/inputs/cross-cutting-decisions.md`; `lint-contract`
DEC-n are in `../lint-contract/proposal.md#key-decisions`.

## Goals / Non-Goals

**Goals:** the four outcomes of the EPIC's outline in three stages, `make validate` green after every
task. **Non-Goals:** the EPIC's no-gos; workflow files for the governance six; the workflow, agent and
dependency checks (sibling EPICs).

## Decisions

### D-1 Vocabulary (DEC-3, DEC-4)

`facets.yaml` gains a second top-level block:

```yaml
skill_facets:
  type:
    methodology: "when, in what order, with which goal and opponent; loaded by the coordinator, one phase at a time"
    practice: "how to do one craft well; loaded by one worker for one task"
    policy: "what must or must not happen; pasted into briefs or enforced by hooks"
    template: "artefacts copied as they are, by a script"
```

`posture` leaves `facets:`. `facets_declared` reads `facets:` only, so agents need nothing new.
`tests/test_requirements_catalogue.py` gains one case: the keys of `skill_facets.type` equal the
`name`s of `requirements.yaml` `types:`, in any order (INV-5).

### D-2 Classification, T-1 (DEC-5, DEC-6)

Counts only; the names live once, per bundle, in `tasks.md` 2.1 to 2.5 (the owner's one table).

- **methodology (15):** 9 owning `assets/workflows/*.workflow.json`, 6 governance without (DEC-1).
- **policy (9):** today's `invocation: reference`, all nine. **template (0).**
- **practice (35):** every other skill.
- **mixed (13):** 4 methodology, 2 policy, 7 practice; computed by the map (D-6), primary type kept.

The migration edits each frontmatter in place: under `metadata`, the `posture:` and `invocation:`
lines go and `type: <T-1 value>` is added after `subject:`. `disable-model-invocation` stays as is.

### D-3 Procedures by the flag (DEC-2, DEC-9)

`_procedures(repo)` returns the skills whose frontmatter has `disable-model-invocation: true`. Today
the two sets are equal (the deleted check held them equal both ways), so `procedure_preload` and
`probe_coverage` keep their results. `skill_invocation`, `INVOCATIONS` and its five tests go;
`_invocation` goes in 2.7 with its last reader; `procedure_preload` stays legacy (rule unchanged).
The deleted check guarded the flag against `invocation`; with one field left, the guard is a pin
(INV-6): a test holds the real hidden set equal to the six names `rule-steward`,
`session-retrospective`, `vault-daily`, `vault-promote`, `vault-setup`, `vault-tidy`, so a new flag
is a reviewed edit of that test, never a silent escape from the caps.

### D-4 `skill_type_declared` (DEC-8), SK-1

`tools/repo_lint/checks/skill_types.py`, on the check contract. Reads the tree's `facets.yaml`
`skill_facets.type`, every `skills/*/SKILL.md` and `agents/*.md`. Findings (file, message, fix):

| Case | Message | Fix |
|---|---|---|
| no `metadata.type` | `missing metadata.type` | `add type: one of <values>` |
| a string not in the vocabulary | `type is <value>; allowed: <values>` | `set one value` |
| owns `assets/workflows/*.workflow.json`, type not methodology | `owns <file> but type is <T>` | `type: methodology, or move the workflow` |
| skill or agent with `metadata.invocation` or `metadata.posture` | `retired key metadata.<k>` | `remove it (skill-types DEC-2, DEC-3)` |
| agent with `metadata.type` | `metadata.type is for skills` | `remove it; the agent kind is top-level type:` |
| `facets.yaml` absent or without `skill_facets.type` | `no skill_facets.type` (file `facets.yaml`) | `add the block (D-1)`; no other finding that run |

A non-string `type` (a list) has one owner, the legacy metadata-strings rule (`lint.py`
`frontmatter_keys`): this check lists it exempt, reason `non-string: metadata rule reports it`.
Lands **advisory** in 1.4 (X-4 of `../economy-rules/inputs/cross-cutting-decisions.md`; owner `skill-types lead`, `due` per DEC-13) and turns **blocking** in
3.1, after stage 2 made the catalogue pass.

### D-5 `description_caps` on the contract (DEC-9), SK-3, blocking

Moves to `tools/repo_lint/checks/listing.py` with the same id and numbers (constants move with it;
`lint.py` keeps none). Cap by type: `policy`, `template` 200; `methodology`, `practice` 320. A hidden
skill (flag true) is uncapped and not summed; it is reported exempt, reason `hidden: typed, never
listed`. A listed skill with no valid type gets no cap and is exempt, reason `untyped:
skill_type_declared reports it`, so one defect gives one finding. The sum rule is unchanged: each
listed line `- <bundle>:<name>: <description>`, at most 19,000. Finding file: the skill's `SKILL.md`;
the sum finding's file: `bundles.yaml`. It reads skills and `bundles.yaml`, not `facets.yaml` (the
four names are its keys). Without `bundles.yaml` the caps still run and the sum is exempt, reason
`absent: sum not computed`.

### D-6 Catalogue map (DEC-7)

`tools/skill_inventory.py` reads `skill_facets` beside `facets`: the skill table gains a `type`
column, the by-facet part a `type` table (skills only), and `facet_gaps` fails generation on a skill
type outside the vocabulary. A missing `type` is not a gap (shown `—`): presence is
`skill_type_declared`'s, so `make skill-inventory` stays green from 1.1 to 2.5. A new section `## Type work list` holds two tables: mixed skills (D-2
rule: not `template`, has `templates/` or `assets/templates/`; columns skill, type, folder) and
methodologies without a workflow file (columns skill, bundle). Both are computed, so the drift test
keeps them true.

### D-7 The type rule replaces the posture rule (DEC-10)

`catalogue-governance`: a change to a skill names its type first and stays inside what the type
holds (`requirements.yaml` `holds`): a methodology fix changes its workflow file or phase prose; a
practice fix its procedure, principles or examples, a client-domain fact going to a reference file or
profile; a policy fix a rule, its id and its enforcement home; a template fix the copied file. The
R/C/P text in `docs/development/README.md` §3 and `creating-skills.md` step 4 is replaced by one
pointer to this rule.

### D-8 Plan deviations

- **DEC-11** Spec deltas written inline at LARGE: the lead's brief for this session forbade
  subagents.
- **DEC-12** Tasks 2.1 to 2.6 exceed `task_max_files` (3): each edits 9 to 18 frontmatters with the
  same table-driven line change and carries one behaviour (one bundle group typed). Split by bundle
  so each diff is one review; no code, so each is `· small 0`.
- **DEC-13** (lead decision after gate run 1) The advisory row of 1.4 lives inside this EPIC: its
  `due` is a delivery milestone, the date the row lands, read from the commit, not an owner
  commitment (the proposal's no-go names this exception). It reads `overdue` until 3.1 makes it
  blocking; overdue never turns the run red (`lint-contract` DEC-8).

## Algorithm / approach

Stage 1 makes the tooling type-ready without touching skills and lands the type check advisory (its
notes shrink bundle by bundle); stage 2 migrates by bundle and moves the caps (2.7 frees the id, 2.8
registers it); stage 3 makes the check blocking and fixes the docs. Between
2.1 and 2.8 the legacy caps skip skills whose `invocation` is gone; no description changes in stage 2
(no-go, checked in its report) and its head carries the caps again. Every step is a file edit, safe to redo: running a
task twice leaves the same tree. Order matters once: `posture` leaves `facets.yaml` (1.1) before it
leaves the files (2.x), and `skill_invocation` goes (1.3) before `invocation` leaves the files.

**Example 1, `stage-check` after 2.2.** `metadata`: `purpose: quality`, `area: coding`, `subject:
spec-driven`, `type: policy`, `stage: verify`, `maturity: experimental`. Its description (194
characters) meets the policy cap 200, as it met the reference cap.

**Example 2, a contributor adds a workflow to `estimation` (practice).** `skill_type_declared` fails:
`skills/estimation/SKILL.md: owns assets/workflows/x.workflow.json but type is practice — fix: type:
methodology, or move the workflow`.

**Example 3, the map.** `## Type work list` lists `rulebook | methodology | assets/templates/` among
13 mixed rows, and `rulebook | meaningfy-core` among six methodologies without a workflow file.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Edit 59 frontmatters with a script or `sed` | The edit tool, file by file, from T-1 | AGENTS.md working conventions |
| Change a description to fit a new cap | Stop and report: no description moves (no-go) | T-1 keeps every cap (finding 3) |
| Make the type check blocking before the migration | Advisory in 1.4, blocking in 3.1 | A red catalogue between stages (X-4) |
| Give agents a skill type | Leave agents' `type:` and five facets | DEC-3 |
| Keep `_invocation` "for now" | Delete it in 2.7 with its last reader | Retired keys stay retired (INV-4) |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Every skill has exactly one `metadata.type`, a string in `skill_facets.type` | Holds: `stage-check` policy. Breaks: `type: [practice, template]` | create: new skill untyped; update: value edited; replace: skill renamed with its frontmatter; delete: a value removed from `facets.yaml` while used; bulk: tasks 2.1 to 2.5; internal: none | `tests/lint_fixtures/skill_type_declared.yaml` fail tree, one planted skill and `expect` per path: untyped (create), unknown value (update; a list sits in `exempt`, the metadata rule's), a renamed folder untyped (replace), a value missing from the tree's `facets.yaml` (delete); bulk: the real-repository run in `make lint` |
| INV-2 | A skill owning a workflow file is a methodology | Holds: `epic-planning`. Breaks: `estimation` gains a workflow | create: workflow added to a non-methodology; update: type changed away; replace: workflow file renamed; delete: none: a methodology losing its workflow goes to the work list; bulk: none: no bulk workflow move; internal: none: no code writes files | same fixture: one planted skill and `expect` each for create, update, replace |
| INV-3 | A listed skill's description is within its type's cap; listed lines sum to 19,000 at most; a hidden skill is neither capped nor summed | Holds: policy at 200. Breaks: practice → policy with a 250-character description | create: new skill; update: description or type edited; replace: none: a rename keeps the text; delete: none: a removal only lowers the sum; bulk: migration; internal: the flag toggled | `tests/lint_fixtures/description_caps.yaml`: fail tree one `expect` each for policy 201, practice 321, sum 19,001, a 900-character skill with the flag removed (toggle; INV-6 pins the set); pass tree policy 200, practice 320, a hidden 900, an untyped one exempt; bulk: real-repository run |
| INV-4 | No skill or agent has `metadata.invocation` or `metadata.posture`; no agent has `metadata.type` | Holds: after 2.6. Breaks: an old skill template copied | create: new file from an old template; update: key re-added; replace: none: a rename keeps keys; delete: none: deleting removes the key; bulk: a revert; internal: none: no code writes keys | `skill_type_declared` fixture: one `expect` each for a skill with `invocation`, an agent with `posture`, an agent with `metadata.type` (create, update share the planted form); bulk: real-repository run |
| INV-6 | The hidden set (`disable-model-invocation: true`) is exactly the six procedures of D-3 | Holds: six. Breaks: `estimation` gains the flag and leaves the caps | create: new skill flagged; update: flag added or removed; replace: a procedure renamed; delete: a procedure removed; bulk: none: flags are set by hand; internal: none: no code writes flags | one property in `tests/test_repo_lint_negative.py`: `_procedures(repo)` on the real tree equals the six names (every path changes the set) |
| INV-5 | The type names in `facets.yaml` equal those of `requirements.yaml` | Holds: four and four. Breaks: `evidence` added to one | create: a name added to either; update: a name renamed; replace: none: no file swap; delete: a name removed; bulk: none: four names; internal: none: no code writes them | one property in `tests/test_requirements_catalogue.py`: set equality, run on both real files |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| `requirements.yaml` absent or without `types:` | INV-5 test | test fails naming the file; adapt the reader only (A-1, RISK-1) |
| `facets.yaml` without `skill_facets.type` | D-4 last row | blocking finding on `facets.yaml` |
| Skill with a type outside the vocabulary | D-4; `facet_gaps` | lint finding; `make skill-inventory` refuses to write |
| A migrated description over its new cap | `description_caps` | stop; report to the lead as a scope question (no-go) |
| Legacy snapshot holds `skill_invocation` or `description_caps` lines | `tests/test_lint_contract.py` | re-take the snapshot in the same task, logged as a `D-n` (RISK-6) |
| The legacy ratchet (`tests/test_lint_contract.py`, `../lint-contract/design.md#decisions` D-7) lists a deleted name | the legacy set must be a subset of the ratchet's names | deletion passes; no change |
| Inventory drift after a migration task | `tests/test_skill_inventory.py` | run `make skill-inventory` in the task, commit the file |
| A sibling EPIC lands first on `facets.yaml` or `lint.py` | rebase conflict | the later one rebases (RISK-3) |

## Risks / Trade-offs

- **RISK-1 `requirements.yaml` shape differs** (medium, small) → 1.2 reads economy-rules' archived
  design first and adapts the reader only.
- **RISK-2 Owner rejects part of T-1** (medium, small) → one line per skill; caps hold unless a skill
  moves to or from policy (then INV-3 shows it).
- **RISK-3 `workflow-contract`, `agent-contract` edit the same files** (likely, small) → rebase.
- **RISK-4 `evaluate-catalogue` D-7 revises "by posture"** (likely, small) → the D-7 type rule; todo
  OQ-5 for its planner.
- **RISK-5 An outside reader of the keys** (unlikely, medium) → BREAKING line in `CHANGELOG.md`;
  accepted.
- **RISK-6 Legacy snapshots change** when two legacy checks leave (likely, small) → re-take in 1.3
  and 2.7, logged.
- **RISK-7 R/C/P detail lost** (medium, low) → D-7 keeps the domain-fact rule under practice;
  accepted, owner validates DEC-10.

Tests moved: the five `skill_invocation` tests are deleted, their rule gone; the preload cases stay in
`test_repo_lint_negative.py`. The five `description_caps` tests become the `description_caps` fixture
(one `expect` each) and the real-repository run; `make test` in the CI `validate` job still proves the
caps, the sum, the uncapped procedure and the procedure left out of the sum.

## Open Questions

- **OQ-1** Owner confirms T-1 once (outline 2), notably the governance six and `skillery-feedback`.
- **OQ-3** "A methodology owns a workflow" as a check: after the governance workflows exist, with an
  owner's due date.
- **OQ-4** Single-file templates (`ADR_TEMPLATE.md`, `proposal-template.md`, `pert-worksheet.md`,
  `report-template.md`, `postmortem.md`...): mixed or not; `template-split` decides.
- **OQ-6** X-5 read as "retire `invocation` by mapping" (it was never a facet): owner validates.

## Delivery decisions

- **D-1** Legacy snapshots re-taken with the SK-1 advisory note (stage 1): the legacy synthetic trees have no facets.yaml; the three snapshot tests now include the note. Undo: remove the note lines from the snapshots and give those trees a facets.yaml with skill_facets.type.
- **D-3** Legacy snapshots re-taken with the SK-3 exempt line (task 2.8): the synthetic trees have an untyped skill and no bundles.yaml, so `description_caps` reports two exempt entries, shown in `SK1_NOTE`. Undo: remove those two lines from `SK1_NOTE`, or type the skill and add bundles.yaml to the trees.
- **D-2** Owner acceptance of the open questions: on 2026-12-15 the owner accepted, in their words "I accept the recommendations in open questions", the T-1 classification (OQ-1), DEC-2 to DEC-12 and DEC-13's no-go exception (OQ-2) and the reading of X-5 (OQ-6). Undo: reopen the three boxes in `tasks.md`.
- **D-4** Stage 3 (task 3.1): `skill_type_declared` is blocking, so the legacy synthetic trees now have a facets.yaml with a typed skill; this supersedes D-1 (the SK-1 advisory note is gone from the snapshots) and amends D-3 (only the SK-3 exempt line remains in `SK1_NOTE`). Undo: restore the untyped trees and the advisory SK-1 note, and set the level back to advisory in `registry.yaml`.
- **D-5** Epic-end review (stage 3): no Critical finding, nothing fixed. Under the floor, one line each, no follow-up issue opened (the developer may open one): W1 pin `CAPS` names against `skill_facets.type` in a test; W2 rename `SK1_NOTE` to `SK3_EXEMPT` and fix its comment; W3 drop the `invocation` parameter of `_listed` in `tests/test_repo_lint_negative.py`; W4 use a live facet in place of `posture` in `_VOCAB` tests; W5 the 320/200 caps are repeated in the docs while the text says they stand once; S1 "six facets" wording at `AGENTS.md:65`, `docs/development/README.md:132` and `:342`, `creating-skills.md:51` (now five facets plus type); S2 the living specs `catalogue-model` and `catalogue-governance` keep `posture` until the deltas merge at archive (intended).
