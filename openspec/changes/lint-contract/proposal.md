<!-- STATUS 2026-12-15: SHAPED and PLAN gated (owner away; decisions by recommendation, to validate).
     Roadmap: docs/development/roadmap.md. Q&A: inputs/qa.md. -->

# EPIC: lint-contract — the linter meets its own standard

**Starts after:** `economy-rules` archived

`scenario-runner` starts after the same EPIC and may add a lint check; both start, the second to land
rebases (`design.md#risks--trade-offs`, RISK-2).

Golden-thread parents: the handbook's "Requirements for the linter and quality checks" (LI-1 to
LI-10) and "The deterministic linter" (`../economy-rules/inputs/seeds/`), audit finding F-8, and the
cross-cutting decisions X-1, X-3, X-4, X-8 (`../economy-rules/inputs/cross-cutting-decisions.md`).

## Appetite

**MEDIUM.** One new capability, a check contract and its harness, with one check moved onto it (probe
coverage) and three checks of the contract itself. The 52 existing check units stay as they are.

## Why

The next four EPICs each add checks (types, workflow fields, agent schema, dependencies). Today the
lint is one 2,131-line file whose checks cite no requirement, print text only, and are not proven to
fail. Its probe-coverage report is silent about the six procedure skills it skips, so the audit read
the silence as full coverage (F-8). New checks added the old way would multiply that.

## Solution outline

Outcome: every new check is a registered unit that cites a requirement id, declares its level and is
proven both ways; one run gives one JSON result that CI, the anatomy view and future audits can read.

1. A registry data file: per check its id, requirement id (X-1, X-3), level, and for an advisory check
   an owner and a date (LI-2, LI-4). The existing checks are listed as legacy and may only shrink.
2. One JSON result per run beside today's text report (LI-7); each finding names the file, the rule
   and the fix, and a check that skips an item says so.
3. A fixture pair per check, one tree that passes and one that fails, run by one harness; a check
   without both does not ship (LI-3). The contract checks itself with three checks, one per LI rule.
4. Probe coverage moves onto the contract: it lists the procedures it exempts and blocks on a listed
   skill with no probe (F-8). Deterministic, local, seconds (LI-1, LI-8).

The form later EPICs follow is `design.md#the-check-contract` (X-4).

## Key decisions

All but DEC-1 are by recommendation (owner away, 2026-12-15), to validate; the reasoning is in
`inputs/qa.md`.

- **DEC-1** Requirement checks land with their own EPICs, one requirement one check (LI-5); this EPIC
  ships the contract, not the type, workflow, agent or dependency checks.
- **DEC-2** (by recommendation) The 52 existing check units are legacy: no requirement id now, listed as
  `legacy` in the JSON, the set only shrinks; one moves onto the contract when an EPIC next changes it —
  a mapping now would invent requirement links (R-0021); rejected: tagging all now.
- **DEC-3** (by recommendation) One JSON file per run, written on `--json <path>`; `make lint` writes
  `.gates/lint.json` — one run, one result; rejected: a file per layer.
- **DEC-4** (by recommendation) The lint stays Skillery tooling here; moving it into core (CO-3) is a
  later boundary move — no project runs it today; rejected: moving it now.
- **DEC-5** (by recommendation) The registry is a data file, `tools/repo_lint/registry.yaml`; new checks
  live in `tools/repo_lint/checks/`; `ALL_CHECKS` stays the legacy list — readable without Python and
  plantable in a fixture; rejected: decorators in `lint.py`.
- **DEC-6** (by recommendation) A fixture pair is one YAML file per check with a `pass` and a `fail` file
  tree, run by one harness — one proof for every check; rejected: free-form tests.
- **DEC-7** (by recommendation) A finding has file, line, message and fix; the rule is the check id and
  its requirement id; a skipped item is reported as exempt with its reason — F-8 was a silent skip;
  rejected: free text.
- **DEC-8** (by recommendation) An advisory check past its date is reported `overdue`; the calendar never
  turns the run red (LI-1); rejected: blocking when overdue.
- **DEC-9** (by recommendation) F-8: procedures stay exempt from probes (commit `d4375d32`, a model cannot
  fire them) and are listed as exempt; `probe_coverage` lands blocking because the catalogue passes it
  (X-4); rejected: requiring probes for procedures.
- **DEC-10** (by recommendation) The contract is checked by three registered checks, one each for LI-2,
  LI-3 and LI-4 (LI-5); rejected: one combined validator.
- **DEC-11** (by recommendation) A check id is the check function's snake_case name, unique across
  legacy and contract checks; the text output stays as it is; rejected: a new id scheme.

## Rabbit-holes

- Rewriting `lint.py` wholesale. Move a check only when the contract needs it (DEC-2).
- Deciding what a probe for a procedure would mean: the owner's (`design.md#open-questions`, OQ-2).
- The three handbook layers, the anatomy view and CI annotations: later readers of the JSON.

## No-gos

- No new requirement checks beyond the probe-coverage move (DEC-1).
- No model call or network in any check (LI-1).
- No change to the legacy checks' messages or text output, and no requirement id given to them here.
- No pre-commit hook, no CI annotation, no JSON Schema file for the result.
- No move of the lint into a bundle (DEC-4).

---

## What Changes

- `tools/repo_lint/`: `contract.py` (finding, result, registry loader, runner, JSON), `registry.yaml`,
  `checks/` (the three contract checks and `probe_coverage`); `lint.py` `main` runs through the runner
  and gains `--json`; `trigger_probe_report` removed.
- `tests/`: `test_lint_contract.py`, `test_lint_fixtures.py`, `lint_fixtures/*.yaml`; the three probe
  tests move to the fixture.
- `Makefile` `lint` writes `.gates/lint.json`; `docs/development/governance.md` "Adding a check";
  `CHANGELOG.md`.

## Capabilities

### New Capabilities

- `lint-contract`: how a catalogue check is declared, proven and reported.

### Modified Capabilities

None.

## Impact

Skillery tooling and CI; every later EPIC's checks cite `design.md#the-check-contract` (X-4).
