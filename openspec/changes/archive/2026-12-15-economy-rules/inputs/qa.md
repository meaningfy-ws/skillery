# Shaping and planning record: economy-rules

Session of 2026-12-15. The owner was away: every question below was answered by the planner's
recommendation (R-0027), to be validated by the owner. Answer lines say so.

## Inputs read

| Input | What it gave |
|-------|--------------|
| `proposal.md` (SLICED) | Outline, DEC-1, DEC-2, five open questions (a)-(e) |
| `handover.md` | Next step is shaping; the roadmap's direct fixes are not done |
| `inputs/cross-cutting-decisions.md` | X-1..X-10, binding; cited, never re-decided |
| `inputs/seeds/token-economy-handbook-2026-12-14.md` | Meta principle, four rules, R1, R2, four types, SK/SY/C/CO/LI texts, iteration contract |
| `inputs/seeds/audit-findings-2026-12-14.md` | F-1..F-12; F-11 (three reader conflicts); BU-2, BU-4, BU-5 cited by id |
| `inputs/reaudit-2026-12-15.md` | 1.2 PARTIAL (idle gap wording, 60 minutes); 4.1 OPEN |
| `inputs/slicing-qa.md` | Q-1..Q-4; leftover 1.2 placed here |
| `docs/development/roadmap.md` | Wave order; later EPICs that cite the ids |
| `skills/guardrails/SKILL.md`, `references/adversarial-reader.md`, `assets/session-thresholds.json` | Current text and sizes (body 14,862 + references 9,623 = 24,485 of 24,576 bytes) |
| `openspec/specs/subagent-dispatch`, `company-voice`, `sales-method-ownership`, `legal-contract-practice`, `executive-communication` | The requirements F-11 changes |
| `docs/environment/context-commands.md` l.21-22 | Cache lifetime: 5 minutes by default, 1 hour on a subscription within plan usage |
| `docs/development/README.md`, `governance.md`, `skill-budget.yaml`, `tests/ownership.yaml`, `tests/test_flow_delivery_text.py`, `tests/features/flow-delivery.feature`, `skills/rule-learner` | Where the touches land |
| `openspec/changes/archive/2026-12-14-stage-sessions/` | The model form |

## Round 1: size and scope

## Q: Is the appetite MEDIUM, as provisionally sliced?
- Asked because: F-11 reaches four profile homes, three agents, their Gherkin and five living specs.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: LARGE, three stages — because F-11 cannot be resolved in `guardrails` alone without leaving four bundles contradicting it; rejected: MEDIUM with F-11 cut, which is a scope change R1 escalates.
- → DEC-3

## Q: Should F-11 move to its own EPIC to keep this one MEDIUM?
- Asked because: wave 2 waits for this EPIC's archive.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: keep it here, as stage 2 — because the sliced EPIC names F-11 in its outline and a split is the owner's scope call; rejected: splitting without the owner. Offered as a morning option.
- → DEC-3

## Round 2: the catalogue

## Q: (a) Where does the requirement data file live?
- Asked because: open question (a).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: `skills/guardrails/assets/requirements.yaml` — because X-1 decides it; rejected: none (binding).
- → DEC-4

## Q: Which fields does an entry carry?
- Asked because: later EPICs read the file; lint-contract owns check levels (X-4).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: `id`, `family`, `statement` (one line), `level` (the handbook's scope: skillery, core, bundle, skill, methodology, practice, policy, template, linter, activity), `enforcement` (hook, lint, reviewer, scenario, navigator: the intended mechanism), `source` (handbook, inferred, assigned, audit) — because these are what X-1 lists; rejected: a blocking/advisory or "enforced" field, which lint-contract's registry owns.
- → DEC-4

## Q: Which ids exist, given the handbook numbers some requirements and not others?
- Asked because: X-3 keeps the handbook's names; SK-5..SK-8 appear only in the type table; the BU list is not in the seeds.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: MP-1..MP-4 for the four rules and SK-12 for named models (assigned, X-3); SK-5..SK-8 inferred from the type table; BU-2, BU-4, BU-5 reconstructed from the audit's citations and marked `inferred`; BU-1 and BU-3 left unassigned; C ids written C1..C6 — because nothing may be invented and each inferred row is marked; rejected: guessing BU-1 and BU-3.
- → DEC-5

## Q: (b) Do the four types replace `invocation` and `posture` here?
- Asked because: open question (b).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: no; the types are defined in `requirements.yaml` only — because X-5 gives the facet change to `skill-types`; rejected: none (binding).
- → DEC-6

## Q: Does a lint check guard the catalogue?
- Asked because: the no-go forbids a lint check; an unguarded data file drifts.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: a pytest data test (`tests/test_requirements_catalogue.py`), not a `repo_lint` check — because the no-go targets checks of skills, and lint-contract owns the check contract (X-4); rejected: no test.
- → DEC-15

## Round 3: rules in `guardrails`

## Q: (c) Which section holds R1, R2 and the meta principle?
- Asked because: open question (c); the handbook says "one rule in `guardrails` §5" for R2.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: R1 in §1 (decision bounds), R2 replaces §5's four-eyes bullet, the meta principle as §6's preamble with MP-1..MP-4 — because each lands in the section it already governs, citations of "guardrails §5" stay valid and no section is renumbered; rejected: a new §8, which adds headings and bytes.
- → DEC-7

## Q: How does the change fit `guardrails`' 91 bytes of headroom?
- Asked because: the prose budget fails above 24,576 bytes.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: offset inside the text this EPIC touches (four-eyes bullet, Quick Start's checker paragraph, §6 idle and rule-learner clauses, adversarial-reader §2-§4); if still over, an `over_budget` entry citing economy-rules and core-lean, which the lint removes once within budget — because rewriting `guardrails` is core-lean's; rejected: cutting unrelated text.
- → DEC-8

## Q: (d) Lower `idle_reset_minutes` or change only the §6 wording?
- Asked because: re-audit 1.2.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: wording only; 60 stays — because 60 equals the main-thread cache lifetime on a subscription (`context-commands.md`), and a lower number would offer resets while the cache is warm. Assumed: Meaningfy sessions run on a subscription. Rejected: 5 minutes.
- → DEC-9

## Round 4: F-11

## Q: (e1) Who confirms the reader's criteria under R1?
- Asked because: adversarial-reader §3 has the owner confirm before drafting.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: nobody before drafting; the author takes them from the owning skill's Review profile, drafts, and hands them over with the draft; a correction restarts the reads — because R1 asks only for scope, breaking or irreversible steps, and the send stays the owner's; rejected: keeping the pre-draft wait.
- → DEC-10

## Q: (e2) Does an unattended run keep the reader?
- Asked because: §4 skips both steps in a scheduled run.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: yes; the run starts the reader (read-only) and never sends; a draft is read or marked *unread* — because R2 gives every activity an opponent; rejected: reading at pick-up only. Costs one reader per scheduled draft (RISK-4).
- → DEC-11

## Q: (e3) One reader role per piece, or several?
- Asked because: §1 says one profile per piece.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: one profile per piece; a profile may name several roles, each read by its own fresh reader in one batch; today each names one — because adding roles is `commercial-opponents`' scope; rejected: several profiles per piece.
- → DEC-12

## Round 5: leftovers and the method

## Q: Are the stale stage-merge remnants closed here or by a direct PR?
- Asked because: re-audit 1.2; `guardrails` §6, `rule-learner` L-10, `flow-delivery.feature` and a living requirement still describe compaction at a stage merge.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: here, in stage 1 — because the same §6 lines change and the fix needs a spec delta; rejected: a direct PR.
- → DEC-13

## Q: How does Skillery adopt the iteration contract and scenario evidence?
- Asked because: outline item 4; `scenario-runner` lands later.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: principle 13 "One session, one goal" in the method, a DoD line that each session type a change describes states the six fields, and a DoD line that where `tests/scenarios/` holds a scenario for the changed skill the PR records its result, with a model-spending run behind the owner's approved estimate (X-7) — because present-tense, conditional wording needs no edit when scenario-runner lands; rejected: a future-tense line.
- → DEC-14

## Q: What may `docs/development/token-economy.md` hold?
- Asked because: DEC-1 forbids restating rules.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: the why, the target shape, the mechanics and the reasoning; ids only for the rules, each resolving; a row in the method's §8 register — because the single-source rule; rejected: quoting R1 or R2.
- → DEC-17

## Round 6: test scenarios, invariants, risks

## Q: Which scenarios prove the EPIC?
- Asked because: step 3, the test-scenario interview.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: the `#### Scenario:` blocks of the six spec deltas, plus the catalogue test and the inverted text test — because they are the acceptance tests; sign-off skipped (R-0033).

## Q: Which invariants hold across every write path?
- Asked because: step 4.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: INV-1 catalogue ids unique, patterned, resolving; INV-2 rule text in one home; INV-3 no piece leaving the company is presented as ready without a reader report or *unread* — because each names what breaks if a write path skips it.

## Q: Which risks are accepted?
- Asked because: step 5.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: RISK-1..RISK-6 in `design.md`, each with its mitigation — because none is irreversible.

## Round 7: closing

## Q: Who writes the spec deltas, the attack and the gate at LARGE?
- Asked because: at LARGE the method dispatches named agents; this session may not spawn any.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: the planner writes the deltas, design and tasks inline; the attack and gate run 1 are left to the lead (`plan-attacker`, `gate-runner`) — because the brief forbids subagents and says not to run them at LARGE; rejected: an inline gate at LARGE.
- → DEC-16

## Q: Merge policy?
- Asked because: closing round.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: merge on local gates (X-8) — because binding.

## Round 8: owner answers, 2026-12-15

The owner answered in session (`inputs/cross-cutting-decisions.md`, *Owner answers*, X-11..X-19).
These answers are the owner's, not recommendations.

## Q: Who defines the requirements the seeds do not number (SK-5..SK-8, BU)?
- Asked because: DEC-5 left them `inferred` and BU-1, BU-3 unassigned, waiting for an original table.
- Answer: The owner (X-13): the lead proposes the requirement set and the owner accepts or rejects it; entries are marked `proposed` with the note "proposed by the lead from <seed passage>". BU-1 (a manifest stating the bundle's role) and BU-3 (a README and a CHANGELOG) are now proposed from the handbook's *What a complete bundle ships* (l.178) and C1, C6; no id is left unassigned. The owner's words were "recruitment rule set", read as the requirement set (to confirm).
- → DEC-5, design D-1, D-2

## Q: Where does the no-spend rule live?
- Asked because: X-7 tied model spend to an approved estimate; the owner restated it.
- Answer: The owner (X-12, X-19): it is method, so it goes into a skill: R1 in `guardrails` §1 says a model spend is always escalated, the lead proposes and the owner accepts or rejects, nothing is spent until accepted. R1's catalogue statement names it, so no new id. It costs bytes in `guardrails`; D-5's fallback covers it. A reader subagent inside a working session is not a model spend under X-12 (owner, 2026-12-15: "a reader subagent is not spend").
- → DEC-7, DEC-14, design D-4

## Q: Does F-11 split into its own EPIC?
- Asked because: the morning option of the first report.
- Answer: Kept in scope on the coordinator's instruction after the owner's answers; no reason to split was found. The todo and RISK-6's split offer are removed.
- → DEC-3

## Q: Is the subscription assumption behind `idle_reset_minutes` confirmed?
- Asked because: DEC-9.
- Answer: Not answered; it stays an open todo.
