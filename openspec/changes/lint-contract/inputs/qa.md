# Q&A record: lint-contract

Secondary, preserved, never groomed. The owner was away ("ask me nothing, just execute"; "I trust
your reasoning and your decisions"); under R-0027 every question was answered by the planner's
recommendation, to be validated by the owner. Cross-cutting decisions X-1 to X-10
(`../../economy-rules/inputs/cross-cutting-decisions.md`) are binding and are cited, not re-asked.

## Inputs read (2026-12-15)

- `proposal.md` (SLICED, with "Open for shaping").
- `../economy-rules/inputs/`: `seeds/token-economy-handbook-2026-12-14.md` ("The deterministic
  linter", "Requirements for the linter and quality checks", LI-1 to LI-10, CO-3);
  `seeds/audit-findings-2026-12-14.md` (F-8); `reaudit-2026-12-15.md` (F-8 open, 125 advisory
  notes); `slicing-qa.md` (the six probes placed as a direct PR); `cross-cutting-decisions.md`.
- `../economy-rules/proposal.md` and `specs/economy-rules/spec.md`; `../scenario-runner/proposal.md`.
- `docs/development/roadmap.md`, `governance.md`, `quality.md`; `quality/README.md`; `Makefile`;
  `.github/workflows/validate.yml`; `hooks.yaml` (no lint hook).
- Code: `tools/repo_lint/lint.py` (2,131 lines; `ALL_CHECKS` 47 blocking functions, `METHOD_CHECKS`
  12, five advisory reports in `_print_trigger_notes`, `duplicate_fact_candidates` printed only on a
  failure); `tests/test_repo_lint.py`, `test_repo_lint_negative.py` (285 tests),
  `test_repo_lint_budget.py` (58 tests); `tests/trigger_probes.yaml`; commit `d4375d32`.
- Measured: `make lint` 2.7 s, OK, 125 advisory notes (2026-12-15). `project-setup` templates do not
  call `tools/repo_lint`.
- GitNexus impact on `main`, `_print_trigger_notes`, `trigger_probe_report`, `_procedures` (index 64
  commits behind HEAD, so indicative).

## Finding that changed the shaping: F-8 is a silent exemption, not a miscount

`trigger_probe_report` skips every `metadata.invocation: procedure` skill (`needs_probe = skills -
procedures`). The six skills of F-8 are all procedures (`disable-model-invocation: true`). Commit
`d4375d32` (2026-12-13, "close the procedure preload and probe gaps found in review") removed their 12
probes on purpose, because a model cannot fire a procedure, and made a probe expecting a procedure a
note. The audit of 2026-12-14 counted the silence as full coverage. The roadmap's direct fix "trigger
probes for the six skills" would add probes this check reports as wrong.

## Round 1 (2026-12-15): the proposal's open list

## Q: Do the existing checks get a requirement id and fixtures now, or when next touched?
- Asked because: proposal "Open for shaping" 1; 52 legacy units, most enforce older decisions (D-ids of
  archived EPICs) that map to no handbook requirement.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: legacy checks stay where they
  are, are listed in the JSON as `legacy` with no requirement, and the legacy set may only shrink; a
  legacy check moves onto the contract when an EPIC next changes it — because mapping 52 checks to ids
  now would invent requirement links and is a big-bang rewrite (R-0021); rejected: tagging all now.
- → DEC-2

## Q: JSON output: one file per run or one per layer?
- Asked because: proposal "Open for shaping" 2; LI-7; the three layers of the handbook do not exist yet.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: one file per run, written
  only when `--json <path>` is given, `make lint` writing `.gates/lint.json` — because one run gives one
  result, `.gates/` is already ignored, and a layer can be added as a field later without breaking
  readers; rejected: a file per layer.
- → DEC-3

## Q: Is the lint a core asset projects run (CO-3), or Skillery-only?
- Asked because: proposal "Open for shaping" 3; CO-3 says core ships the lint.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: Skillery-only in this EPIC;
  moving it into core is a later boundary move — because no project runs it today and moving tooling
  into an installed skill is a distribution change beyond MEDIUM; rejected: moving it now.
- → DEC-4, todo OQ-1

## Round 2 (2026-12-15): the form of the contract

## Q: Where is the registry: Python decorators, a Python table, or a data file?
- Asked because: later EPICs add rows; the meta-checks must read the registry from a repository tree.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: one data file
  `tools/repo_lint/registry.yaml`, check functions in the new package `tools/repo_lint/checks/`;
  `ALL_CHECKS` stays the legacy list — because a data file is readable without importing Python and can
  be planted in a fixture tree; rejected: decorators on the 2,131-line file.
- → DEC-5

## Q: What is a fixture pair?
- Asked because: LI-3; the existing negative tests build trees in `tmp_path` by hand, one style each.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: one YAML file per check
  holding a `pass` and a `fail` file tree, run by one harness — because YAML is not scanned by the
  Markdown checks, and one harness proves every check the same way; rejected: free-form tests.
- → DEC-6

## Q: What does a failure say?
- Asked because: LI-2 "names the file, the rule and the fix".
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: each finding has `file`,
  `line`, `message`, `fix`; the rule is the check id and its requirement id; a check that skips an item
  reports it as `exempt` with a reason — because F-8 was a silent skip; rejected: free text.
- → DEC-7

## Q: What happens when an advisory check passes its date?
- Asked because: LI-4 gives a date; LI-1 wants the same result for the same tree.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: the run marks it `overdue`
  and never turns red because of the calendar — because a red `develop` on a date with no commit breaks
  LI-1; rejected: blocking when overdue.
- → DEC-8

## Q: How is F-8 fixed?
- Asked because: the finding above; d4375d32 is the owner's decision of 2026-12-13.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: procedures stay exempt, and
  the new `probe_coverage` check lists each one as exempt with its reason; it lands blocking because the
  catalogue already passes it (X-4) — because re-adding probes a model cannot fire re-decides d4375d32
  outside this EPIC; rejected: requiring probes for procedures.
- → DEC-9; the roadmap's direct fix goes to the owner (`design.md#open-questions`, OQ-2)

## Q: Who checks the contract itself?
- Asked because: LI-5, one requirement one check.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: three registered checks, one
  each for LI-2, LI-3, LI-4, held to the contract like any other — because LI-5; rejected: one
  combined validator.
- → DEC-10

## Q: What is a check id?
- Asked because: legacy output prints function names; JSON readers need a stable key.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: the check function's name,
  snake_case, unique across legacy and contract checks — because the text output stays as it is;
  rejected: a new kebab-case scheme.
- → DEC-11

## Round 3 (2026-12-15): what it must prove, invariants, risks

## Q: What must the EPIC prove (test-scenario interview)?
- Asked because: step 2 of `epic-planning`.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: the spec scenarios of
  `specs/lint-contract/spec.md` — a row without a requirement, fixture or owner fails; a fail tree that
  passes fails the harness; the same tree gives the same JSON with the network blocked; legacy output is
  unchanged; an exempt procedure is listed; a listed skill with no probe blocks — because each is one
  LI requirement or F-8; rejected: Gherkin features (no agent behaviour changes, X-8).

## Q: Which facts must stay true?
- Asked because: step 2, invariants.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: INV-1 to INV-5 of
  `design.md#invariants` (registry rows complete; fixture pair proves both ways; deterministic output;
  legacy set only shrinks; exit code from blocking findings only) — because each is held in more than
  one place; rejected: none.

## Q: What could go wrong in the world around it?
- Asked because: step 2, risks.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: RISK-1 to RISK-5 of
  `design.md#risks--trade-offs`, all mitigated or accepted as written — because none needs scope cut.

## Closing round (step 8), taken at the recommendation

1. Gate gaps: none open (`evidence/clarity-gate.md`).
2. Scenario sign-off: skipped (R-0033).
3. RISK-1 to RISK-5: accepted with their mitigations.
4. Merge policy: the repository's `merge-on: local-gates` (X-8, P-0009).
5. External libraries: none new (PyYAML is already a dependency).
