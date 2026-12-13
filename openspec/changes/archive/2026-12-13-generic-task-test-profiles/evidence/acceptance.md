# Acceptance: generic-task-test-profiles

## Scenario sign-off (task 1.0, 2026-12-05)

The developer signed off, as written, the scenarios of the six spec deltas (`company-voice`,
`legal-contract-practice`, `subagent-dispatch`, `test-strategy`, `sales-method-ownership`,
`executive-communication`) and of design § *Scenarios* (`proposal-writer`, `lawyer`,
`sales-agent`, `adversarial-reader`, the two `@manual` scenarios). The developer was told that
stage 1 runs four isolated baseline runs (task 1.3) and six starts of the reader agent (task 1.7).

Answers to the three proposed points:

| Point | Question | Answer |
|---|---|---|
| D-19 | Does the two-of-three bar of the planted-flaw check go? | **No, it stays**: each flaw found in at least two of three runs on the planted offer, the matching false finding in at most one of three on the clean one. The counts are recorded and the owner still judges them at the demo. |
| D-21 | Two reads at most for a post, or one? | Two at most, as for every kind. |
| D-25 | Do `CHK-102` and `CHK-95` stay beside the new steps? | Yes, both stay unchanged. |

## Stage-4 scenario sign-off (2026-12-13)

The developer signed off, as written, the stage-4 scenarios: the `@manual` scenario *The sharpened
offer and sales profiles are tried again* (design § *Scenarios*) and the two scenarios added to
`specs/sales-method-ownership/spec.md` (*A one-shot session writes an offer*, *A follow-up written
through sales-conversations*). PLAN gated at 9.1/10 (`clarity-gate.md`, run 11).

## Acceptance demo (task 3.5, 2026-12-13)

Shown to the owner: the four pairs of record (`baseline.md`), and two demo runs of the sales agent,
whose results are in `agent-scenarios.md` under *sales-agent at the acceptance demo*. One run was a
priced piece, which took the offer profile with the sceptical-buyer reader. The other was a
scheduled run, which started no subagent and stayed *unverified*. The installed session opened
`guardrails/references/adversarial-reader.md`.

**O-5.**

| Pair | O-5 | Judged by |
|---|---|---|
| B-1 offer | no: no reader ran (the run skipped the read on purpose) | the record (D-67) |
| B-3 post | **yes** | the lead, at the owner's request ("what do you recommend? assess"); the owner may overrule |
| B-4 sales message | no: no reader ran (routed to `sales-conversations`) | the record (D-67) |

B-3 assessment: the reader raised claims that name no real work, and jargon in the first lines
with no gloss. The *without* draft still has both. It says "a clear report of what conforms, what
does not, and where" and "we kept writing the same validation setup on client projects", but names
no project. It also puts "SHACL" in line 1, with the gloss only in the third paragraph. The
reader's second finding (help writing shapes) has no counterpart there.

**Proven** is not reached: O-5 is yes for one pair of three (D-11 needs two).

**Verdict: sharpen before ship** (the owner). Stage 3 is not accepted as the end of the EPIC. A
further stage fixes the offer read that a one-shot run skips (B-1), and the sales follow-up that
reaches no profile through `sales-conversations` (B-4, stage-3 review finding W4). Then the pairs
are rerun before the archive. That stage is not in the PLAN yet: it goes back to shaping
(`epic-planning`, clarity gate) before delivery.

## Acceptance demo (task 4.6, 2026-12-13)

Shown to the owner: the two pairs rerun after stage 4 (`baseline.md`, *The pairs after stage 4*),
side by side, with the lead's reading; and the hand-run of the scheduled sales scenario (RISK-19),
whose result is in `agent-scenarios.md` under *RISK-19 hand-run*.

**O-5.**

| Pair | O-5 | Judged by |
|---|---|---|
| B-1 offer | **yes**: the *without* draft states no payment terms and no acceptance step, prices none of its stop options and leaves the code volume open; the reader raised each, and the *with* draft closes each | the owner |
| B-3 post | **yes** (the stage-3 assessment, kept) | the owner |
| B-4 sales message | no: no reader ran, and the draft did not say it was unread (D-72's clean skip) | the record (D-72) |

**Proven** is reached: O-5 is yes for two pairs of three (D-11, D-72).

**RISK-19** did not occur: the scheduled run drafted the follow-up, started no subagent and
recorded "unverified".

**Verdict: accept** (the owner). The change is archived, and the CHANGELOG qualifier "the reader
did not always run" is removed (D-72). B-4's skip (the pointer was read and not followed) is left
to a new EPIC (re-shape), not to this one ([D-74](../design.md#d-74)).
