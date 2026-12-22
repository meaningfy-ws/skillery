# Decisions log: `rules-to-checks`

- 2026-12-20 · spikes S1 (DEC-13), S2 (DEC-14), S3 (DEC-9) run; `evidence/spike-report.md`.
- 2026-12-20 · PLAN derived: `design.md` D-1 to D-5, `tasks.md` stages 1 to 4, on the
  `contracts-in-code` and `port-contract-tests` PLANs (cited, not contradicted).
- 2026-12-20 · D-1 refines DEC-14 after S2: `socket`, `subprocess`, `urllib`, `http` join
  `domain-no-io` (import-linter), not Semgrep; `pathlib` stays out, Semgrep bans its I/O methods.
- 2026-12-20 · DEC-13 settled by S1: no script; `check-features` greps pytest-bdd's lines, as it
  exits 0 on a finding. pytest 9.2 crashes `--generate-missing`; the scaffold pins 9.0.3 (RISK-10).
- 2026-12-20 · RISK-5's mitigation corrected: no check reads message ids; task 2.2's cell edit
  catches a renamed id.
- 2026-12-20 · spec `pr-review-modes`, scenario "A fully checked entry leaves the region": example
  `BP-STRICT-BASE-MODEL` replaced by `PR-COMPONENT-FIRST`, since the first stays partial (D-5).
- 2026-12-20 · proposal trimmed to fit the MEDIUM budget (30,512 to 19,919 bytes with the PLAN):
  What Changes and Impact become pointers, "What the EPIC must prove" moves to the spec scenarios
  and the tasks' Tests lines, the Because clauses are cut; no decision changed (precedent:
  `contracts-in-code`).
- 2026-12-20 · plan attack, inline (MEDIUM). Counterexamples folded in: RISK-5 overclaimed; cells
  with no partial that overclaim (`PR-CONFIG-DECOUPLED`, `PR-COMPONENT-FIRST`,
  `AP-CROSS-VARIANT-IMPORT`) leave the region (RISK-9); pytest-bdd's exit 0; the pytest 9.2 crash;
  interim cells marked `report-only; ` so measure 1 counts only gating rules; new report-only rules
  lacked the end date in the task template (fixed, Q added to done-when); task 4.9 demanded exact
  byte deltas (now: smaller, no larger).
- cross-check 2026-12-20: 1 clash; fixed in none (reported: `port-contract-tests` D-5). Its rule 5
  cell "`check_port_contracts.py`" matches no tool shape of `tests/test_quality.py`; it should read
  make `check-port-contracts`. Outside this change's folder. Shared files, no clash: `Makefile.tmpl`
  (`mutation-on-changed-code`, `port-contract-tests`), `tiers.tsv` (`port-contract-tests`),
  `meaningfy-code-review/SKILL.md` and `tests/test_quality.py` (`contracts-in-code`); none with
  `assurance-profile`, `model-behaviour`, `shape-kinds`, `test-setup-lanes` (archived).
- 2026-12-20 · gate run 1, 8.9/10, accepted under the owner's standing rule (8.8).
- closing round · answered, all recommendations accepted (owner 2026-12-20: accept all)

## Delivery decisions

- 2026-12-22 · D-6 · stage 1 review (PR 811, 0 Critical, 2 Warning), both rejected under the floor; undo: a fixer in stage 4.
  - W1 the new partial cells read `(partial: report-only)` where D-5 requires `report-only; ` plus a reason: tasks 4.2 to 4.4 delete `report-only; ` from the cell and would leave an empty partial that breaks the PARTIAL regex. Stage 4 writes the final cell text when it moves each rule.
  - W2 `mfy-test-without-assert` misses a bare test whose only "assert" is a comment line starting with `assert` (Semgrep has no statement-level deep ellipsis, so `pattern-not-regex`). Acceptable for a report-only rule; trial 4.1 counts it.
  - W3 (checker) a bare `assert_x(` call is not exempted in `mfy-test-without-assert`: a false positive only, report-only; trial 4.1 counts it.
- 2026-12-22 · D-7 · stage 2 review (PR 815, 0 Critical, 1 high, 4 medium), all rejected under the floor; undo: a fixer in stage 4, after trial 4.1 counts them.
  - H1 `mfy-contract-violation-caught` misses a tuple where `ViolationError` is not the last of two elements; report-only, trial 4.1 counts it.
  - M1 `mfy-model-not-on-strict-base` requires `BaseModel` first in the bases.
  - M2 `mfy-adapter-built-in-service` has no method fixture and its exemption is broad.
  - M3 `mfy-io-in-domain` matches any receiver.
  - M4 the commons and tests exclusions have no fixture proof.
  - The partial wording matches stage 1 and differs from D-1's text; stage 4 writes the final cell text (D-6).
- 2026-12-22 · D-8 · stage 3 (PR 820), builder decision: the sentence of rule 15 in `testing-checklist.md` that named the `bdd-gherkin` traceability check as the full check is dropped, because the `cosmic-python` prose was 20 bytes over its 24576-byte budget and the cell now says it. Review skipped (small stage); checker met 3, unmet 0. Undo: restore the sentence and cut 20 bytes elsewhere.
- 2026-12-22 · D-9 · task 4.1, lead decision by recommendation: closing round Q5 names no trial project (the round was accepted as a whole, owner 2026-12-20, accept all), so the trial runs on this repository (`tools/`, `tests/`, the skills' `scripts/`). Undo: rerun the trial on a project the owner names.
- 2026-12-22 · D-10 · task 4.1, builder decision: trial fixes in the rules. `mfy-test-without-assert` accepts a call of a helper named `assert*`, `expect*`, `check*`, `verify*`, `refus*` or `exit*` (35 false findings); `mfy-skip-without-issue` leaves a `pytest.skip` inside an `if` or `except` (8 false); D-7 H1 and M1 taken (tuple and base order), each with a fixture case. Undo: revert the rule files.
- 2026-12-22 · D-11 · task 4.9, builder decision: INV-3's test `test_review_only_share` counts "review only" entries (13 of 22, 19 of 40; bounds 14 and 20) and asserts the ten promoted entries are none. By design's wider definition ("or every report-only rule and no other tool") the ids read 21, since `PR-MODELS-OVER-DICTS` and `AP-DICT-AS-MODEL` cite only the report-only `mfy-dict-as-model`, which this change does not move; the planned 19 matches the narrower count. Undo: widen the test and raise the bound to 21, or move `mfy-dict-as-model`.
- 2026-12-22 · D-12 · stage 4 review (PR 821), the one fix pass; fixer brief. Accepted: C1 the three layer rules (`mfy-adapter-built-in-service`, `mfy-io-in-domain`, `mfy-model-not-on-strict-base`) match `tests/unit/<comp>/services|models/`, so each gets a `**/tests/**` exclude and a fixture case; C2 `mfy-adapter-built-in-service` and `mfy-io-in-domain` never matched a real file (skillery has no `services/` or `domain/` layer; silence proves nothing), so by lead decision (DEC-7, RISK-6, spec scenario "A rule not yet proven") both go back to `report-only/` with their cells at the D-6 text, tasks 4.5 and 4.7 stay ticked and say "kept report-only, D-12"; only five rules end in `rules/`; C3 the `cosmic-python` pair is 43 bytes over its EPIC start (17771), so the new partial cells are trimmed. Rejected under the floor:
  - design W1: INV-3's wording in `design.md` and "nine promoted" stay as written; D-11 records the count.
  - W2 and W2': the D-10 helper-name and skip regexes are wider than needed; the trial read them.
  - W3: the skip exemption is wider than D-1 and the rule message lacks the tool-missing clause.
  - W4 and correctness W3: the trial left four rules silent.
  - Follow-up lines: a name-by-name helper allow-list for rule 17; the tool-missing clause in the skip rule's message; a trial of the two layer rules on a project with a `services/` or `domain/` layer before their end date (2027-06-30). Counts after the fix: review-only entries stay 13 of 22 and 19 of 40; by the wider reading of D-11 the ids read 23, since `BP-INJECT-ADAPTERS` and `CC-DIP` cite only a report-only rule again. Bytes: `cosmic-python` pair 17771 at the EPIC start (merge-base parent of stage 1, `1a30a4fd`), 17769 now; `meaningfy-code-review` 10742 to 10700. The brief named tasks 4.5 and 4.7; the two rules kept report-only are 4.7 and 4.8 (4.5 is `mfy-contract-violation-caught`, which stays gating). Undo: a later PR.
- 2026-12-22 · D-13 · archive, lead decision: `openspec validate --strict` failed on three requirements over 500 characters; wording only, no scope change. `A rule with a decidable shape is checked, not reviewed` (code-principles-governance) loses its count sentence to a new requirement `Few rules stay review only`. `The default review is two grouped runs` (pr-review-modes) is shortened, and its lens coverage, region anchoring, deep review and agent refusal clauses become four added requirements. `Every Meaningfy Semgrep rule has a fixture test` (quality-checks) is shortened, and its owner citation and its `.yaml` and no-Semgrep clauses become two added requirements. Every SHALL is kept, every original scenario stays under its requirement, and each added requirement has one new scenario. Undo: restore the three bodies.
