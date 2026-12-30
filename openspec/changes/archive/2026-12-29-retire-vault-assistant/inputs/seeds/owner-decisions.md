# The owner's decisions and the task of the shaping session

Secondary input. The decisions were relayed by the coordinator of the shaping session on 2026-12-29;
the first is also a comment on issue 688.

## The goal

The nine `vault-*` skills have one home, the `vaultsmith` plugin, and skillery refers to them there.

## Decisions of the owner

| Date | Decision |
|---|---|
| 2026-12-25 | The vault skills are removed here only after vaultsmith's next release. Confirmed again on 2026-12-29. Only 0.1.0 is out. |
| 2026-12-29 | The clean-up in skillery starts now: everything that can be prepared before that release is prepared, and the removal is published only after it. |
| 2026-12-29 | Sales, consulting and legal move to vaultsmith later, in steps, as whole plugins. Nothing of that is in this EPIC, and issue 833 goes with the move of sales. Those plugins are not rewritten here. |

## Added by the coordinator during shaping, 2026-12-29

- The next vaultsmith release is 0.2.0. It has no date.
- The wait must cost nothing: develop stays fit for an ordinary skillery release for as long as it
  lasts, and the part that waits is as small as possible and clearly separate.
- Two EPICs are allowed, one that can close before 0.2.0 and one for the removal; in that case this
  session shapes the first.

## To settle in the proposal, each by recommendation with its reason

1. The order: the dependency entry (830), then the references (831, 832), then the removal (688);
   what can be merged to develop before the vaultsmith release, and what must wait.
2. What the migration note must tell users, also a user without access to the vaultsmith repository.
3. The fallback sentence for a skill that names a vault skill when the plugin is not installed.
4. That the removal is a breaking change and needs a major version; the release is not part of the
   EPIC and needs the owner's yes.

## Not in scope

A callable lint, probes and the evaluation runner for other repositories (issue 690); any change in
vaultsmith; any other bundle.

## A constraint on what is written

Skillery is public and vaultsmith is private. Nothing of vaultsmith's content is copied here; its
name, its version and the install commands are public in the issues.
