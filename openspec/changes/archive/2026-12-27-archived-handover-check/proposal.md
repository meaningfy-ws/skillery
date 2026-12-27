# EPIC: Check the hand-over note of an archived change

**Parents:** `stage-automation` (spec); issue #1134
**Starts after:** none
**Extends:** `skills/epic-delivery/scripts/check-handover.py`

## Why

Nothing checks the last hand-over note of a change: on a pull request that archives it,
`check-handover.py --pr` answers `not a stage PR`, exit 0, whatever the note says. When the whole folder is
new in the pull request, it ends with a read error, exit 2. The rest of #1134 is delivered: since PR #1135
`merge-ready.sh local-gates` reads the archived note, so it needs no change.

## Appetite

TINY

## Kind

general: a change to one script of the method.

## Solution outline

`check-handover.py --pr` finds the archived folder among the pull request's files and applies the note
rules there, except the two that only make sense while a stage follows.

## Success measure

`--pr 1142` (a real archive pull request, note valid) prints nothing and exits 0; one whose note cites an
undefined decision exits 1. Baseline: `not a stage PR` for both. Not allowed: editing an archived note.

## Demo

The owner runs `python3 skills/epic-delivery/scripts/check-handover.py --pr 1142 --repo meaningfy-ws/skillery`
and sees no output and exit 0.

## Key decisions

All taken by recommendation, without a question round, as the brief asked.

- **DEC-1** An archive pull request stays a non-stage; only the `--pr` command checks its note. Because: the specs of the feed and the stop gate speak of stages only. So: `check_pr` keeps its answer.
- **DEC-2** An archived folder without `handover.md` or `tasks.md` stays `not a stage PR`, exit 0. Because: 49 of the 124 archived changes have no note. So: no missing-note problem.
- **DEC-3** The rule that Prompt names the change folder is lifted for an archived note; every other text rule holds. Because: no stage follows; 27 of the 42 notes archived since 2026-12-17 with a `tasks.md` break it, and only 7 of these say "none". So: the heading stays required, its text is free. Not: "`none` or the folder", which refuses the other 20, mostly naming the close-out.
- **DEC-4** The last-commit rule is not applied. Because: the archive commit may carry the note, and `merge-ready.sh` compares the head with the gate commit. So: no commit is read.
- **DEC-5** A merged archive pull request is read on its base branch. Because: its head is frozen, as for a stage (#1090). So: only the ref differs.
- **DEC-6** A pull request that adds a change directly under `archive/`, its `tasks.md` included, counts as archiving it. Because: a change delivered and archived in one pull request looks so, and ends with exit 2 today. So: an edit of an older archived change still cannot be read.

## No-gos

- No change to the close: the close pull request is accepted, then the change is archived.
- No change to `merge-ready.sh`, `stop-gate.py`, `stage-feed.py` or the `<change-dir>` mode.
- No correction of notes already archived.

---

## What Changes

- `skills/epic-delivery/scripts/check-handover.py`: `--pr` checks an archived note.
- `CHANGELOG.md`: the #1134 entry.

## Capabilities

### New Capabilities

### Modified Capabilities

- `stage-automation`: the pull-request check covers an archived note.

## Impact

- `tests/test_check_handover_pr.py`, `tests/features/stage-automation.feature`.
