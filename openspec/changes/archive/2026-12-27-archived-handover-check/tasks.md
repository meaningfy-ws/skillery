> Derives from: `archived-handover-check` (`proposal.md`)

## 1. The archived note

- [x] 1.1 Check the note of an archived change with `--pr` · D-1 · D-2 · D-3 · DEC-1 to DEC-6 · small 40
  Files: `skills/epic-delivery/scripts/check-handover.py`, `tests/test_check_handover_pr.py`, `tests/features/stage-automation.feature`
  Steps:
  1. Add to the feature the outline "The note of an archived change is checked", one row per case: a valid note passes; a Prompt of "none" passes; a decision absent from the design fails naming it; no note does not count as a stage; a note corrected after the merge passes; a change that is new in the pull request passes.
  2. Write one parametrised failing test over those rows, reusing `_archive_renames`, and one that `check_pr` returns `is_stage` false and no problem for the wrong note.
  3. Implement D-1 to D-3 and correct the exit-code text of the script's docstring.
  Reuses: `check_texts`, `_raw`, `pr_view`; `tests/gh_fake.py` as it is.
  Impact: `check_texts` 5 upstream, `check_pr` 3, `fetch_pr_change` 3, all LOW (index of a sibling worktree). It misses the scripts that load this one by path: `stop-gate.py`, `stage-feed.py`, `lead-precheck.py`.
  Keep: the feature row "moves a change to the archive"; the existing tests unedited; the two hooks. Done when: `pytest tests/test_check_handover_pr.py tests/test_check_handover_present.py tests/test_handover.py tests/test_stop_gate.py tests/test_stage_feed.py` passes.
- [x] 1.2 Correct the #1134 entry of the changelog · DEC-2 · DEC-3 · small 4
  Files: `CHANGELOG.md`
  Steps: in the entry under Unreleased, say that `--pr` checks the note of an archived change, that its Prompt is free, and that `not a stage PR` remains for an archive without a note.
  Reuses: the present entry. Keep: its `merge-ready.sh` sentence. Done when: `make lint` passes.

## Verification

`make validate` and `make validate-spine` pass, and the command under *Demo* in `proposal.md` prints nothing and exits 0.
