# Session brief (the main session's triage, accepted by the owner with "proceed as you proposed")

Secondary input, verbatim from the main session's dispatch, 2026-12-19. Never groomed.

Owner, verbatim, on the whole initiative: "take agent work economy into cnsideration" and "the economy of arcihitecting and modelling must be taken care of as well as the experience of interacting with people ... visual communication preferred to prose but the narrative must be sharp and clear results oriented and effective communictaion".

Scope accepted:
- `proposal.md` template gains three sections, all business view: `Kind` (architecture, modelling, development or general), `Success measure`, `Demo`.
- `design.md` template gains three opening sections: `Assurance tier`, `Records touched`, `Protected changes`.
- `epic-planning` holds the kind and the common core; one table in `references/plan-shapes.md` gives each kind's "done when". `architecture` and `conceptual-modelling` each own their kind's content and exit (which PLAN content, which proof, which agent runs it).
- The readiness check fails a shape with no kind.
- Left out on purpose (YAGNI) unless you find they are needed for the rest to work: the rule that promotes a recurring general shape to a new kind; per-kind rows in `clarity-gate`; the integrity guard; any new script beyond a lint for the new sections.
- Bundles are not re-cut; `epic-planning` stays in `meaningfy-building`.

Findings (verified by reading the files):
- `openspec/schemas/meaningfy/templates/proposal.md` has Parents, Starts after, Why, Appetite, Solution outline, Key decisions, Rabbit-holes, No-gos, What Changes, Capabilities, Impact. No Kind, Success measure or Demo.
- `skills/epic-planning/SKILL.md` line 191 (hand-over table) already asks "Does each success measure name its inputs, its baseline and what must not be used to reach it?"; the template has no section for it. This is the recorded gap.
- There are two copies of the schema: `openspec/schemas/meaningfy/` and `skills/project-setup/assets/openspec-schema/meaningfy/`. The main session did not check how they are kept in step; you must.
- The handover's authors did not read `schema.yaml`, and its risk table says the pinned OpenSpec schema may not be able to require a new section, with a lint script as the fallback. You must find out which it is.
- The handover cites a companion "coding handover" (WP 2 integrity guard, WP 10 assurance tiers) that is NOT available. Nothing in this repo defines an assurance tier (Script, Standard, Critical) as far as the main session knows; check, and if so raise it as a question: what the `Assurance tier` and `Protected changes` sections mean before those packages exist.
- `epic-planning` metadata says `purpose: software-development`; its shaping session already runs architect, model, validate, slice.
- Lead agents: `agents/epic-planner.md`, `agents/system-architect.md`, `agents/conceptual-modeller.md`.
- Owner's standing rules: do the minimum necessary and sufficient, nothing generalised for a future case (YAGNI, hard rule). (A clause that restated a private rule of the owner was removed by the main session on 2026-12-20, before the first commit: this repository is public.)
- Overlap with sibling EPICs: `interviewing-skill` also edits `skills/epic-planning/SKILL.md` and the three lead agents; `model-behaviour` also edits `skills/conceptual-modelling/SKILL.md`. All start; the second to land rebases; say so in the proposal.
