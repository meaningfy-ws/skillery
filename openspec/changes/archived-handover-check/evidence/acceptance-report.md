# Acceptance report: archived-handover-check

Written on 2026-12-27 by the roadmap lead, for a reader who has not followed the work. Every result
below was run for this report on 881397f6, the head of `develop` after the build merged.

## 1. In short

Work in this repository is planned as a "change": a folder under `openspec/changes/`, moved to an
archive folder when the work is closed. Each change carries a hand-over note, `handover.md`, that
tells the next session where to go on. A script, `check-handover.py`, checks that note on a pull
request. On a pull request that archives a change it checked nothing: it answered `not a stage PR`
whatever the note said. It now reads the archived note and reports what is wrong with it.

## 2. What was done

One stage, one pull request, [#1144](https://github.com/meaningfy-ws/skillery/pull/1144), merged on
2026-12-27: the script, its tests and scenarios, the specification, the changelog. It closed issue
[#1134](https://github.com/meaningfy-ws/skillery/issues/1134).

## 3. How it was done

The tests were written first. The script finds the archived folder among the files of the pull
request and applies the rules it already had for a note. Two rules make sense only while work
follows, so they are not applied: the Prompt heading may hold any text, and the note need not be in
the last commit. One independent review found one important and two minor faults; all three were
fixed with tests before the merge.

## 4. Decisions to vet

All six decisions of `proposal.md` were taken by recommendation, without a question round. The lead
recommends accepting each.

1. DEC-1: only the command a person runs checks an archived note. The automatic hooks still treat an
   archive pull request as no stage, so a wrong note there blocks nothing.
2. DEC-2: an archived change with no note still passes, as `not a stage PR`.
3. DEC-3: the Prompt of an archived note is free text.
4. DEC-4: the note need not be in the last commit.
5. DEC-5: once merged, the note is read on the base branch, so a later correction counts.
6. DEC-6: a change delivered and archived in one pull request is recognised as archived.

## 5. Demo and assessment

Run by the lead with `check-handover.py --pr <n> --repo meaningfy-ws/skillery`; the owner may repeat it.

| Step | Release 5.4.0 | Now | Result |
|---|---|---|---|
| #1142, a real archive pull request with a valid note | `not a stage PR`, exit 0 | no output, exit 0 | pass |
| #792, a real archive pull request whose note cites a decision that is written nowhere | `not a stage PR`, exit 0 | `D-10 is in neither design.md nor evidence/decisions-log.md`, exit 1 | pass |

## 6. Measurements

| Measure | Baseline | Target | Measured | Result |
|---|---|---|---|---|
| A valid archived note | `not a stage PR` | no output, exit 0 | #1142: no output, exit 0 | pass |
| A note citing an undefined decision | `not a stage PR`, exit 0 | exit 1 | #792: exit 1 | pass |
| Archived notes edited | | none | none in #1144 | pass |

Also run: the five test files the task names, 209 passed and 3 skipped; `openspec validate --strict`,
valid. The full gate was not run again for this report; #1144 records it green on its head commit.

## 7. Left open

- A wider run over the 46 merged pull requests since 2026-12-15 with "archive" in the title: four
  notes are wrong (#792, #825, #829, #854). They stay as they are; correcting old notes is a no-go.
- An archive pull request that also touches several other open changes still cannot be read, exit 2,
  as before and as the design says. Two of the 46 are such: #950 and #1086.
- The build merged without a hand-over note of its own (D-4); the note is added with this report.
- After an accept: the docs decision, the archive, the close-out.

## 8. Your answer

Reply `accept archived-handover-check` or `reject archived-handover-check: <what is wrong>`.
The lead recommends accept. Every criterion of sections 5 and 6 reads pass, so the owner's standing
instruction of 2026-12-20 ("accept all", for every EPIC delivered after those it names) applies, and
the next lead session records it.
