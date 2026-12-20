# Session brief (seed, verbatim)

**Secondary input, never groomed.** The main session's triage of the handover
`handover-specifications-that-drive-code.md`, accepted by the owner with "proceed as you proposed",
2026-12-19. Copied verbatim from the planner's brief.

---

### Session brief (the main session's triage, accepted by the owner with "proceed as you proposed")
Owner, verbatim, on the whole initiative: "take agent work economy into cnsideration" and "the economy of arcihitecting and modelling must be taken care of as well as the experience of interacting with people ... visual communication preferred to prose but the narrative must be sharp and clear results oriented and effective communictaion".

Scope accepted:
- A spike comes first: does the pinned LinkML toolchain render class-level rules and annotations into Pydantic and SHACL? The handover states this is NOT verified and nothing in it was run. The spike ends with yes or no and evidence; its code is not kept.
- If the spike supports it, adopt only: the principle "state where consistency lives" in `skills/modelling-conventions`; the annotation vocabulary for aggregate root, value object and invariant (with an `INV-` id) in `skills/linkml-engineering/references/authoring-mechanics.md`; the elicitation of aggregates and invariants in `skills/conceptual-modelling/SKILL.md`.
- The five-rung constraint ladder as rule text in `skills/linkml-engineering/SKILL.md`. It needs no spike.
- Left out on purpose (YAGNI): lifecycles and transition tables, data classification, the `check-constraints` fixture gate, model versions and breaking-change detection, generator templates beyond what the spike proves is needed. Raise it as a question if you find the kept scope cannot work without one of them.
- What happens if the spike says no is open: the handover's fallback is a custom template that renders a stub while the rule stays an annotation. Bring this to the owner as a question with your recommendation.

Findings (verified by reading the files):
- A grep of `skills/architecture`, `skills/linkml-engineering`, `skills/conceptual-modelling`, `skills/modelling-conventions` finds no aggregate-root marker and no invariant vocabulary. `conceptual-modelling/SKILL.md` says "For each aggregate, instances taken from real cases" but gives no way to mark an aggregate. `modelling-conventions` quick start already uses the term "value object".
- `skills/epic-planning/references/invariants.md` and the `## Invariants` section of a PLAN's `design.md` already exist; `INV-` rows start there today. You must read it and say how model-level invariants relate to it, so that a fact has one home.
- `skills/linkml-engineering/SKILL.md` mistakes table already has "A validation in Python that the schema can state" and "validate one valid and one invalid instance per constraint"; the ladder extends the first.
- `conceptual-modelling/SKILL.md` carries a banner "Provisional pending the first-engagement gate". The handover asks the owner whether to lift it; this is the owner's decision, ask only if this EPIC needs it.
- Where the spike can run is open: this repo is a skills catalogue, not a LinkML project. Check `skills/linkml-engineering/references/generation-and-templates.md`, `skills/project-setup` templates and `skills/linkml-engineering/scripts/` for the pinned LinkML version and any sample schema or test fixture the spike could use, and check `tests/` for existing LinkML tests. Do not run the spike now; say where and how it would run.
- The handover cites a companion "coding handover" (WP 3 contracts in code) that is NOT available.
- Owner's standing rules: do the minimum necessary and sufficient, nothing generalised for a future case (YAGNI, hard rule). (A clause that restated a private rule of the owner was removed by the main session on 2026-12-20, before the first commit: this repository is public.)
- Overlap with sibling EPICs: `shape-kinds` also edits `skills/conceptual-modelling/SKILL.md`. Both start; the second to land rebases; say so in the proposal.
