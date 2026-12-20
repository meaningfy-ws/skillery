> Derives from: `rules-to-checks` (EPIC, `proposal.md`)

## Records touched

Specs `quality-checks`, `code-principles-governance`, `pr-review-modes`; `contracts-in-code` DEC-4,
DEC-10; `port-contract-tests` D-4, D-5; `tiers.tsv`; `evidence/spike-report.md` (S1 to S3, sums).

## Decisions

### D-1 Rules (DEC-6, DEC-11, DEC-12, DEC-14, DEC-19)
Style of `mfy-test-real-sleep.yaml`; message: the rule's text, its owner, the fix. Domain:
`**/domain/**`, `**/models/**`; tests: `**/tests/**`.

| Rule | Flags | Leaves alone |
|---|---|---|
| `mfy-test-without-assert` | `def test_*` with no `assert`, `pytest.raises`, `pytest.warns`, `call_and_validate` or `assert_*` call, at any depth | a reasoned suppression |
| `mfy-model-copy-update` | `model_copy(..., update=...)` in tests | `model_copy()` |
| `mfy-skip-without-issue` | `pytest.mark.skip`, `pytest.mark.xfail`, `pytest.skip`, `pytest.xfail` holding no `https?://` or `#[0-9]+` | `skipif`, `importorskip` |
| `mfy-model-not-on-strict-base` | a domain class on `BaseModel` or `pydantic.BaseModel` | `commons/` |
| `mfy-adapter-built-in-service` | in `services/`, inside a function, a call of a capitalised name imported from an `adapters` module | `$P or $C(...)`, `raise $C(...)` |
| `mfy-io-in-domain` | in the domain, `open(`, `io.open(`, `.read_text`, `.write_text`, `.read_bytes`, `.write_bytes`, `.unlink`, `.mkdir`, `.iterdir`, `.glob`, `.rglob` | `Path("a") / "b"` |
| `mfy-contract-violation-caught` | outside tests, an `except` naming `ViolationError`, dotted or in a tuple | `pytest.raises` in a test |

S2: `socket`, `subprocess`, `urllib`, `http` join `domain-no-io`; `pathlib` does not, a `Path` value
being legal. `MESSAGE_FORM` and step 3 of `docs/development/quality.md` accept
`design-by-contract:[A-Z]{2}-[A-Z0-9-]+`.

### D-2 End date (DEC-8)
`metadata: end-date: 2027-06-30` on every rule in `report-only/` (closing round Q4).
`end_date_problems(folder, today)` returns `<rule>: no end date`, `<rule>: end date <d> is not a
date` or `<rule>: end date <d> has passed`. A move to `rules/` is a pure `git mv`.

### D-3 Edge pass (DEC-9, S3, RISK-3)
`EDGE_MAX_COMPLEXITY ?= 5` beside `PACKAGE_NAME`; `lint` adds after the root pass:
```make
	@ edges=$$(find $(PACKAGE_NAME) -type d \( -name entrypoints -o -name adapters \)); [ -z "$$edges" ] \
	  || uv run ruff check --select C901 --config 'lint.mccabe.max-complexity = $(EDGE_MAX_COMPLEXITY)' $$edges
```
An existing repository sets the variable to its highest edge complexity and lowers it per refactor.

### D-4 `check-features` (DEC-13, S1)
No script. Row after `tests`: `features make check-features off enforced enforced Feature scenarios
bound to tests`. Target, after `test-characterisation`:
```make
check-features: ## Check that each feature scenario is bound to a test (pytest-bdd)
	@ [ ! -d $(TEST_PATH)/feature ] || { out=$$($(PYTEST) $(TEST_PATH)/feature -q -p no:cacheprovider \
	  --generate-missing --feature $(TEST_PATH)/feature 2>&1) || { echo "$$out"; exit 1; }; \
	  bad=$$(echo "$$out" | grep -E '^(Scenario "|ERROR )'); [ -z "$$bad" ] || { echo "$$bad"; exit 1; }; }
```

### D-5 Cells and regions (DEC-3 to DEC-5, DEC-7, DEC-15, DEC-19)
A Semgrep cell's partial starts `report-only; ` until its rule moves. Items 15 and 17 keep their
numbers.

| Label | Leaves the prose | Checked by |
|---|---|---|
| rule 6 | "Never `model_copy(update=…)`: it skips validation." | Semgrep `mfy-model-copy-update` (partial: factories and scopes are reviewed) |
| rule 14 | the `skip` or `xfail` sentence | Semgrep `mfy-skip-without-issue` (partial: quarantine is reviewed) |
| rule 15 | its text | make `check-features` (partial: `bdd-gherkin`'s traceability check is reviewed) |
| rule 17 | its text | Semgrep `mfy-test-without-assert` (partial: an `assert_*` helper is reviewed) |
| `BP-INJECT-ADAPTERS`; `CC-DIP` | "; it never builds a concrete adapter in its logic"; none | Semgrep `mfy-adapter-built-in-service` (partial: the parameter's type is reviewed) |
| `BP-STRICT-BASE-MODEL` | "Domain models inherit one" becomes "The" | Semgrep `mfy-model-not-on-strict-base` (partial: the base's settings and field reads are reviewed) |
| `AP-IO-IN-MODELS` | none | import-linter, a forbidden contract; Semgrep `mfy-io-in-domain` (partial: unlisted clients are reviewed) |
| `AP-LOGIC-IN-EDGES` | none | Ruff `C901` (partial: ceiling 5 on edges; placement is reviewed) |
| `CC-LSP` | none | make `test`; make `check-port-contracts` (partial: behaviour beyond a port's contracts and suite is reviewed) |
| `AP-CONTRACT-WEAKENED` | none | its cell; Semgrep `mfy-contract-violation-caught` (partial: a weakened condition is reviewed) |

`make test` runs the port contracts that implementations inherit (`contracts-in-code`). The lens
intro "cover the catalogue" becomes "cover the entries no gating check fully enforces,"; `design`
drops `PR-COMPONENT-FIRST`, `AP-CROSS-VARIANT-IMPORT`, `PR-CONFIG-DECOUPLED`; promoted ids stay,
partial. Sums: `cosmic-python` -51, `meaningfy-code-review` -42. At the close: 13 of 22 (rule 5 is
`port-contract-tests`'), 19 of 40.

## Algorithm / approach

Per rule: fixture, rule, `semgrep scan --test`. Checks are read-only, safe to retry. Example:
`repo = MongoOrderRepository(url)` in `orders/services/place.py` gives one line;
`repo = repo or MongoOrderRepository(url)` none.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Drop `report-only; ` before the move | drop it in 4.2 to 4.8 | measure 1 |
| Restate a rule in `quality/README.md` | the message carries it | RISK-8 |
| Forbid `pathlib` in import-linter | Semgrep on its methods | a `Path` value is legal |
| Trust pytest-bdd's exit code | keep its finding lines | S1: exit 0 |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Each rule in `rules/` or `report-only/` is named by a cell; each named rule exists | breaks: a cell names a missing rule | create: 1.2 to 2.5; update: a cell edit; replace: 4.2 to 4.8; delete: a rule dropped at its date; bulk or import: a rebase; internal: none | `test_the_live_catalogue_names_only_real_checkers` |
| INV-2 | A rule in `report-only/` has an end date not passed | breaks: a past date | create: 1.2 to 2.5; update: a metadata edit; replace: none; delete: none; bulk or import: a rebase; internal: the date passes | `end_date_problems`, `today` injected |
| INV-3 | Of items 1 to 22 and the 40 `cosmic-python` ids, at most 14 and 20 are reviewed, the nine promoted none | breaks: rule 17 back to review only | create: none; update: a cell edit; replace: none; delete: an item removed; bulk or import: a rebase; internal: none | `test_review_only_share` |
| INV-4 | No lens region names a fully checked entry | breaks: `PR-COMPONENT-FIRST` in `design` | create: a region id; update: a cell losing its partial; replace: none; delete: none; bulk or import: a rebase; internal: none | `test_no_region_names_a_fully_checked_entry` |
| INV-5 | A fresh skeleton passes `make check-all` | breaks: the example test trips a rule | create: a gating rule; update: a template edit; replace: none; delete: none; bulk or import: none; internal: none | `evidence/scaffold-probe.md` |

Reviewed: review only, or every Semgrep rule named in `report-only/` and no other tool; the sets
stay 22 and 40. Fully checked: no review part, partial or `report-only/` rule; `CC-*` is not read.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Semgrep missing | `needs_semgrep` skips | install 1.185.0; Done when needs the run |
| End date missing, malformed or passed | D-2 | `make validate` fails, naming rule and date |
| pytest past 9.0.3 crashes pytest-bdd | non-zero exit | output printed, fail (RISK-10) |
| No `tests/feature`, no edge folder | `-d`, empty `find` | exit 0, silent |
| False finding in the trial | `evidence/trial-run.md` | fix and `# ok:` case, or report-only |
| No trial project, or the id of 2.2 gone | 4.1 or 2.2 cannot start | stop and ask (RISK-5, RISK-6) |

## Risks / Trade-offs

- RISK-1 to RISK-8: `proposal.md#risks`; RISK-5 is caught by 2.2's row edit, no check reads
  message ids.
- **RISK-9** Overclaiming cells with no partial (`PR-CONFIG-DECOUPLED`, `PR-COMPONENT-FIRST`,
  `AP-CROSS-VARIANT-IMPORT`) leave `design`. Medium, low. Accept: fix the cell, not the region.
- **RISK-10** A pytest bump breaks `--generate-missing`. Medium, low. Accept: it fails loud.
- **RISK-11** `design-by-contract`'s cap; its cell grows 85 bytes. Low. 2.2 runs its cap test.
- **RISK-12** Shared files, `tasks.md#roadmap`. High, low. The second to land rebases.

## Open Questions

None; open inputs: `evidence/closing-round.md`.
