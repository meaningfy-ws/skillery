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
  all at once.
- EPICs in the same wave touch different files or only share some; all start, the later one rebases.

## MVP (owner, 2026-12-15)

| Wave | EPIC | Appetite | Starts after | State |
|---|---|---|---|---|
| 1 | [`economy-rules`](../../openspec/changes/economy-rules/proposal.md) | MEDIUM | none | sliced |
| 2 | [`lint-contract`](../../openspec/changes/lint-contract/proposal.md) | MEDIUM | `economy-rules` | sliced |
| 2 | [`scenario-runner`](../../openspec/changes/scenario-runner/proposal.md) | LARGE | `economy-rules` | sliced |
| 3 | [`skill-types`](../../openspec/changes/skill-types/proposal.md) | LARGE | `lint-contract` | sliced |
| 3 | [`workflow-contract`](../../openspec/changes/workflow-contract/proposal.md) | LARGE | `lint-contract` | sliced |
| 3 | [`agent-contract`](../../openspec/changes/agent-contract/proposal.md) | MEDIUM | `lint-contract` | sliced |
| 4 | [`dependency-lint`](../../openspec/changes/dependency-lint/proposal.md) | LARGE | `skill-types`, `workflow-contract` | sliced |
| 4 | [`orca-binding`](../../openspec/changes/orca-binding/proposal.md) | LARGE | `workflow-contract`, `agent-contract` | sliced |

Appetites are provisional until each EPIC is shaped.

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
