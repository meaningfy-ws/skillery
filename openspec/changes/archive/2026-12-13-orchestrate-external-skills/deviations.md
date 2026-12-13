# Deviations: orchestrate-external-skills

Where what was delivered differs from the EPIC and PLAN, with the reason. The owner validated each
one at demo 4 (`evidence/acceptance-4.md`, 2026-12-13).

- **DV-1: the second success measure is not met (DEC-7, DEC-14).** "On each known conflict the
  Meaningfy rule still wins with the external skill loaded" held in 1 of 12 override runs
  (`evidence/proof-overrides.md`). A prompt that names an external skill directly loads it alone,
  so neither the orchestrator nor a Meaningfy skill reaches the model. A description cannot fix this
  (D-48), and the fix, a hook, is a no-go of this EPIC ("No hook, no mod"). The owner accepted it
  as RISK-16, with a follow-up EPIC for the hook. The limit is stated for users in `CHANGELOG.md`
  and `docs/environment/external-dependencies.md`.
- **DV-2: the third success measure is met in part (DEC-14).** No external skill took a prompt
  from a Meaningfy skill. Three trigger sets, `sales-qualification`, `cosmic-python` and
  `technical-writing`, are under 90% with the external skills installed, and were already under it
  before (`evidence/proof-triggers.md`). The drop is not significant over one run per query. The
  owner accepted it as RISK-17, with a follow-up to sharpen the three descriptions (D-50).
- **DV-3: the trigger proof method (D-16).** The trigger sets ran once per query against the real
  installed skills, scored in Langfuse, instead of three runs of `run_eval` with no skillery plugin
  installed. `run_eval`'s workers counted false misses (D-49).
- **DV-4: opencode (DEC-14).** The opencode install gap is moot; opencode is retired (P-0008, D-28).
- **DV-5: the description of `skill-orchestration`** carries the clause "and whenever a
  non-Meaningfy skill is used" (D-48), which the proof showed does not work. It stays until the
  hook EPIC revisits it with a routing rerun (D-51).
