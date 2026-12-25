# From an initiative to a backlog of EPICs

An initiative becomes several EPICs in this order:

1. **Architect** the initiative: use cases, drivers, decisions, C4 views (`architecture`).
2. **Model** the new concepts at concept level (`conceptual-modelling`).
3. **Validate** before slicing: the walkthrough and spikes (`architecture`), the model validation
   when the model changed. A use case step with no home, or a driver with no decision, goes back to
   step 1.
4. **Sort each need by owner.** What any consumer of one of our libraries would need goes to that
   library, as an issue or its own EPIC there; what only this product needs stays here. In doubt,
   ask the developer with a recommendation (default: the library).
5. **Slice** the architecture into EPICs, each one vertical slice that delivers or enables a use
   case and fits one appetite. Shape each with the skill's workflow; keep the evidence of step 3 in the
   change that needs it.
6. **Order** the EPICs: dependencies first (library work before the EPIC that needs it), then
   value, in each EPIC's Rabbit-holes or Why. **EPICs depend on EPICs, never stages on stages.** Each
   proposal names the EPIC it starts after, archived (`Starts after: <id> archived`), or `none`. No
   task or stage names another EPIC's task or stage: split that part off as a later EPIC, or start
   the whole EPIC after the other is archived. Two EPICs that only edit the same files both start;
   the second to land rebases, and its proposal says so. Where the repository keeps
   `openspec/roadmap.yaml`, record each EPIC and its `starts_after` there (`spec-stewardship`,
   *The roadmap*).

**Branch and checks.** The initiative's EPICs are shaped and planned on the initiative's branch
(`meaningfy-git-workflow`), spine files only, in one session the owner compacts between EPICs, or each
in a planner subagent. When planners run as subagents, the main session starts each LARGE PLAN's
`plan-attacker` and `gate-runner`, because a subagent cannot start another. Before the PR, the lead
checks the plans together for a file two EPICs edit (order named in `Starts after:`), a definition
both create (one owns, one cites) and a skill whose summed edits pass its prose budget (both Risks
name it); one log line `cross-check <date>: <n> clashes; fixed in <ids>`. Every change validates
with the pinned OpenSpec, never a global one. The owner merges the PR once the check is logged
and every PLAN is gated, except those that wait for an archive (P-0017, the skill's step 5).
