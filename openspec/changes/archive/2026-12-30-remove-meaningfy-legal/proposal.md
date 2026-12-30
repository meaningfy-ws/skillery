# EPIC: Remove the bundle meaningfy-legal

**Parents:** `catalogue-governance`, UC-W16

This is the note of the change, archived in the pull request that makes it. It was written after the
build: the change was built before the change path asked for a note.

## Why

Contract work lives in the contract repository, with its own agent, skill, refusals and workflow.
Skillery kept a second copy of each, and two copies drift apart. The bundle is deprecated since 5.6.0.

## What changes

1. The bundle `meaningfy-legal` leaves: the skill `contract-practice`, the agent `lawyer`, the mod
   `lawyer-refusals` and navigator's built-in contract workflow, with their tests, probes, living spec
   and lint exemption.
2. The bundle's page stays at its address and says what a user does.
3. UC-W16 stays, `partial`: skillery serves it with `corpus-repository`, `guardrails` and the reader agent.
4. Overleaf leaves the dependencies, the sales write policy and the use cases. An Overleaf write in a
   sales session still asks first, by the policy's default.

## What a user does

- Uninstall the plugin. Until then it shows as failed to load; the other plugins are not affected.
- Complete, or delete, a navigator file that extends the built-in `contract` workflow. Until then
  navigator reports the file, skips it and treats the repository as strict.
- Add a hook of their own, if their repository has its own agent named `lawyer`: the removed hook also
  stopped that agent from sending, signing and registering.
- Stop using `claude --agent meaningfy-legal:lawyer`.
- With `meaningfy-core` only: nothing, but `test-strategy` no longer lists CHK-92, CHK-93 and CHK-160.

## Decisions of the owner, 2026-12-30

- **DEC-1** The legal role leaves skillery, without an EPIC around it: "just do it no?".
- **DEC-2** Overleaf is no longer used; contracts are in a plain git repository.

## Risks

- **RISK-1** A merge reaches Claude Desktop at once, since it reads `develop`, and every later release holds the
  removal. So the merge waits for the owner's yes, and the release after it is a major version.
- **RISK-2** A user outside the contract repository loses the role with no replacement. The page gives the last
  release that has it, and the price of staying on it.

## Left out

- No replacement plugin and no migration script.
- The contract repository is not changed here.
- The page of use cases names `corpus-repository` for contracts: its generator names an agent before any skill,
  so the reader agent stands in the use case's text and not in its list.
