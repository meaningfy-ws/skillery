# Q&A record: skill-types

Secondary, preserved, never groomed. The owner was away ("ask me nothing, I trust your decisions");
under R-0027 every question was answered by the planner's recommendation, to be validated by the
owner (R-0012, todos in `tasks.md`). Cross-cutting decisions X-1 to X-10
(`../../economy-rules/inputs/cross-cutting-decisions.md`) are binding and are cited, not re-asked.

## Inputs read (2026-12-15)

- `proposal.md` (SLICED, with "Open for shaping").
- `../economy-rules/inputs/`: `seeds/token-economy-handbook-2026-12-14.md` ("How Skillery is
  organised today", "Skill types: four classes", "Skill requirements by type", "The deterministic
  linter"); `seeds/audit-findings-2026-12-14.md` (F-1 and the per-skill table with proposed types);
  `reaudit-2026-12-15.md` (item 3.2 open); `cross-cutting-decisions.md`.
- `../economy-rules/proposal.md`, `design.md` (D-1: `requirements.yaml` top-level `types:`),
  `specs/economy-rules/spec.md`.
- `../lint-contract/proposal.md`, `design.md` ("The check contract", D-2 snapshots, D-6
  `probe_coverage` reads `_procedures`, D-7 legacy ratchet), `tasks.md` (OQ-4), `inputs/qa.md`.
- `../workflow-contract/proposal.md`, `../agent-contract/proposal.md`,
  `../dependency-lint/proposal.md`; `docs/development/roadmap.md`.
- `archive/2026-12-13-agent-runtime/`: `proposal.md` (DEC-6, DEC-8), `design.md` (D-1 caps, D-2
  "Skill type is `metadata.invocation`"), `tasks.md` 2.3, 2.4.
- Living specs: `catalogue-model`, `skill-listing-budget`, `catalogue-governance` ("A skill fix names
  its posture").
- Code: `tools/repo_lint/lint.py` (`INVOCATIONS`, `_invocation`, `_procedures`, `skill_invocation`,
  `procedure_preload`, `description_caps`, `facets_declared`), `tools/skill_inventory.py`
  (`load_facets`, `facet_gaps`, `render_by_facet`, `render`), `tests/test_repo_lint_negative.py`,
  `facets.yaml`, `skills/*/SKILL.md`, `agents/*.md`, `skills/guardrails/assets/session-thresholds.json`.
- Docs naming the two keys: `docs/development/README.md` (§2 description caps, §3 posture),
  `creating-skills.md`, `skill-template.md`, `agent-template.md`, `catalogue-architecture.class.puml`;
  `../evaluate-catalogue/design.md` (D-7 "revision by posture").
- Searched with no hit: `mods/`, `quality/`, `hooks.yaml`, `.github/` for either key.
- GitNexus impact on `_procedures` (LOW), `skill_invocation` (MEDIUM, five tests), `description_caps`
  (MEDIUM, five tests), `load_facets` (LOW), `render_by_facet` (LOW); index 64 commits behind HEAD,
  so indicative.

## Findings that changed the shaping

1. **`agent-runtime` did type the skills, under another name.** Its D-2 made `metadata.invocation`
   the skill type (44 entry, 9 reference, 6 procedure) and chose not to call it `type` because agents
   have a `type`. The re-audit found no `type:` field because the field is named `invocation`.
2. **`invocation` was never a facet.** It lives in the lint (`INVOCATIONS`), not `facets.yaml`, and it
   drives three things: the `procedure` ↔ `disable-model-invocation` pairing, the agent preload
   refusal (`_procedures`, also read by `lint-contract`'s `probe_coverage`), and the listing caps.
3. **The nine `reference` skills are the audit's nine policies**, name for name. The caps therefore
   carry over to types without one description changing.
4. **`posture` has a live rule**: `catalogue-governance` "A skill fix names its posture" and
   `docs/development/README.md` §3; the open `evaluate-catalogue` cites it (its D-7).
5. **Mixed skills**: 13 skills not typed `template` hold a `templates/` folder; they are exactly the
   13 the audit table marks "+ template". The audit's summary says 15; its table does not show 15.
6. **Nothing outside the repository reads either key** that the search could find; Claude Code reads
   `disable-model-invocation`, not `metadata`. Assumed, not proven (RISK-5).

## Round 1 (2026-12-15): the proposal's open list

## Q: What did `agent-runtime`'s DEC-6 do when it "typed the skills", and what can be reused?
- Asked because: proposal "Open for shaping" 1.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: it added
  `metadata.invocation` (D-2, under its DEC-8; DEC-6 moved issue #445 there). Reuse it as the
  mapping: `procedure` stays as the flag `disable-model-invocation: true`, `reference` becomes
  `policy`, `entry` becomes `methodology` or `practice`; `invocation` retires — because each of its
  three jobs survives without it (finding 2, 3); rejected: keeping two fields that answer
  overlapping questions.
- → DEC-2

## Q: What reads `invocation` and `posture`, and does anything outside the repo depend on them?
- Asked because: proposal "Open for shaping" 2.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: in the repo, the lint
  (three checks and a helper), the catalogue map, three living specs, five docs and the open
  `evaluate-catalogue`; outside, nothing found. Each reader gets a task or a todo; the CHANGELOG says
  BREAKING — because a grep is not proof of absence; rejected: a compatibility period.
- → DEC-9, DEC-10, RISK-4, RISK-5

## Q: What is the primary type of a mixed skill while it waits for its split?
- Asked because: proposal "Open for shaping" 3.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: the type the audit lists
  first, which is how the skill is loaded today; the skill is "mixed" when it is not a template and
  holds a `templates/` folder — because that rule is deterministic and reproduces the audit table;
  rejected: a hand-kept list.
- → DEC-6

## Q: Does `type` become a seventh facet, or replace two of the six?
- Asked because: proposal "Open for shaping" 4; X-5.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: it replaces `posture`
  (`invocation` was never one of the six), in a `skill_facets:` block read for skills only, so agents
  keep five facets and their own `type:` — because a skill type means nothing for an agent and a
  top-level skill key would leave the Agent Skills keys the lint holds; rejected: a seventh facet
  for all.
- → DEC-3

## Round 2 (2026-12-15): the form

## Q: Where are the four type names defined?
- Asked because: CO-2 (defined once) against X-5 (a facet in `facets.yaml`).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: in `requirements.yaml`;
  `facets.yaml` repeats the names with one line each and a test pins the two equal — because
  `catalogue-model` keeps `facets.yaml` the one vocabulary the readers use; rejected: the lint reading
  `requirements.yaml`.
- → DEC-4

## Q: How are the governance skills typed?
- Asked because: DEC-1 merges governance into methodology; none of the six has a workflow file.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: methodology, as DEC-1 and
  the handbook's examples (`rulebook`, `skill-orchestration`) say; their missing workflow files are on
  the work list — because DEC-1 is the owner's; rejected: practice by today's loading. This replaces
  the slice's draft scenario "a methodology without a workflow fails the lint" (`git show
  HEAD:openspec/changes/skill-types/specs/skill-types/spec.md`): with DEC-1 it would fail six skills
  at once.
- → DEC-5, DEC-8

## Q: Is the mixed list a check?
- Asked because: proposal outline 4 says "advisory"; the check contract makes an advisory check carry
  an owner and a due date.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: no; a generated section of
  the catalogue map, drift-tested like the rest — because a mixed skill still has one type, and a due
  date would be invented; rejected: an advisory check.
- → DEC-7

## Q: Which checks, and when blocking?
- Asked because: outline 3; X-4; `lint-contract` DEC-2 and OQ-4.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: `skill_type_declared`
  (SK-1) advisory in stage 1, blocking in 3.1 once the catalogue passes it; `skill_invocation`
  deleted, its guard kept as the INV-6 pin of the six hidden names; `description_caps` moved onto the
  contract, cap by type (SK-3). Revised after the plan attack (S2, S3): advisory first lets each
  per-bundle migration task check its own T-1 rows; the advisory `due` is the date the row lands, read
  from the commit (DEC-13), so no date is invented; a list type is reported once, by
  `frontmatter_keys` (M6).
- → DEC-8, DEC-9, DEC-13

## Plan attack fold-in (2026-12-15)
- Findings: 3 SERIOUS, 6 MINOR, no sink; all folded into `design.md` and `tasks.md`.
- S1: a missing `type` is not a `facet_gaps` gap (D-6); the generator fails only on an unknown one.
- OQ-6: D-1's separate `skill_facets` block is a literal deviation from X-5 ("adds the `type`
  facet"); justified by DEC-3 (agents keep a top-level `type:` of another vocabulary, so one shared
  facet would mix two vocabularies). To validate by the owner.
- OQ-4: no owner yet; template-split is a post-MVP candidate in `docs/development/roadmap.md` with
  no proposal.

## Round 3 (2026-12-15): what it must prove, invariants, risks

## Q: What must the EPIC prove?
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: the scenarios of the four
  spec deltas — an untyped skill, a list, an unknown value, a practice with a workflow file, a left
  `posture` key each fail; the caps follow the type; a procedure is found by its flag; the map lists
  the 13 mixed skills and the six methodologies without a workflow — rejected: Gherkin features (no
  agent behaviour changes, X-8).

## Q: Which facts must stay true?
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: INV-1 to INV-6 of
  `design.md#invariants`; rejected: none.

## Q: What could go wrong in the world around it?
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: RISK-1 to RISK-7 of
  `design.md#risks--trade-offs`, mitigated or accepted as written.

## Closing round (step 8), taken at the recommendation

1. Gate gaps: not yet scored (LARGE; plan attack folded in, gate run 1 by `gate-runner` next).
2. Scenario sign-off: skipped (R-0033); the scenarios are the spec deltas' `#### Scenario:` blocks.
3. RISK-1 to RISK-7: accepted with their mitigations.
4. Merge policy: the repository's `merge-on: local-gates` (X-8).
5. External libraries: none new.
