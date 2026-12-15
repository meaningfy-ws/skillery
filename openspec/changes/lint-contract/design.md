> Derives from: EPIC `lint-contract` (`proposal.md`, DEC-1 to DEC-11).

## Context

`tools/repo_lint/lint.py`: `ALL_CHECKS` (47 blocking functions returning `list[str]`), five advisory
reports printed by `_print_trigger_notes`, `duplicate_fact_candidates` printed on failure only.
`make lint` 2.7 s, 125 advisory notes (2026-12-15). F-8 root cause: `trigger_probe_report` skips the
six `procedure` skills silently (`inputs/qa.md`). GitNexus (index 64 commits behind, indicative):
`main` LOW, `_print_trigger_notes` LOW, `trigger_probe_report` LOW; impact lines per task in `tasks.md`.

## Goals / Non-Goals

**Goals:** the four outcomes of the EPIC's outline in two stages, the lint green at every task.
**Non-Goals:** the EPIC's no-gos; migrating legacy checks; the requirement catalogue (economy-rules).

## The check contract

The form every later check follows (X-4). One row per part:

| Part | Form |
|---|---|
| Registry row | `tools/repo_lint/registry.yaml`, list `checks:`; keys `id`, `function` (`module:name`), `requirement`, `level`, and for advisory `owner`, `due` |
| Id | the function's snake_case name, unique across legacy and contract (DEC-11) |
| Requirement | one id of `skills/guardrails/assets/requirements.yaml` (X-1, X-3), e.g. `SK-2` |
| Level | `blocking` or `advisory`; advisory needs `owner` (role or person) and `due` (`YYYY-MM-DD`); a new check lands advisory unless the catalogue passes it (X-4) |
| Function | `tools/repo_lint/checks/<module>.py`, `(repo: Path) -> CheckResult`; reads the working tree only, no git, model, network or clock |
| Result | `CheckResult(findings: list[Finding], exempt: list[Exempt])` |
| Finding | `file` (repo-relative), `line` (int or null), `message`, `fix` (non-empty) |
| Exempt | `file`, `reason`: every item a check leaves unchecked (DEC-7) |
| Fixture pair | `tests/lint_fixtures/<id>.yaml`: `pass: {files: {path: text}}`, `fail: {files: {...}, expect: [{file, message}]}`; each `expect` is met by a finding with that file whose message contains that text |
| JSON | one object per run (D-3) |
| Text | `<id> [<requirement>]: <file>:<line>: <message> — fix: <fix>` |

## Decisions

- **D-1 Runner (DEC-5).** `tools/repo_lint/contract.py` runs `ALL_CHECKS`, then the legacy advisory
  tuple `ADVISORY_CHECKS` (label, function) that replaces `_print_trigger_notes`, then the registry rows
  in file order. A check that raises gives one blocking finding `check crashed: <type>: <msg>` and the
  run goes on. Exit 1 iff a blocking finding exists (INV-5). A registry that does not parse, a duplicate
  id or an unimportable `function` prints `registry error: <reason>` and exits 1 before any check,
  writing no JSON.
  The runner reads the registry beside `contract.py` (`run(repo, registry=<path>)` for tests); the
  contract checks read `<repo>/tools/repo_lint/registry.yaml` of the tree they check, and a tree
  without one has no rows and no finding. Standard library and PyYAML only (CI installs `pyyaml pytest`). `lint.py` imports `contract` inside
  `main` only, so `checks/` modules may import `lint`'s read helpers without a cycle.
- **D-2 Text output (DEC-2, DEC-11).** Legacy lines stay byte-identical, pinned by two snapshots taken
  from the pre-change `main` on a failing and a clean synthetic tree, compared with an empty registry
  so later rows never touch them. Blocking contract findings join the `FAIL` list as `  - <text line>`;
  advisory ones print after the legacy notes under `(assist) <n> <id> note(s) — non-blocking:` as
  `  ? <text line>`; exemptions one line per check: `(assist) <id>: <n> exempt: <file> (<reason>); …`.
- **D-3 JSON (DEC-3).** `--json <path>` writes `{"schema": "repo-lint/1", "ok": bool, "checks": [...]}`;
  per check `id`, `requirement` (null for legacy), `level`, `legacy`, `owner`, `due`, `overdue`,
  `status` (`pass`: no finding; `fail`: a blocking check with findings; `note`: an advisory check with
  findings), `findings`, `exempt`. Legacy findings carry the line as `message`,
  `file` `""`, `fix` null. Keys sorted, findings sorted by (file, line, message) because `rglob` order
  varies by filesystem, two-space indent, no timestamp. `overdue` is set by the runner: `due` before the
  run date (`REPO_LINT_DATE`, else today); a check reads no clock. `make lint` passes
  `--json .gates/lint.json`; CI keeps `python -m tools.repo_lint`.
- **D-4 Contract checks (DEC-10).** In `checks/contract_checks.py`, each over the repository's registry:
  `check_cites_requirement` (LI-2: `requirement` is in the catalogue), `check_has_fixture` (LI-3: the
  fixture file exists, parses, has both trees), `check_declares_level` (LI-4: level valid; advisory has
  `owner` and an ISO `due`). Overdue is the runner's (D-3), never a finding (DEC-8). The catalogue reader is one function, `requirement_ids(repo) -> set[str]`; assumed shape: a
  YAML list of mappings with `id` (A-1, RISK-1).
- **D-5 Harness (DEC-6).** `tests/test_lint_fixtures.py`, parametrized over the registry rows: writes
  each tree into `tmp_path`, runs the row's function; `pass` gives no finding; in `fail` every `expect`
  entry is met (at least one entry), and every finding has a non-empty `fix` (INV-2). The rows of the real registry are the
  parameters, so a new row is proven by `make test` with no new test code.
- **D-6 `probe_coverage` (DEC-9), `SK-2`, blocking.** Findings: `tests/trigger_probes.yaml` missing or
  unparseable; a probe expecting an unknown skill; a probe expecting a procedure (fix: remove it,
  procedures are typed, `d4375d32`); a listed skill with no probe (`skills/<s>/SKILL.md`, fix: add a
  probe `expect: <s>`). Exempt: each procedure, reason `procedure: typed, never listed`.
- **D-7 Legacy ratchet (DEC-2).** `tests/test_lint_contract.py` holds the 52 legacy names of
  2026-12-15; the names in `ALL_CHECKS` and `ADVISORY_CHECKS` must be a subset (INV-4).
- **D-8 Left as is.** `duplicate_fact_candidates` (a review aid, not a check) and `METHOD_CHECKS`.
  LI-8: the stage report records `make lint`'s time; above 5 s goes to the owner (baseline 2.7 s).

## Algorithm / approach

`main` → `contract.run(repo)` → legacy checks, legacy advisory, registry rows → `Report` →
`render_text` to stdout, `write_json` when asked → exit code.

**Example 1, F-8 today.** `probe_coverage` on the catalogue: 0 findings, 6 exempt. JSON:
`{"id": "probe_coverage", "requirement": "SK-2", "level": "blocking", "status": "pass", "exempt":
[{"file": "skills/rule-steward/SKILL.md", "reason": "procedure: typed, never listed"}, …]}`.

**Example 2, a later check.** `skill-types` adds `skill_type_declared`: row `{id, function:
tools.repo_lint.checks.skill_types:skill_type_declared, requirement: SK-1, level: advisory, owner:
<role>, due: <date>}`, a fixture with a typed and an untyped skill; the harness proves it.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Add a function to `ALL_CHECKS` | Add a registry row and a fixture | The legacy set only shrinks (D-7) |
| Skip an item silently | Report it in `exempt` with a reason | F-8 was a silent skip (DEC-7) |
| Read the clock, git or network in a check | Read the working tree only | Same tree, same result (LI-1) |
| Write a fail tree with one vague expectation | One `expect` per defect planted | Proves each case bites where claimed (D-5) |
| Reword a legacy message while wiring the runner | Leave legacy text byte-identical | No big-bang (R-0021, D-2) |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Every registry row cites a catalogue id and a valid level; an advisory row has `owner` and `due` | Holds: `SK-2`, blocking. Breaks: `SK-99` | create: new row; update: edit row; replace: id renamed in the catalogue; delete: catalogue entry removed; bulk: none (one file); internal: none | one planted row and `expect` per path in the fail trees: `check_cites_requirement.yaml` (create: row citing `SK-99`; update: row without `requirement`; replace: row citing a renamed id; delete: row citing a removed id), `check_declares_level.yaml` (create and update: `level: soft`, advisory without `due`); the harness runs them |
| INV-2 | Every row's `pass` tree gives no finding and its `fail` tree meets every `expect`, each finding with a fix | Holds: probe fixture. Breaks: a fix makes the fail tree pass | create: row without fixture; update: tree edited; replace: id renamed, file not; delete: fixture removed; bulk: none; internal: check code changed | create, replace, delete: `check_has_fixture` fixture; update, internal: `test_lint_fixtures.py` property over all rows |
| INV-3 | The same tree on the same date gives byte-identical JSON, with the network blocked | Holds: two runs equal. Breaks: a set iterated unsorted | create: new check; update: check edited; replace: none; delete: none; bulk: full run; internal: dict order | `test_lint_contract.py`: one property, two runs of the full repository with `REPO_LINT_DATE` fixed and `socket.socket` raising |
| INV-4 | The legacy set only shrinks | Holds: probe report removed. Breaks: a function added to `ALL_CHECKS` | create: add; update: none; replace: rename; delete: allowed; bulk: none; internal: none | `test_lint_contract.py`: subset assertion, one example each for add and rename |
| INV-5 | Exit 1 iff a blocking finding exists | Holds: advisory note, exit 0. Breaks: a crash ignored | create: advisory row with a finding; update: level changed; replace: none; delete: none; bulk: none; internal: a check raises | `test_lint_contract.py`: one example per path |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| `registry.yaml` unparseable, duplicate id, bad `function` | loader | `registry error: <reason>`, exit 1, no check runs |
| `requirements.yaml` missing or another shape | `requirement_ids` | one `check_cites_requirement` finding naming the file; fix the reader (A-1) |
| A check raises | runner `try` | blocking finding `check crashed`, run goes on |
| Fixture file missing or a tree absent | `check_has_fixture` | blocking finding naming `tests/lint_fixtures/<id>.yaml` |
| Fail tree gives no finding | harness | test fails naming the row |
| `--json` path not writable | `OSError` | stderr line, exit 1 |
| Advisory past `due` | runner, against the run date | `overdue: true`, text note, exit unchanged |
| Legacy findings in another order on another machine | JSON sort (D-3) | same JSON; text keeps legacy order |
| A legacy name added | ratchet test | `make test` fails; add a registry row instead |

## Risks / Trade-offs

- **RISK-1 Catalogue shape differs** (medium) → task 1.6 reads economy-rules' archived design; adapt `requirement_ids` only.
- **RISK-2 `scenario-runner` adds a legacy-style check** (medium) → the second to land rebases; a new name joins the frozen set as a logged `D-n`.
- **RISK-3 Owner reverses DEC-9** (medium) → one branch of `probe_coverage` and its fixture.
- **RISK-4 Fixture form too thin for cross-file checks** (low) → a tree holds any files.
- **RISK-5 Fixture text trips `opencode_retired`** (low) → no fixture needs the word; `make lint` shows it.

Tests moved: `test_trigger_probes_reference_real_skills`, `test_probe_expecting_a_procedure_is_an_error`
and `test_trigger_probe_coverage_leaves_procedures_out` become the `probe_coverage` fixture (one
`expect` per case; the procedure sits in the `pass` tree) and the real-repository run.

## Delivery decisions

- **D-12 Stage 1 checker findings.** Checker findings fixed once: INV-5 registry-error test added;
  finding text line aligned to the spec. Under the floor, not fixed: due accepts loose ISO forms;
  stale .gates/lint.json survives a registry error; three requirement texts over 500 chars (strict
  validate warns). Undo: revert the fix commit.
- **D-13 Probe-coverage row in the synthetic tree.** The SK-2 `probe_coverage` row added a finding
  to the synthetic tree of three snapshot tests in `tests/test_lint_contract.py`. Decided
  (recommendation): `_synthetic_tree` writes a valid `tests/trigger_probes.yaml`, so the pinned
  snapshots stay unchanged. Undo: revert that helper change and update the three snapshots. The
  pinned legacy-name list in `tests/test_lint_contract.py` still names `trigger_probe_report`;
  harmless, left (under the floor).

## Open Questions

- **OQ-1** Moving the lint into core (CO-3, DEC-4): a later EPIC.
- **OQ-2** The roadmap fix "trigger probes for the six skills" conflicts with DEC-9: drop it, or define a procedure probe (owner).
- **OQ-3** A check that every requirement enforced by `lint` has a check (LI-5 coverage): later.
- **OQ-4** Order of legacy migration: each EPIC moves the legacy checks it changes (DEC-2).
