<!-- The brief of one cluster subagent, used only when the owner asked for subagents (the fan-out
branch of apply). Per cluster: one shaping subagent, then, after its report, a fresh planning
subagent with goal "plan". Replace each <placeholder>; keep every field. -->

# Cluster brief: <cluster name>, <shape | plan>

- **Model:** <model, always explicit>.
- **Type:** `general-purpose`, run in the background.
- **Goal:** <shape: re-shape `<main>` into one EPIC that absorbs the cut below | plan: derive the
  clarity-gated PLAN of the re-shaped `<main>`, from its committed proposal>. Load `epic-planning`.
- **Decision:** the owner's decision for this cluster, <date>, "<owner's words>": main `<main>`,
  absorbed <ids>, deferred <ids>. Nothing beyond it is merged, deferred or re-shaped.
- **Folders owned:** `openspec/changes/<main>/`, <each absorbed or deferred change folder>. Nothing else.
- **Forbidden:** `openspec/roadmap.yaml`, `CHANGELOG.md`, any other change folder, `skills/`,
  `agents/`, `tests/`, commits. The lead owns these.
- **Rules:** a merge is a cut within the appetite of `<main>`, not a union; cite DEC and task ids,
  never line numbers; rename no id outside the owned folders, list the renames needed; budget
  `design.md` against the size cap while writing.
- **Opponents:** plan goal only: the attack by `plan-attacker`, gate run 1 by `gate-runner`, the
  gap check inline; pass at ≥9/10 or with every listed gap closed, 8.8 only when the owner accepts it (R-0005).
- **Deferral notes and todos:** in each deferred EPIC, the note of `deferral-note.md` quoting the
  decision above; its todos in that EPIC's `tasks.md`.
- **Checks:** `openspec validate <main> --strict`, `make lint`; a finding outside the owned folders
  is reported, not fixed.
- **Report:** at most 40 lines: stages, tasks, gate scores, DEC ids, renames needed, edits the lead
  must make, questions for the owner, learning log.
