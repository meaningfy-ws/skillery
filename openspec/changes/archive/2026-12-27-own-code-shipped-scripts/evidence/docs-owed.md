no docs owed: the EPIC changed no use case, architecture, installation or user-facing behaviour.
What the shipped scripts print, return and write is unchanged, so no page is owed. What is owed is
`CHANGELOG.md`: the lines for stages 1 to 7 went in with the stages' pull requests; the lines for the
scripts of stages 8 to 13 (`rules.py`, `branch_state.py`, `census.py`, `closeout.py`,
`worktree_claim.py`, `stage-feed.py`, `stop-gate.py`, `check-handover.py`, `lead-automation.py`,
`lead-precheck.py`) go in with the docs pull request, and name the renamed exceptions (`Usage` and
`Refused` of `rules.py`, `NotFound` of `check-handover.py`, `Failure` of `lead-precheck.py`; issue
#1119, the stage 13 comment, finding 5; D-57 (9)).
