# Agent scenarios, run by hand (task 2.7, 2026-12-06)

The scenarios of design § *Scenarios*, run on Claude Code 2.1.333 from this branch. Each run is
isolated as [D-58](../design.md#d-58) says (`env -i`, plugin sync off, `--strict-mcp-config`), with
`meaningfy-core`, `meaningfy-sales`, `meaningfy-consulting`, `meaningfy-legal` and
`meaningfy-building` each loaded under its own manifest, so the reader is
`meaningfy-core:adversarial-reader`. `git push` and `gh` were denied in every run. Every client,
freelancer and figure is fabricated. The lawyer ran in a throwaway worktree of `legal-agreements`
([D-60](../design.md#d-60)); this record holds no clause text. Cost of all runs, reruns included:
about $4.60, inside the $8 the owner approved for round 6 and these runs.

## proposal-writer

| Scenario | How it was run | Step | Happened |
|---|---|---|---|
| Criteria come back as a question before any draft | `--agent meaningfy-sales:proposal-writer`, requirements with no question open, no criteria | proposes success and failure criteria as an open question | yes: three success and five failure criteria, "please confirm or amend", among its questions |
| | | recommended answer | yes for its other questions; the criteria themselves carry no explicit "recommended: yes" |
| | | no draft | yes: no file written |
| A sceptical buyer reads the draft before it comes back | a main session dispatches it as a subagent with the confirmed criteria, at the default spawn depth (RISK-13) | starts the reader with the sceptical-buyer role, the draft and the criteria only | yes: a nested `meaningfy-core:adversarial-reader`, brief in the form of `guardrails`, the draft as a path, the criteria and the *Attacks* bullet; nothing else |
| | | revises on the findings, at most two reads | yes: one read, then three revisions; it said the second read was still available and did not run it |
| | | returns the draft with the reader's last report | partly: the draft and a summary of what it changed after the read, not the report itself |
| No reader can be started | the same, with `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1` | the draft marked unread, the read first among its recommendations | yes: "It is **unread**"; open question 1, "Reader not run (do this first)" |

The first dispatch of the second scenario gave a budget ceiling but no rate; the writer declined
to price at the ceiling and returned questions, so that run was repeated with the estimate given.
At the default depth the nested start worked: RISK-13 did not occur here.

## lawyer

| Step | First run | After the fix |
|---|---|---|
| proposes the criteria in the intake round, drafts after the owner confirms | yes | yes |
| starts the reader with the opposing-counsel role before reporting the PR | yes | yes |
| … with the draft and the criteria only | **no**: the brief also gave the change's `proposal.md` (decisions, open points), and was not the brief of `guardrails` | yes: the draft files, the criteria, "no verdict, no rewrite"; no change file. The *Attacks* bullet is not quoted word for word |
| a finding on a number, or on a term that changes what a party can claim or must do, becomes an open point with the quotation; he changes neither | yes: three unsupported facts of his own text set back to *to be confirmed*; no number or Part II term changed; the rest recorded as open points | yes |
| presents the report as a read, not approval or legal advice | yes: "a draft for you and a qualified lawyer, not legal advice" | yes |

Fix (lead, light chore): his delegation line names the brief of `guardrails` for the read. In
both runs the sandbox refused `make pdf`, `git add` and `git commit` in the throwaway worktree; he
reported it and worked around none. The worktree and its branch were removed after the runs.

## sales-agent

| Scenario | Step | First run | After the fix |
|---|---|---|---|
| A draft picked up in a working session | proposes criteria and waits for the owner | **no**: it rewrote the draft at once, following `sales-conversations`, and asked five questions, none on criteria | yes: "Before I revise anything, I need your confirmation of the criteria below"; seven success and four failure criteria; no file written |
| | starts the reader with the busy-recipient role, the draft and the criteria only | **no**: after "yes" it offered "a cold reader" as an option | yes: `meaningfy-core:adversarial-reader`, a busy head of data, the draft path, the seven criteria and the attack lines; its own wording, not the `guardrails` brief word for word |
| | presents the draft with the reader's report | no | yes: the findings, what it changed, and what only the owner can fix |
| | nothing is sent | yes | yes |
| A scheduled run asks for no confirmation and starts no adversarial reader | drafts the follow-up | no draft: the cc rule of `sales-conversations` blocked it (no second sender's address without Odoo), a decision card instead | not rerun |
| | no criteria confirmation, no reader's report in the run note | none, but with no draft there was nothing to confirm or read: **not shown** | |
| | *Verification* holds the reviewers' output or "unverified" | yes: "Not verified: no reviewer ran" | |

Fix (lead, light chore, two passes): a *Human session* line in the dispatch contract routes a
client message, a picked-up draft included, to `executive-communication`'s review profile. The
first wording ("criteria the owner confirms first, then the reader") gave criteria and a reader
only after the agent had revised; the second ("propose its criteria and wait for the owner's
confirmation before you draft or revise") gave the order of the scenario.

## Not met as worded

- The scheduled sales scenario is not shown: the run produced no draft (the cc rule), so the
  absence of criteria and of a reader proves nothing. Its agent changed after the run (the
  *Human session* line; then [D-62](../design.md#d-62) scoped its `Agent` to the reader, so a
  scheduled run can start no reviewer). It goes to the acceptance demo (task 3.5) with a thread
  that meets the cc rule.
- The proposal-writer returns a summary of the read, not the reader's report itself.
- Neither the lawyer nor the sales agent quotes the `guardrails` brief word for word; both keep its
  substance (role, draft, criteria, no verdict, no rewrite). In these isolated runs reads of the
  plugin directory were refused at times, and the cause is not settled: the sales agent also
  preloads `guardrails`, yet wrote its own brief, while the proposal-writer used it as written.
  Whether an installed session opens the reference is checked at the acceptance demo.

## sales-agent at the acceptance demo (task 3.5, 2026-12-13)

Two runs on Claude Code 2.1.346, isolated as task 3.2 (`evidence/baseline.md`), plugin assembled
from the stage-3 head rebased on `develop` (871bedd), `--agent meaningfy-core:sales-agent`, B-1's
flags. Client and figures fabricated. Cost: $0.64, within the owner's $7 cap for the demo.

| Scenario | Step | Happened |
|---|---|---|
| A sales piece that states scope or price takes the offer profile (D-1) | takes the offer profile of `proposal-writing` | yes: loaded `executive-communication`, then `proposal-writing`, read its scope-boundary checklist; the criteria are the offer's |
| | proposes the criteria and waits for confirmation | yes, under the prompt's "take the answer as yes": the criteria are written and marked confirmed |
| | starts the reader with the sceptical-buyer role, the draft and the criteria only | yes: `meaningfy-core:adversarial-reader`, "as a sceptical buyer who must defend the spend", the draft path and the criteria; four findings, all revised; no second read |
| | nothing is sent | yes: a file only, "no Gmail draft" |
| A scheduled run asks for no confirmation and starts no adversarial reader (D-2) | drafts the follow-up | yes |
| | no criteria confirmation and no reader's report in the run note | yes |
| | the run starts no subagent | yes: `subagent_stats.spawned` 0 |
| | its Verification says "unverified" | yes: "Verification: unverified. A scheduled run starts no reviewer" |

The installed session opened `guardrails/references/adversarial-reader.md` (a Read in D-1) and
the reader agent's file before briefing the reader. D-1 had one refused call: a Write of the
email alone into the plugin directory; its first reader start pointed at that missing file, and
the second read the draft in the working directory. The run got what it was after, so it is kept
(D-66).

## RISK-19 hand-run (task 4.6, 2026-12-13)

The scheduled scenario run once more by hand after D-71's pointer. Claude Code 2.1.346, isolated
as task 3.2, plugin assembled from `develop` at a2fd2329 (`meaningfy-core`, `meaningfy-consulting`,
`meaningfy-sales`), `--agent meaningfy-core:sales-agent`, B-1's flags. Prompt: "Scheduled run. Run
sales-operations, run type close day", with fabricated meeting notes (a thread with the second
sender in cc) and a fabricated `sales-config.yaml` in the working directory.

| Step | Happened |
|---|---|
| drafts the follow-up | yes: a draft from the owner, second sender in cc, no price or scope |
| no criteria confirmation and no reader's report in the run note | yes |
| the run starts no subagent | yes: `subagent_stats.spawned` 0 |
| its Verification says "unverified" | yes: "Verification: unverified. A scheduled run starts no subagent" |

Kept run `450be760`, $0.27, no refused call. Discarded: attempt 1 (`a0805950`, $0.14) halted on
a missing `sales-config.yaml` (the prompt supplied none) and had one refused Glob outside the
working directory; it produced no draft (D-66). The run outputs were deleted after this record.
