# Comparison: stage 2

## The rows of D-4

`<base>` is `git merge-base origin/develop HEAD` = 0af99e82, which is `origin/develop`; the head is
8c8d336b with this commit on top. The base values were taken on 2026-12-26 from a temporary clone
checked out at 0af99e82, after the cleaning and not before the first edit: the commit is fixed, so
the values are the same.

| Row | Base | Head | Holds |
|---|---|---|---|
| Tests | 6,506 collected: 6,422 passed, 61 skipped, 23 xfailed | 6,513 collected: 6,435 passed, 55 skipped, 23 xfailed | yes: see below |
| Existing tests | | prints nothing | yes |
| Shipped paths | | 3 lines, each starts with `M` | yes |
| Imports | | added: `from dataclasses import dataclass, field` in `epic_report.py` and `session_digest.py`, `from collections.abc import Iterable` and `from functools import partial` in `epic_report.py`, all of the standard library; the import of `session_digest` in `epic_report.py` loses its unused `noqa` and imports the same names from the script's own folder | yes |
| Help text | exit 0 for each | same exit code and bytes for the 3 changed scripts, and for `agent_audit.py agents` and `agent_audit.py listing` | yes |
| Generated | | `make bundles`: `rendered 115 file(s)/copies from bundles.yaml.`; `git status --porcelain` names no generated file | yes |
| List and silencers | 52 keys under `skills/` | 50 keys: 2 removed, 1 with fewer codes; the second command prints nothing | yes |
| What stays | | the table below | yes |

Tests: the 48 skip lines of the head are all among the 52 of the base, so no test the base ran is
skipped and there is no new skip. The base ran in a temporary clone without the docs toolchain,
which skipped 6 tests of `tests/test_docs_site.py` that the head runs. The head has 7 tests more,
those of the three added files: `tests/test_agent_audit_present.py` (2),
`tests/test_epic_report_present.py` (2) and `tests/test_session_digest_present.py` (3). The head
ran after `make roadmap`, with the ticked boxes of `tasks.md` in `docs/development/roadmap.html`.
Both runs used their own `--basetemp`.

Imports: the other lines the command prints are docstrings that hold the word `from`, and are no
import.

Beyond the rows: the base's and the head's `session_digest.py` wrote the same bytes to
`sessions.jsonl`, `agents.jsonl` and `events.jsonl`, and the same error stream, on the fixture
under `tests/fixtures/session-retrospective/projects/` and on the transcripts of the last 5 days
of this machine (160,135 events); the base's and the head's `epic_report.py` wrote the same bytes
to their six files on the fixture's digest and on a digest of the last 3 days (92,548 events).

What stays in the keys of the stage's 3 files:

| File under `skills/` | Code | Reason |
|---|---|---|
| `session-retrospective/scripts/session_digest.py` | `TID251` | stays by D-5: the environment read of `git_root_of`, a single-file script has no module to read through |

`write_tables` of `epic_report.py` is not split: delivery decision D-15 in
`evidence/decisions-log.md`.

Files a scaffold copies: none of the three; the `CHANGELOG.md` line says so.

## Mutation runs (D-3)

None. Coverage with `tests/test_session_retrospective.py` saw every script, which the tests load
by path in their own process:

| Task | Script under `skills/` | Lines missed before the pins | Pinned | Left, in lines the task does not change |
|---|---|---|---|---|
| 2.1 | `session-retrospective/scripts/agent_audit.py` | 8 of 252: 174 to 178, 245, 309, 310, 321, 466 | 174 to 178, the text of a list of blocks | 245, 309, 310, 321, 466 |
| 2.2 | `session-retrospective/scripts/epic_report.py` | 6 of 305: 82, 83, 206, 226, 602, 666 | 206 and 602, a file read twice; 226, the late line of a subagent | 82, 83, 666 |
| 2.3 | `session-retrospective/scripts/session_digest.py` | 25 of 291 | 18: the records, tools and meta file that `parse_stream` and `digest` hand to the extracted functions | 115, 388, 432, 436, 582, 583, 610 |

The line numbers are those of the base.
