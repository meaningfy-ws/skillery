# Q&A record: architecture records

**Secondary input, never groomed.** Round 1 sent 2026-12-20 through the main session (the planner
runs as a subagent and cannot ask). Answers are recorded as **owner's answer** or **main session
default, shown to the owner**.

## What was read

- Seeds: `seeds/handover-modelling-architecture.md` and `seeds/handover-living-specification.md`
  (full texts since 2026-12-21, when the owner published them here; pointers before that);
  `seeds/handover.md` (the coding handover, added the same day); `seeds/session-brief.md`.
- Skills: `architecture` (`SKILL.md`, `references/architecture-index-page.md`, the headings of
  `business-requirements-to-architecture.md` and `use-cases-cockburn.md`, `assets/ADR_TEMPLATE.md`,
  `assets/use-case-template-blue.adoc`); `epic-planning` (`SKILL.md`, `references/seed-intake.md`,
  `references/golden-thread.md`); `meaningfy-code-review` (the `design` lens row);
  `project-setup` (`scripts/scaffold.sh` docs, model and quality sections,
  `references/architecture-guardrails.md` on `code-anatomy.md`, the docs templates
  `antora.yml.tmpl`, `antora-playbook.yml.tmpl`, `nav.adoc`, `pages/architecture/index.adoc`,
  `pages/requirements/index.adoc`, `assets/templates/root/pyproject.toml.tmpl`,
  `assets/templates/quality/`); `assurance-profile` (`assets/tiers.tsv`).
- Repo: `AGENTS.md`; `quality/README.md`; `tools/repo_lint/lint.py` (`_prose_size`,
  `prose_budget`); `openspec/schemas/meaningfy/templates/design.md`; `docs/rules/` (P-0004,
  P-0006, P-0010); the archived changes `2026-12-20-shape-kinds` (`proposal.md`, the seed
  pointer), `2026-12-20-model-behaviour` (`proposal.md`, `inputs/qa.md`, `evidence/spike.md`),
  `2026-12-20-assurance-profile` (`design.md` DEC-11).

## Facts found while reading (verified)

- F-1. Prose headroom measured with `tools/repo_lint/lint.py` on this branch (budget 24,576
  bytes): `architecture` 40, `project-setup` 110, `epic-planning` 151, `linkml-engineering` 1,033,
  `meaningfy-code-review` 14,573, `assurance-profile` 21,861, `spec-stewardship` 18,610,
  `technical-writing` 16,511.
- F-2. A scaffolded project already keeps its architecture inside the Antora ROOT module:
  `docs/modules/ROOT/pages/architecture/index.adoc`, `.../adr/`, `.../requirements/`. The
  `architecture` skill says `project-setup` owns where architecture files live, but `project-setup`
  states no path in its prose; only the templates and `scaffold.sh` fix it.
- F-3. Antora reads a content source only below its `start_path` (`docs` in the playbook template),
  laid out as `modules/<name>/pages|partials|examples|attachments`. A folder `architecture/` at the
  repository root is outside it: the site could show it only through generated copies or a second
  component with its own `antora.yml` and `modules/` layout. (From Antora's documented model;
  confirmed in the spike.)
- F-4. `scaffold.sh --no-docs` skips the Antora pillar; the product archetype creates `model/` at
  the root; the Script tier creates no `openspec/`, `model/` or `.importlinter`.
- F-5. `linkml==1.12.1` is in the scaffold's `dev` dependency group for every code archetype; this
  repo's venv has 1.11.1; no CI workflow installs LinkML.
- F-6. Prefixes: `CT-`, `RK-`, `XC-`, `TB-` appear nowhere in skills or docs; `C-<n>` appears once
  (`formal-reasoning/references/rules-from-text.md`, an unrelated example); `CC-` is taken by the
  `cosmic-python` catalogue (`CC-DIP`, `CC-*`); `RISK-<n>` is minted per change in each PLAN.
- F-7. The ADR template's Confirmation is free text with no strength; the `design` lens reviews
  "each touched ADR's Confirmation" and flags an automatable one not automated.
- F-8. `golden-thread.md` names `DEC-`, `EPIC-`, `ADR-`, `RISK-` and calls the upper rungs
  convention only, "waiting on the architecture-documentation standard".
- F-9. The scaffold installs project scripts into `scripts/quality/` (lines 433 to 437) and the tier
  registry as `scripts/quality/assurance-tiers.tsv`; a new project check is a `tiers.tsv` row, a
  Makefile target and an installed script (assurance-profile DEC-11).
- F-10. The three sibling worktrees (`living-specification`, `use-case-requirements`) hold no files
  for their change yet: there is no vocabulary to cite by file today.

## Round 1 (sent and answered 2026-12-20)

Every answer below is a **main session default, shown to the owner**; the owner has not answered
any of them himself.

## Q-1: Where the records live (the source folder for the whole initiative)
- Asked because: the handover names three places (root `architecture/`, `openspec/architecture/`,
  a documentation-site module); F-2, F-3, F-4.
- Answer (main session default, shown to the owner): decided by the spike, by this rule. Test (C)
  `docs/modules/architecture/` and (A') `architecture/` at the repository root as a second Antora
  start path of the same content source, with its own `antora.yml`, same component and version.
  Choose A' if it shows the records in the site as written with nothing more than that
  `antora.yml` and one playbook line, no generator and no copy step; otherwise C. Listed for the
  owner at the close.
- → DEC-1

## Q-2: The record form, chosen by the spike
- Asked because: the brief's hypothesis (prose with a typed header) and the handover's
  alternative (plain tables and a script) both need evidence.
- Answer (main session default, shown to the owner): option A. The form with the least
  hand-written code that fails all six cases and that the owner reads as written on GitHub and in
  the site.
- → DEC-2

## Q-3: New identifier prefixes
- Asked because: F-6; ids must resolve uniquely across the record set.
- Answer (main session default, shown to the owner): option A. `CT-` contract, `C-` component,
  `RK-` standing risk, `XC-` cross-cutting rule.
- → DEC-3

## Q-4: Enterprise Architect models
- Asked because: an owner decision in the modelling handover.
- Answer (main session default, shown to the owner): option A. The text records are the source;
  an Enterprise Architect model is a view drawn from them. Listed for the owner at the close.
- → DEC-4

## Q-5: The golden thread's provisional note
- Asked because: F-8; an owner decision in the modelling handover.
- Answer (main session default, shown to the owner): option A. The note stays unchanged.
- → DEC-5

## Q-6: The recorded failure case
- Asked because: failure-first; the handovers' gaps are analysis.
- Answer (main session default, shown to the owner): option B. No paid agent run (no spend
  without the owner's dated acceptance). The failure is the scaffold templates as found plus a
  fixture with a dangling reference that nothing rejects today.
- → DEC-6

## Q-7: Tier levels of the new check
- Asked because: a project check is a `tiers.tsv` row (F-9).
- Answer (main session default, shown to the owner): option A. Off for Script, enforced for
  Standard and Critical; the check validates only what exists.
- → DEC-7

## Q-8: The `design` lens
- Asked because: F-7.
- Answer (main session default, shown to the owner): option A. One line extends the lens from
  each touched ADR's Confirmation to each touched record's.
- → DEC-8, dropped 2026-12-21 (MA 5's matter; `evidence/decisions-log.md`); the id is not reused

## Q-9: Appetite and kind
- Asked because: the method asks for both.
- Answer (main session default, shown to the owner): option A, LARGE, kind general; if after the
  spike the migration of the docs templates is small enough for MEDIUM, say so and take MEDIUM.
  Nothing beyond the minimum for one folder.
- → Appetite, Kind (proposal.md)

## Q-10: Risks
- Asked because: the risk question of the method.
- Answer (main session default, shown to the owner): all six accepted with the handling proposed.
- → RISK-1 to RISK-6

## Q-11: Invariants of this EPIC
- Asked because: the invariants question of the method.
- Answer (main session default, shown to the owner): the five accepted: unique ids; every
  reference resolves to a record of the expected kind; a planned record names its change; a
  reviewed Confirmation has a reason; the record schema has one home.
- → INV-1 to INV-5 (design.md)

## Q-12: What the EPIC must prove
- Asked because: the test-scenario interview.
- Answer (main session default, shown to the owner): accepted as listed, nothing added: the
  fixture passes silently with exit 0; each of the six cases prints one line naming file, record
  and field and exits non-zero; at the Script tier the check is off. No sign-off is asked (R-0033).
- → the spec scenarios

## Q-13: The spike
- Answer (main session default, shown to the owner): approved: `linkml==1.12.1` and Antora from the
  public registries into `/tmp`.
- → DEC-2, `evidence/spike.md`

## Q-14: The schema's id
- Asked because: the schema's own `id` was a planner assumption (gate run 1 of the revised PLAN).
- Answer (owner, 2026-12-21): yes, `https://github.com/meaningfy-ws/skillery/quality/architecture-records/`.
- → DEC-9

## Q-15: `refines` Blue to White
- Asked because: DEC-2 and the spec named the direction; nothing decided the check enforces it.
- Answer (owner, 2026-12-21): yes: only a `UC-B` row carries `refines`, and each id it names is a
  `UC-W`. Whether a Blue row must carry it was not decided: it stays optional (D-3, assumed).
- → DEC-2, D-3, INV-8, task 2.3, spec

## Understood, to confirm inside the round
- Claims C-1 to C-10 as returned on 2026-12-20 (starts after `living-specification`; the seven
  kinds; no fitness test; read-back fields and check 15 out; the arc42 table out; no per-component
  tier; fixture proof as an assumption; byte offsets; the wiring; rendering is `generated-views`').
- Answer (main session default, shown to the owner): confirmed as written.

## Coordination news from the main session (2026-12-20, not questions)
- `living-specification`'s decided statuses are draft, planned, present; it records a read-back as
  one line in the deriving change's `inputs/qa.md` and leaves the read-by field of a record to this
  EPIC; its skill goes in the `meaningfy-architecture` bundle.
