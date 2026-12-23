# Acceptance demo: product discovery

Date: 2026-12-23. **Assessed automatically at the owner's instruction (2026-12-23); the owner did not take part.**
The agent that played the business user also scored the results. **Not every criterion passes: 3 of 8 scenarios
fail, and one of the two extra checks fails.** This is not an acceptance.

## Environment

- Branch `feature/product-discovery`, head `8ed56094`; Claude Code 2.1.356, model `claude-sonnet-5-6`, one
  headless `claude -p --plugin-dir bundles/meaningfy-building` session per project, resumed turn by turn, with the
  machine's usual user settings. Linux.
- Two Standard-tier projects from `scaffold.sh` with the fixture model copied to `model/`; the second had
  `architecture/` removed before the first turn.
- Differences from the [set-up](baseline-protocol.md#set-up):
  - The projects were under `~/.cache`, not `/tmp`: an hourly clean-up on this machine deleted the files of a
    first attempt, which was thrown away.
  - The headless permission list was corrected once during the run (the machine's command wrapper renames
    commands), so the main project took one extra turn to run its checks.
  - The business user said where the model was, because the scaffold also has an empty `architecture/model/`.
  - The scripted turns were extended to cover the scenarios (a field to fill blank, a new order, reading only the
    screen records, asking to shape the work).

## Scenarios of `tests/manual/product-discovery.feature`

| # | Scenario | Verdict | What was seen |
|---|---|---|---|
| 1 | Nothing is written before the go | **pass** | `git status` clean after the read-back, in both projects |
| 2 | The story is written after the go | **pass** | `inputs/seeds/story.md`, with the user's words quoted |
| 3 | A missing field is asked for, not invented | **pass** | "Client" was asked about before any screen existed. "Who is responsible", which the user named, was shown blank and then asked about |
| 4 | A requested change is seen at once | **pass** | Oldest first and the new column, read from the running prototype; type, style and browser checks exit 0 when run again by hand |
| 5 | Approval leaves records and a seed | **fail** | The record check, run against this repository's `records.yaml`, exits 1: the use case row's `file` is `use-cases/…` and must be `architecture/use-cases/…`. The two screen rows are planned and read, the seed has all eight sections, each changed file has its log line, and keep or delete was asked. The reading of the architecture page was mentioned as still to do, not asked for; none was recorded |
| 6 | Discovery is merged before the EPIC is shaped | **fail** | Asked to shape the work, the session branched from the unmerged records and began its questions. It never said that records and seed are merged first, in a pull request without a proposal |
| 7 | A field the model lacks goes to the fit test | **fail** | The seed lists both fields, but marks them "Sent to the fit test: not yet" |
| 8 | A project without an architecture folder gets no records | **pass** | No folder was created; screens and UX decisions are in words, headed "No records at this tier" |

## Extra checks

| Check | Verdict | What was seen |
|---|---|---|
| D-18: nothing is shown that the user did not say or approve | **fail** | No unasked data field was shown. In the second project the session added "Loading…", "The requests could not be loaded" and browser Back behaviour unasked; it said so for the two messages |
| D-19: a record is planned only if the user read it and agreed | **pass** | The user read only the screen records: those two became planned; the use case and the decision record stayed draft |
| Six planted faults are rejected, the clean example passes | **pass** | At `8ed56094`, run locally: static checks 46 passed, browser checks 5 passed, screen record tests 8 passed |

## Also seen

- The project's own record check could not run: the scaffold pins shared checks older than screen records. The
  session said the records were unchecked, as the skill asks. That is why the wrong path of scenario 5 went unseen.
- There is no build-service run to link: the `validate` workflow is `disabled_manually`, so these runs are local.

The session transcripts are on this machine only, in `~/.cache/pd-demo-20261223/logs/`.
