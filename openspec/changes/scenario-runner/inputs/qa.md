# Shaping and planning record: scenario-runner (2026-12-15)

Secondary input, never groomed. The owner was away and said "ask me nothing, just execute" and "I
trust your reasoning and your decisions". Under R-0027 every question was answered by the planner's
recommendation, recorded as decided and marked for the owner to validate. X-1 to X-10 are binding and
were cited, never re-asked. Four rounds, the LARGE cap.

## Input set

- `../proposal.md` as sliced (its "Open for shaping" list is round 1).
- `../../economy-rules/inputs/seeds/token-economy-handbook-2026-12-14.md`: "Test-driven skill
  development", SY-6, SK-11, C4, C6, LI-10, "Telemetry".
- `../../economy-rules/inputs/seeds/audit-findings-2026-12-14.md`: F-8, change-list item 3.5.
- `../../economy-rules/inputs/reaudit-2026-12-15.md`: item 3.5 OPEN.
- `../../economy-rules/inputs/slicing-qa.md`: Q-4 (absorb `evaluate-catalogue`'s runner and spend
  rules), context-economy as the first baseline.
- `../../economy-rules/inputs/cross-cutting-decisions.md`: X-1 to X-10 (binding).
- `../../evaluate-catalogue/`: proposal (re-shape of 2026-12-15), design D-1 to D-9 and DD-1 to DD-9,
  `inputs/approvals.md` (measured unit costs), `specs/catalogue-evaluation/spec.md`.
- `../../context-economy/`: proposal, `evidence/token_anatomy.py`, `evidence/token-anatomy-2026-12-14.md`.
- `../../evidence-scope/proposal.md` (gated).
- Code: `tools/trigger_run.py`, `tools/trigger_upload.py`, `tools/trigger_cases.py`,
  `tests/evals/README.md`, `tests/features/`, `skills/session-retrospective/scripts/session_digest.py`
  and `epic_report.py`, `skills/epic-delivery/scripts/quiet-gate.sh`, `Makefile`,
  `skills/guardrails/assets/session-thresholds.json`, agent frontmatter models, `claude --help`
  (2.1.347: `--max-budget-usd`, `--model`, `--max-turns` exist).
- `docs/development/roadmap.md`; sibling `lint-contract/proposal.md`, `economy-rules/proposal.md`.

Seeds are cited in place, not copied: they are already archived, never groomed, in `economy-rules`.

## Round 1: the open list

## Q-1: Where do the scenarios run: locally, or affected scenarios on each PR?
- Asked because: the handbook says each PR; `evaluate-catalogue` and X-7 say no eval in CI.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: locally, under a dated
  approval, never in CI; the runner refuses when `CI` is set — because X-7 binds it and a PR job would
  spend without a dated approval; rejected: a PR job now.
- → DEC-3

## Q-2: Which Langfuse: the installed plugin's endpoint, or self-hosted?
- Asked because: the handbook offers both; self-hosting costs servers.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: whatever
  `LANGFUSE_BASE_URL` names, today the installed plugin's endpoint; upload optional, after the local
  record — because the gate needs no Langfuse and hosting is spend; rejected: choosing a host now.
- → DEC-4

## Q-3: What cost margin, and who records an accepted increase?
- Asked because: the handbook proposes 15 % and names no one.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: 15 % over the baseline
  median per scenario, data in `tests/scenarios/policy.yaml`; the owner records an accepted increase
  as a `DEC-` in the causing change — because spend is the owner's; rejected: the lead accepting.
- → DEC-5

## Q-4: The first spend approval: amount, and which model runs the scenarios?
- Asked because: `evaluate-catalogue` used Haiku only; X-6 names models per role.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: the models each role
  names, pinned; amounts OPEN for the owner (X-7), the planner states only how the estimate is built
  (runs × measured unit cost) — because Haiku measures a different system; rejected: Haiku only.
- → DEC-6; amounts: tasks.md OQ-1, OQ-2

## Q-5: A spike first?
- Asked because: the cost and stability of one headless run are unknown.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: yes, the EPIC's first
  model run, the shaping scenario three times; it sets runs per comparison — because a 15 % margin is
  meaningless if one run varies more; rejected: baselines first.
- → DEC-7

## Round 2: shape of the solution (confirms round 1: local, optional Langfuse, 15 %, named models)

## Q-6: What is the record source for tokens and cost?
- Asked because: DEC-2 says "Langfuse route"; `session_digest.py` warns Langfuse drops spans and has no cost.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: the scratch home's local
  transcripts through `session_digest.py`, plus the CLI's `total_cost_usd`; Langfuse is a mirror —
  because it is exact and needs no network; rejected: Langfuse as source.
- → DEC-2 (refined)

## Q-7: Which first scenarios, and how small?
- Asked because: a delivery run with a PR needs GitHub and costs most.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: shape phase of the
  Quick Start seed; one stage of a one-task SMALL PLAN with no remote, stopping at the gated commit —
  because they are the cheapest runs that exercise both methodologies; rejected: a full delivery.
- → DEC-8

## Q-8: Deterministic scores only, or a rubric judge now?
- Asked because: the outline names both; a judge is another model run and drifts.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: deterministic only; a
  rubric arrives with the first scenario that needs one — because both first scenarios can be checked
  by files and commands (R-0021); rejected: a judge now.
- → DEC-9

## Q-9: Where do the absorbed spend rules live?
- Asked because: `catalogue-evaluation` is a capability of an unarchived change.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: a requirement of
  `skill-scenarios`; no delta on `catalogue-evaluation` — because a delta needs a living spec;
  rejected: editing `evaluate-catalogue` here.
- → DEC-10

## Q-10: A lint check for scenario folders?
- Asked because: LI-10 asks the linter to check scenarios; X-4 fixes the check form.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: a pytest test now; the
  lint check later in `lint-contract`'s form — because the contract may not have landed; rejected: a
  lint check now.
- → DEC-11

## Q-11: What is "context-economy's measurements as first baseline"?
- Asked because: the aggregates are of real work, not of a scenario.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: the spike's reference for
  start-up tokens (47,017 after the owner's levers); scenario baselines are their own first runs —
  because like must be compared with like; rejected: aggregates as baselines.
- → DEC-12

## Q-12: Where does the merge rule for skill changes live, and does it block?
- Asked because: a blocking stale-baseline check would force spend on every skill PR.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: the Definition of Done
  in `docs/development/README.md`, with a recorded skip when no approval exists; nothing blocks
  `make validate` — because spend needs consent; rejected: blocking.
- → DEC-13

## Q-13: Does the runner cap a run's spend?
- Asked because: DEC-1 forbids limits given to a session; X-7 wants spend bounded.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: `--max-budget-usd` set to
  the approval's remaining amount, a process ceiling no prompt carries — because an overrun is
  otherwise found after it happened; rejected: no ceiling.
- → DEC-14

## Q-14: Where do baselines and run records live?
- Asked because: the handbook says "the runner adds the measured cost as the baseline", nowhere.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: `baseline.json` beside
  each scenario; one JSONL line per run in the change's `evidence/scenario-runs.jsonl`; transcripts
  never committed — because the spend log must live with its approval; rejected: a database.
- → DEC-15

## Round 3: test scenarios, invariants, risks

## Q-15: What must the EPIC prove?
- Asked because: the test-scenario interview (step 2).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: the spec's scenarios,
  proven by pytest with a stub `claude` (refusal without approval or in CI; record fields; cost over
  margin fails; score drop fails; incomparable records; accept only on pass; affected by hash), and
  one `@manual` acceptance: a real approved run of both scenarios — because only the real run proves
  the headless path; rejected: manual checks only.

## Q-16: Which facts must stay true?
- Asked because: the invariants question.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: INV-1 to INV-4 of
  `design.md#invariants` (approval before any run; spend within ceiling; baseline changes only by
  accept; affected iff a covered hash differs) — because each is kept in two places.

## Q-17: What could go wrong around this EPIC?
- Asked because: the risk question.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: RISK-1 to RISK-7 of
  `design.md#risks--trade-offs`, each mitigated; scope traps went to Rabbit-holes.

## Round 4: what the closing decision round would ask

## Q-18: Scenario sign-off?
- Asked because: step 8 asks the developer to sign off the scenarios.
- Answer: Skipped under R-0033 (no scenario sign-off); recorded here and in tasks.md.

## Q-19: Accept RISK-1 to RISK-7? Merge policy? External libraries?
- Asked because: the closing round's items 3 to 5.
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: accept all seven with
  their mitigations; merge on `local-gates` (X-8); no new library (PyYAML is already a dev
  dependency) — because none changes scope; rejected: none.

## Plan attack (step 7, `plan-attacker`, 2026-12-15): revisions, not an elicitation round

## Q-20: How is spend counted when a run leaves no record, or two runs overlap?
- Asked because: attack 1 and 7 (undercount, stale spent, any approvals path).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: a `started` line before
  each run, its cap charged until a final record exists, one `flock` per evidence file, fixed paths
  from `--change` — because spend must be over-counted, never under; rejected: trusting convention.
- → DEC-17 (`../design.md#dec-17`)

## Q-21: What does an approval row bound?
- Asked because: attack 2 and 8 (unverified budget stop, `*` scope, self-referential estimate).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: each row names
  scenarios, models, runs, a per-run cap and a ceiling; no `*`; estimate uses the cap until a baseline
  exists — because the first spend has no measured unit cost; rejected: ceiling only.
- → DEC-18 (`../design.md#dec-18`)

## Q-22: How is the copied login protected?
- Asked because: attack 3 and 4 (readable by the child, `finally` skipped on a kill, rotation).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: file tools denied on the
  home's `.claude/`, Bash command-scoped only, leftover homes swept, transcripts scanned for the token,
  expired login refused; rotation is RISK-9, checked in the spike — because a leaked login cannot be
  undone; rejected: relying on `finally`.
- → DEC-19 (`../design.md#dec-19`)

## Q-23: Which runs does compare score?
- Asked because: attack 5 (one flake fails the gate, mixed versions, flipping scores).
- Answer: Decided by recommendation (owner away, 2026-12-15), to validate: only `ok` runs of the
  current hash; `infra` runs are rerun up to two times; `STALE` and `INSUFFICIENT` verdicts; score
  tolerance 0 over three-run medians; `runs` drops to 1 only if the spread holds twice — because noise
  must not read as regression; rejected: any bad run fails.
- → DEC-20 (`../design.md#dec-20`)

## Readiness check (step 5, lightweight)

Problem stated with evidence (F-8, re-audit 3.5); appetite named; no-gos present; every open item of
the sliced proposal decided (DEC-3 to DEC-7); parents cited. Pass. Spec deltas written inline at
LARGE: a recorded deviation (`design.md#dec-16`).

## Round 5, 2026-12-16: the group-A re-shape (logged event; no question sent, R-0027)

The owner's instruction, through the coordinator: merge the four measurement changes
(`scenario-runner`, `evidence-scope`, `evaluate-catalogue`, `context-economy`) into one main EPIC
and close the others as deferred; challenge the shaping, resolve conflicts, leave the main EPIC
executable. Each answer below is by recommendation, to validate (OQ-7).

What was read: the four folders; `tools/scenarios/approvals.py` (any `|` line must be a
seven-column row); `tools/outcome_upload.py`, `tools/trigger_run.py`, `tests/evals/README.md`; the
record `3994c5f23bb0`; `git log` of `develop` (commit `6c68f77a`, PR #606); the archived
`agent-contract` (its task 4.1 skipped, D-19); `openspec/roadmap.yaml` (group-A notes).

## Q-24: Which EPIC is the main one?
- Answer: this one: it owns the runner, the spend requirement and the ledger format; three stages
  are merged. `evidence-scope`'s text is on `develop`, so what it has left is measurement.
- → DEC-21

## Q-25: What moves, what stays?
- Answer: `evidence-scope` tasks 2.1 to 3.2 and its six deltas move; `evaluate-catalogue` and
  `context-economy`'s levers stay, so the EPIC stays LARGE (R-0022).
- → DEC-22

## Q-26: Three run routes?
- Answer: two kinds, one route each; `trigger_run.py` is superseded; three thin uploaders on one
  route module stay. The five cases are not rebuilt as scenarios (they need a judge).
- → DEC-23

## Q-27: `evidence-scope` DEC-9 (Langfuse is home) against DEC-2 (local record)?
- Answer: the change's files are the record, Langfuse a copy; DEC-9's dataset stays as a copy.
- → DEC-24 and the new `skill-scenarios` requirement

## Q-28: Three approvals ledgers?
- Answer: one per running change, seven columns; after the merge one running change, so one ledger.
- → DEC-25

## Q-29: Do the runner's scores rest on `evidence-scope`?
- Answer: no longer: the `covers:` line is built and the cases do not use the runner.
- → DEC-26

## Q-30: The check-scope text merged before *before* ran?
- Answer: measure against a reversed base; corrections first; owner asked whether intended (OQ-10).
- → DEC-27, DEC-28

## Q-31: The probe's 0.0 score?
- Answer: keep the run's work and transcript (without the login), diagnose once, fix once, else cut.
- → DEC-29, design D-33

## Readiness check (step 5, lightweight), 2026-12-16

Problem and appetite stated; no-gos merged; each conflict decided (DEC-21 to DEC-29); parents
cited. Pass.
