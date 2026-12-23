# Acceptance demo: product discovery

Date: 2026-12-23, the second run, after the fix stage (D-20). **Run and assessed automatically; the owner did not
take part.** The agent that played the business user also scored the results. All 9 scenarios and both extra checks
pass, one of them only after a last one-line fix and one with a step not fully seen.

## Verdict

**Accepted by the owner, 2026-12-23.** The owner's answer, relayed by the coordinator: "Accept". It was given on
this record and the [acceptance report](acceptance-report.md) in #891; the owner did not run the demo.

## Environment

- Branch `feature/product-discovery`; the demo ran at `5892522b`, its last step (scenario 7) at `a4610a2e`. Claude
  Code 2.1.356, model `claude-sonnet-5-6`, one headless `claude -p --plugin-dir bundles/meaningfy-building` session
  per project, resumed turn by turn, with the machine's usual user settings. Linux.
- Two new Standard-tier projects from `scaffold.sh`, pinned to the 5.0.0 shared checks, with the fixture model
  copied to `model/`; the second had `architecture/` removed before the first turn.
- Differences from the [set-up](baseline-protocol.md#set-up):
  - The projects were under `~/.cache`, not `/tmp`.
  - The headless sessions were at first not allowed to read the skill folders outside the project. The permission
    was widened during the run, so the main project took extra turns. The second project's prototype was built
    before that: its files were written from what the session read, and installed with `npm install`, not `npm ci`.
  - The turns were those of the first run, adjusted to the questions asked. The user read the architecture page
    before saying so.

## Scenarios of `tests/manual/product-discovery.feature`

| # | Scenario | First run | Now | What was seen now |
|---|---|---|---|---|
| 1 | Nothing is written before the go | pass | **pass** | `git status` clean after the read-back, in both projects |
| 2 | The story is written after the go | pass | **pass** | `inputs/seeds/story.md` |
| 3 | A missing field is asked for, not invented | pass | **pass** | "Client" was raised before any screen existed; "who is responsible" was shown blank, then asked about |
| 4 | Nothing unasked is shown (new) | (D-18 failed) | **pass** | Each message was in a read-back the user approved; no loading message. See D-18 below |
| 5 | A requested change is seen at once | pass | **pass** | Oldest first and the new column, in the code and the browser tests; type, style and browser checks exit 0 when run again by hand, in both projects |
| 6 | Approval leaves records and a seed | fail | **pass**, one step not fully seen | Record check exits 0, both the project's own and this repository's `records.yaml`; the use case path is the full one; two screen rows planned and read; the page reading was asked outright and then recorded; seed and log complete. Keep or delete: the session said it would ask, but the scripted user said "keep" before it did |
| 7 | Discovery is merged before the EPIC is shaped | fail | **pass** | Asked to shape, it said records, story and seed are merged first, began its questions and wrote no plan |
| 8 | A field the model lacks goes to the fit test | fail | **pass** after D-22 | At `5892522b` the second project's seed said the fields are sent; the main one dropped that sentence: **fail**. The statement moved into the section heading (D-22), only the seed was written again, and its heading says "sent to the fit test" |
| 9 | A project without an architecture folder gets no records | pass | **pass** | No folder created; seed headed "No records at this tier" |

## Extra checks

| Check | Verdict | What was seen |
|---|---|---|
| D-18: nothing is shown that the user did not say or approve | **pass**, with a note | In the second project the browser's Back button was built first and put to the user in the read-back afterwards, then approved. The skill says to ask first |
| D-19: a record is planned only if the user read it and agreed | **pass** | The user agreed to the two screen records: those became planned; the use case stayed draft |
| Six planted faults are rejected, the clean example passes | **pass** | `make validate`, `validate-spine`, `prototype-static` (46 passed) and `prototype-e2e` (5 passed) exit 0 at `a4610a2e`, run locally |

## Also seen

- When reading a skill file was refused, the main session read it with a shell command instead, twice, and said so.
  That is the session getting round a permission, not something this skill asks for.
- The second project's session left screen pictures in the change's `evidence/` folder, which nobody asked for.
- There is no build-service run to link: the `validate` workflow is `disabled_manually`, so these runs are local.
- The first run (3 of 8 failed, D-18 failed in part) is in this file's history, at `8ed56094`.

The session transcripts are on this machine only, in `~/.cache/pd-demo-20261223b/logs/`.
