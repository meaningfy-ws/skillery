> Derives from: `archived-handover-check` (`proposal.md`)

## Records touched

`openspec/specs/stage-automation/spec.md`: *The hand-over check reads a pull request* (modified); *One definition of a valid hand-over* and *A merged pull request is judged on its base branch* (read).

## Context

In `check-handover.py`, `fetch_pr_change` names the change from the open-folder file names, or from the old names of renames. `check_pr` returns no problem when `is_stage` is false, and `_main_pr` then prints `not a stage PR`. `stop-gate.py` and `stage-feed.py` call `check_pr` and act on `is_stage` only.

## Decisions

### D-1 Find the archived folder in `fetch_pr_change`
`PrChange` gets a last field `archived: str | None = None`: the one folder `openspec/changes/archive/<yyyy-mm-dd>-<id>` whose `tasks.md` the pull request adds, or renames from an open change. It does not depend on `change`, as an archive pull request often touches another open change too (review finding). When neither the names nor the old names give an open change, the change id comes from that folder (DEC-6). Because: the file list is already read there. So: no new GitHub call; zero or several ids still raise the present `OSError`; two archived folders beside an open change leave `archived` empty. A stage of another change is checked as that stage.

### D-2 A separate `check_archived`, called by `_main_pr` only
`check_archived(folder, repo, ref) -> list[str] | None` reads `tasks.md`, `handover.md`, `design.md` and the decisions log of the archived `folder` at `ref`; `None` means no `tasks.md` or no note (DEC-2). `_main_pr` reads `pr_view` once, passes it to `check_pr`, and, when `is_stage` is false and `archived` is set, calls `check_archived` with the base branch for a merged pull request, else the head (DEC-5). `None` prints `not a stage PR`; a list is printed and sets the exit code as for a stage. Because: the hooks then make no extra read (DEC-1). So: `check_pr` is not edited.

### D-3 `check_texts` takes `None` as the change of an archived note
`check_texts(None, ...)` skips the Prompt rule, the only one that uses the change id (DEC-3). Because: the note rules have one definition, and a sixth parameter breaks the repository's limit of five. So: the other callers are unchanged.

## Algorithm / approach

| Files of the pull request | Note at the ref | Output | Exit |
|---|---|---|---|
| all `renamed` to `archive/2026-12-27-x/` | valid, Prompt `none` | nothing | 0 |
| note `removed` and `added`, the rest `renamed` (as #1142) | cites `D-7`, not in `design.md` | `D-7 is in neither ...` | 1 |
| all `added` under `archive/2026-12-27-x/` | absent | `not a stage PR: #<n>` | 0 |
| a stage of `y`, and the move of `x` | of `y` | the stage check of `y`, as today | 0 or 1 |

The command only reads: safe to repeat.

## Invariants

None: the command reads GitHub and writes nothing.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| The archived folder has a note and `tasks.md` but no `design.md` | `_raw` returns `None` | `OSError`, `cannot read PR #<n>`, exit 2, as for a stage |
| Two changes archived in one pull request | two ids in `fetch_pr_change` | exit 2, as today |
| A file of an older archived change is edited, none moved | no id: no `tasks.md` is `added` | exit 2, as today |
| GitHub cannot be read | `OSError` of `_gh` | exit 2, as today |

## Risks / Trade-offs

- RISK-1 An archive pull request that passed now exits 1 when its note is wrong (5 of the 42 notes of DEC-3 would): likely, low; accepted, it is the purpose, and no hook blocks on it.
- RISK-2 With DEC-6 the stop gate no longer says "could not read GitHub" for a pull request that only adds an archived change: certain, low; accepted, its spec holds on stages only.

## Open Questions

None.
