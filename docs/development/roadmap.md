# Roadmap: the token-economy initiative

A view, not a source. The order of record is each EPIC's `Starts after:` line in its
`openspec/changes/<id>/proposal.md` (`epic-planning`, step 6 of the shaping session); when this page
and a proposal disagree, the proposal wins and this page is corrected. The slicing record, with the
owner's decisions, is
[`economy-rules/inputs/slicing-qa.md`](../../openspec/changes/economy-rules/inputs/slicing-qa.md);
the seeds (the token economy handbook and the audit of 2026-12-14) sit beside it.

## How the initiative runs

- Every EPIC is shaped in its own fresh session, then planned in another, then delivered one stage
  per session (`epic-planning`, `epic-delivery`).
- PLANs are derived just in time: an EPIC is planned while the one before it is in delivery, never
  all at once. The eight MVP PLANs are the exception: the owner had them all shaped and planned in
  one session on 2026-12-15, so each is re-checked against its predecessors before its delivery.
- EPICs in the same wave touch different files or only share some; all start, the later one rebases.

## MVP (owner, 2026-12-15)

| Wave | EPIC | Appetite | Starts after | State |
|---|---|---|---|---|
| 1 | [`economy-rules`](../../openspec/changes/economy-rules/proposal.md) | LARGE | none | gated 9.0, stages 1 to 3 built, awaiting the owner's open todos and archive |
| 1 | [`initiative-flow`](../../openspec/changes/initiative-flow/proposal.md) | MEDIUM | none | gated 9.1 |
| 1 | [`roadmap-spine`](../../openspec/changes/roadmap-spine/proposal.md) | MEDIUM | none | gated 9.0 |
| 2 | [`lint-contract`](../../openspec/changes/lint-contract/proposal.md) | MEDIUM | `economy-rules` | gated 9.3 |
| 2 | [`scenario-runner`](../../openspec/changes/scenario-runner/proposal.md) | LARGE | `economy-rules` | gated 9.1 |
| 3 | [`skill-types`](../../openspec/changes/skill-types/proposal.md) | LARGE | `lint-contract` | gated 9.0 |
| 3 | [`workflow-contract`](../../openspec/changes/workflow-contract/proposal.md) | LARGE | `lint-contract` | gated 9.0 |
| 3 | [`agent-contract`](../../openspec/changes/agent-contract/proposal.md) | LARGE | `lint-contract` | gated 9.3 |
| 4 | [`dependency-lint`](../../openspec/changes/dependency-lint/proposal.md) | LARGE | `skill-types`, `workflow-contract` | gated 9.0 |
| 4 | [`orca-binding`](../../openspec/changes/orca-binding/proposal.md) | MEDIUM | `workflow-contract`, `agent-contract` | gated 9.1 |

Appetites are the shaped ones. "Gated" means the PLAN passed the clarity gate; every DEC taken "by
recommendation" while the owner was away waits for the owner's validation.

## After the MVP (candidates, no proposal yet)

| EPIC | Appetite | Would start after | Delivers |
|---|---|---|---|
| `review-profiles` | LARGE | `skill-types` | A `## Review profile` in every producing practice, and its check (R2, SK-5) |
| `commercial-opponents` | LARGE | `workflow-contract`, `review-profiles` | Opponents for estimation, Meaningfy's side of proposals, contract reads per party; sales and contract gates |
| `decision-package-method` | MEDIUM | `workflow-contract`, `review-profiles` | A consulting workflow with lead and opponent |
| `design-opponents` | MEDIUM | `workflow-contract`, `review-profiles` | An attack on each ADR; an agent opponent before the domain expert |
| `vault-lifecycle-method` | MEDIUM | `workflow-contract` | A workflow for `vault-project`, `vault-resume`, `vault-capture` |
| `template-split` | LARGE | `skill-types`, `scenario-runner` | Templates of 15 mixed skills move to copy scripts with copy tests (SK-10) |
| `policy-cards` | LARGE | `skill-types` | Rule ids and data files for policies (SK-9); paste cards for practices (SK-8) |
| `core-lean` | MEDIUM | `policy-cards` | Smaller `guardrails` and `test-strategy`; the place of `technical-writing` (CO-5, CO-6) |
| `release-opponents` | SMALL | `workflow-contract` | An opponent for each release-workflow phase (SK-5); named by `workflow-contract` DEC-16 |
| `docs-opponents` | SMALL | `workflow-contract` | An opponent for the documentation phases other than the cold read (SK-5); `workflow-contract` DEC-16 |
| `devops-opponents` | SMALL | `workflow-contract` | An opponent for each devops-workflow phase (SK-5); `workflow-contract` DEC-16 |
| `reference-sorting` | MEDIUM | `dependency-lint` | Declares or removes the undeclared skill mentions and turns `dependency-lint`'s mention and layer checks blocking (its DEC-5) |
| `phase-coverage` | SMALL | `dependency-lint` | Gives every orphan phase and skill an owner and turns LI-6 blocking (`dependency-lint` DEC-5) |
| `next-session-note` | MEDIUM | `workflow-contract` | Navigator names the next session at a phase exit; cut from `workflow-contract` (X-10), seeds in its `handover.md` |

## Open changes that interact

- `evidence-scope` (gated): deliver early; `scenario-runner` scores rest on it.
- `evaluate-catalogue`: re-shaped to start after `scenario-runner` (owner, 2026-12-15).
- `context-economy` (evidence): its measurements are `scenario-runner`'s first baseline; its
  `omitClaudeMd` question moved to `agent-contract`.
- `commercial-portfolio`: deferred, outside this initiative.

## Direct fixes, no EPIC

The audit's "six skills without a trigger probe" (F-8) is not a fix: they are procedures, never
listed, and their probes were removed on purpose (`d4375d32`); `lint-contract` DEC-9 reports them as
exempt instead.

- `docs/environment/navigator.md` still says a stage merge offers no fresh session (the code does).
- `CHANGELOG.md` 4.1.0 highlight says "one session per EPIC"; it is one per stage.
- The leftover `openspec/changes/stage-sessions/deviations.md` after its archive.
- `epic-delivery` docs stage: say that the code review set is skipped.
