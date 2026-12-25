# Builder brief: <change-id>, <ids>

<!-- Builder and fixer card: fill each line; point, never copy. -->

**Goal:** <ids>, test-first, one red run per test file or parametrised table. Update the docs it changes.
**Read:** `design.md#d-<n>`; `.feature`; spec requirement; `design-by-contract` when the task names an `INV-` row or a port.
**Source:** <spec or reference implementation the task follows, or "none">. Follow it; report each deviation under *Substituted*.
**Reuse:** <the task's `Reuses:` line>. Before writing, look in the touched area for a helper, pattern or abstraction that fits and use it as the surrounding code does; new code only where none fits, named in the report with the reason.
**Decided:** <DEC and D ids>.
**Out of scope:** <...>; a ban states its purpose and how the result is checked.
**Gate:** `skills/epic-delivery/scripts/quiet-gate.sh .gates/<task-id>.log <task gate command>` (own), or narrow and non-test checks only (shared; `stage-loop.md` step 2). Its verdict line is your verification; do not run it twice.
**Guards:** no heavy lane, `uv sync` or `make generate`; wait only for a completion notice.
**Stop:** after `fixer_max_red_runs` task-gate runs in a row with no new passing test, stop and report what was tried; run no further gate.
**Worktree:** `<path>` at `<sha>`, `own` or `shared with <task ids>`; stop if `git rev-parse HEAD` differs.
**Rules:** given at your start (no `Rules (rules-first)` block: say so in the report); extra: <rules, else none>. No workaround of our library: stop and report it.
**Impact:** <at most 10 lines>.
**Edits:** Edit or Serena only; Bash runs commands and never writes a file.
**Tools:** read with Read, Grep, Serena. Serena: `get_symbols_overview`, `find_symbol`,
`find_referencing_symbols`, `replace_symbol_body`, `insert_after_symbol`, `get_diagnostics_for_file`. Do not call `initial_instructions`.
**Tool output:** summary form; long output to a file, read only what decides the next step; never print a file.
**Principles:** <`cosmic-python` ids>, from
`references/principles-and-anti-patterns.md`.
**Fixer only:** `max_red_runs: <n>` (default 3; the PLAN may set another), one pass:
fix the findings once, re-running failing test ids only. At the bound, return the base report with
`result: blocked`, the failing check verbatim (one line), your hypothesis and attempts (at most five lines).
**Report:** base report + the *implementing* fields (`guardrails` `references/subagent-reports.md`) +
Upstream findings (each *ours* or *external*, with a reproduction, or "none"), at most
`<subagent_report_max_lines>` lines.
