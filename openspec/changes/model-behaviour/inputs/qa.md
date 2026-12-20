# Q&A record: model behaviour

**Secondary input, never groomed.** Round 1, sent 2026-12-19 through the main session (the planner
runs as a subagent and cannot ask), answered the same day. Two kinds of answer are kept apart:
**owner's answer** (the owner's own words or choice) and **main session default, shown to the
owner** (the planner's recommendation, taken by the main session and shown to the owner, who did
not object).

## What was read

- Seeds: `seeds/handover-specifications-that-drive-code.md` (sections "What the conceptual model
  must carry", "The constraint ladder (MA 2)", "Work packages" rows 1 and 2, "Order", "Risks",
  "Limits of this analysis"); `seeds/session-brief.md`.
- Skills: `modelling-conventions` (SKILL.md, `references/anti-patterns.md`), `linkml-engineering`
  (SKILL.md, `references/authoring-mechanics.md`, `generation-and-templates.md`,
  `quality-gates.md`), `conceptual-modelling` (SKILL.md), `epic-planning` (SKILL.md and its four
  references), `clarity-gate` (SKILL.md).
- Repo: `AGENTS.md`, `docs/development/README.md` (principles 5 and 6, §9),
  `docs/development/creating-skills.md` (the lean standard), `requirements-dev.txt`,
  `skills/project-setup/assets/templates/root/pyproject.toml.tmpl`, `tests/fixtures/linkml/`,
  `tests/test_linkml_neo4j_generators.py`, the archived change `2026-11-17-test-suite-care`.

## Facts found while reading (verified)

- F-1. Prose budget: `linkml-engineering` counts about 23,560 bytes of the 24,576 allowed (body
  plus references, frontmatter excluded): about 1 KB of headroom. The ladder and the annotation
  vocabulary together will not fit without a trim.
- F-2. LinkML versions differ: `project-setup`'s scaffold pins `linkml==1.12.1`; this repo's
  `requirements-dev.txt` says `linkml>=1.11` and its local venv has 1.11.1; CI installs no LinkML.
- F-3. A sample schema exists: `tests/fixtures/linkml/synthetic/library.yaml` (a class with an
  identifier, a value object with none). Nothing in `tests/` exercises `rules:` or annotations.
- F-4. PLAN invariants (`epic-planning/references/invariants.md`) are numbered per change
  (`INV-1` in each `design.md`); a model invariant would be numbered per schema. The same prefix
  in two scopes makes a bare `INV-1` ambiguous.
- F-5. `conceptual-modelling/SKILL.md` body is about 7.7 KB, above the 6 KB advisory target.

## Round 1

## Q-1: The recorded failure case and the proof
- Asked because: failure-first needs a recorded failure per changed skill; the handover's gap G1
  is an analysis, not an observed agent failure; the ladder is a discipline rule, which needs a
  behavioural baseline, not only probes.
- Answer (main session default, shown to the owner): option (a). Two small scenarios, each run
  once without the change and once with it; the run without is the recorded failure. The runs are
  delivery tasks in the PLAN.
- → DEC-8

## Q-2: What the skills say when the spike says no, or only partly yes
- Asked because: the brief leaves it open; the handover's fallback is a custom template.
- Answer (owner's answer): adopt the annotations anyway. The skill states which targets render a
  rule and on which LinkML version it was proven. No generator template is written. So the spike
  decides what the skill says about generation, not whether the annotations are adopted.
- → DEC-3

## Q-3: How a model invariant's id relates to a PLAN's `INV-` row
- Asked because: one home per fact; F-4.
- Answer (main session default, shown to the owner): option (a). Model invariants are numbered
  within their schema; a PLAN row cites `<schema name> INV-n` and does not restate the rule; one
  line in `epic-planning/references/invariants.md`.
- → DEC-4

## Q-4: Where the room for the new text comes from in `linkml-engineering`
- Asked because: F-1.
- Answer (main session default, shown to the owner): option (a). Trim within `linkml-engineering`
  until the net change fits; no `over_budget` exemption. The main session's rule for all three
  EPICs of the initiative: every byte added to a skill is offset by a cut in the same skill.
  `epic-planning` has 2 bytes left, so the line in `invariants.md` is offset there too.
- → DEC-5

## Q-5: Risks
- Asked because: the risk question of the method.
- Answer (main session default, shown to the owner): option (a). Mitigate RISK-1 by stating the
  version the claim was proven on; accept RISK-2 (rebase) and RISK-3.
- → RISK-1, RISK-2, RISK-3

## Q-6: Which facts must stay true (invariants of this EPIC)
- Asked because: the invariants question of the method.
- Answer (main session default, shown to the owner): option (a), all three: the annotation
  vocabulary is defined only in `authoring-mechanics.md`; the ladder only in
  `linkml-engineering/SKILL.md`; the consistency principle only in `modelling-conventions`.
- → INV-1, INV-2, INV-3 (design.md)

## Understood, to confirm inside the round

- Appetite SMALL. The spike runs during planning, before the PLAN is derived. The provisional
  banner of `conceptual-modelling` is untouched. No file of the sibling `shape-kinds` is needed.
- Answer (main session default, shown to the owner): confirmed. → DEC-1, DEC-7

## Closing round (2026-12-20)

- Model spend for the baseline. Answer (owner's answer): approved; S-1 and S-2 each run once
  without the change and once with it, by a Sonnet subagent (four runs). If a run without the
  change shows no failure, the EPIC stops and changes nothing for that scenario's skill.
  → DEC-8, D-7, tasks 1.1 and 1.9

## Coordination news from the main session (2026-12-19, not questions)

- `shape-kinds` lands first among the EPICs that edit `epic-planning` and
  `conceptual-modelling/SKILL.md`; this EPIC rebases.
- The sibling `interviewing-skill` is renamed `live-conversation`.
- `.worktrees/coding-contracts` (branch `feature/coding-contracts`) holds the code side of the
  handover, nine shaped EPICs, among them `contracts-in-code`; read-only for this EPIC.
- The owner's standing rules for this planning: a gate score of 8.8 or more is accepted; the
  scenario sign-off is not asked.
