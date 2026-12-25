# Feature scenarios sorted by kind

## Base

Base commit: `8eaaa586c957195ae22d5117314c95c25435fa87` (`git merge-base HEAD origin/develop`,
2026-12-26). On it, `git ls-files 'tests/*.feature'` lists 63 feature files and COUNT (D-3 of
`design.md`) prints 623 lines, one per scenario; 133 of them are outlines.

The assumptions of D-1, checked on this commit before anything was sorted:

| Id | Result | Evidence |
|---|---|---|
| A-1 | holds | `openspec/changes/own-code-gate/proposal.md`, DEC-7: the files are first sorted into scenarios about code and scenarios about agents; whether the code scenarios become executable is decided after that |
| A-2 | holds | the `grep` of D-1 over `pyproject.toml`, `requirements-dev.txt` and `requirements-quality.txt` prints no line |
| A-3 | holds | the `grep` of D-1 over the 63 feature files prints no file |
