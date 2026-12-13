# Builder brief: <change-id>, <task-id or finding ids>

<!-- Card for builder and fixer briefs: fill each line; point, never copy. -->

**Goal:** <task id or finding ids>, test-first, one red run per test file or parametrised table. Update the docs it changes.
**Read:** `design.md#d-<n>`; `tests/features/<f>.feature`; the spec requirement.
**Decided:** <DEC and D ids>.
**Out of scope:** <...>.
**Gate:** `<task gate command>` (own), or narrow and non-test checks only (shared; `stage-loop.md` step 2). Its report is your verification; do not run it twice.
**Worktree:** `<path>` at `<sha>`, `own` (alone or in turn) or `shared with <task ids>`; run `git rev-parse HEAD` first, stop if it differs.
**Rules:** given at your start (no `Rules (rules-first)` block: say so in the report); extra: <other activity or context rules, else none>. No workaround of our library: stop and report it.
**Impact:** <at most 10 lines>.
**Edits:** Edit or Serena only; Bash runs commands and never writes a file.
**Tools:** read with Read, Grep and Serena. Serena: `get_symbols_overview`, `find_symbol`,
`find_referencing_symbols`, `replace_symbol_body`, `insert_after_symbol`, `get_diagnostics_for_file`. Do not call `initial_instructions`.
**Tool output:** the summary form; long output to a file, read only what decides the next step; never print a file to read it.
**Principles:** <`cosmic-python` ids>; read those entries in
`references/principles-and-anti-patterns.md`, not all of it.
**Fixer only:** `max_red_runs: <n>` (default 3, `fixer_max_red_runs`; the PLAN may set another), one pass:
fix the named findings once, re-running only the failing test ids. At the bound, return the base report with
`result: blocked`, the failing check verbatim (one line), your hypothesis and attempts (at most five lines); run no further gate.
**Report:** base report + the *implementing* fields (`guardrails` `references/subagent-reports.md`) +
Upstream findings (each *ours* or *external*, with a reproduction, or "none"), at most
`<subagent_report_max_lines>` lines.
