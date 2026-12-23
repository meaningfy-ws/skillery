# Clarity gate

run 1, 2026-12-23, 7/10, fail
run 2, 2026-12-23, 9/10, pass

## Run 1, by `gate-runner`

Seventeen gaps, each fixed in the PLAN before run 2:

1. INV-1's test would fail after the path edits of D-20: the test compares a `docs/` path token as a placeholder.
2. The page count included four usage reports that stay Markdown: 99 pages, and the Success measure's row corrected.
3. The path tasks named a live search, not files: `inputs/path-files.txt` gives the task beside each file; projected specs are left out.
4. Files with a page path had no task: the list now comes from one search over the whole repository.
5. D-12 had no row for a page at the root of `docs/`: added.
6. Task 2.14's check could not pass: task 2.17 edits the three bundle pages, and the check matches whole words outside the lock file.
7. The start command had no source: D-16 names the first `served_by` agent or skill.
8. The map's place disagreed with the delta: task 6.4 puts it in the architecture component.
9. Pages linking to moved or deleted pages had no task: tasks 6.13 to 6.28 and `inputs/link-holders.txt`.
10. Five tasks edited more than three files: 1.31, 3.6, 5.10, 5.14 and 6.11 are split or briefed in threes.
11. "Defines an id" was undefined: a heading or the first cell of a table row that starts with an id of the three tables.
12. Where the lint finds each use case field after the conversion was unsaid: one sentence in D-8.
13. Tasks 4.2 to 4.24 named no command: the three `make` targets.
14. Six tasks cited no decision: ids added.
15. The first scenario checked word counts while the test checks sentences: aligned; the test names are listed by task in `inputs/task-batches.md`.
16. The `sales-method-ownership` delta kept an old path: corrected.
17. Two manual checks had no scenario: one `@manual` scenario added.

## Run 2, inline, over the gaps of run 1

All seventeen closed. What keeps the score from 10: three behaviours are not verified at planning and are tested by the task that meets them first (the layout of an Antora build and of the publishing branch, task 5.12; whether Antora fails on a broken anchor, task 5.10; what `openspec update` rewrites, task 2.1), and the code index gave impact lines for two symbols only.

Not scored: the Success measure counts 23 files with `/opsx:`; the gate runner found 22 inside D-4's scope. Task 2.5 measures it again once the rule exists.
