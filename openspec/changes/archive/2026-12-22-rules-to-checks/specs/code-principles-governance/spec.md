## ADDED Requirements

### Requirement: A rule with a decidable shape is checked, not reviewed
Each of `cosmic-python`'s testing rules 6, 14, 15 and 17 SHALL name a gating check in its "Checked
by" value, and so SHALL the catalogue entries `BP-STRICT-BASE-MODEL`, `CC-LSP` and
`AP-LOGIC-IN-EDGES`. `BP-INJECT-ADAPTERS`, `CC-DIP` and `AP-IO-IN-MODELS` SHALL name their report-only
Semgrep rule (`mfy-adapter-built-in-service`, `mfy-io-in-domain`) with what stays reviewed, until it
gates. A partial value SHALL say what stays reviewed (rules-to-checks DEC-3, D-12).

#### Scenario: A test that asserts nothing
- **WHEN** a test function in `tests/unit/` has no `assert`, no `pytest.raises`, no `pytest.warns` and no call named `assert_*`
- **THEN** `make check-semgrep` fails with one line citing testing rule 17

#### Scenario: A contract as the oracle
- **WHEN** a property test calls a contracted function and carries a suppression of `mfy-test-without-assert` with its reason
- **THEN** `make check-semgrep` passes

#### Scenario: A concrete adapter built in a service
- **WHEN** a function in `services/` calls the constructor of a class imported from `adapters/` in its body
- **THEN** `mfy-adapter-built-in-service` reports it as one line citing `BP-INJECT-ADAPTERS`, and `make check-semgrep` still passes while the rule is report-only

#### Scenario: The production default of an injected adapter
- **WHEN** a service writes `loader = loader or PackageLoader()`
- **THEN** `make check-semgrep` passes

#### Scenario: A model off the strict base
- **WHEN** a class in `domain/` inherits `BaseModel` directly
- **THEN** `make check-semgrep` fails with one line citing `BP-STRICT-BASE-MODEL`

#### Scenario: The shared base itself
- **WHEN** the class in `commons/` that defines the strict base inherits `BaseModel`
- **THEN** `make check-semgrep` passes

#### Scenario: A file read in the domain
- **WHEN** a function in `domain/` calls `open(` or `Path.read_text`
- **THEN** `mfy-io-in-domain` reports it as one line citing `AP-IO-IN-MODELS`, and `make check-semgrep` still passes while the rule is report-only

#### Scenario: A skip without an issue link
- **WHEN** a test carries `pytest.mark.skip` whose reason holds no issue link
- **THEN** `make check-semgrep` fails with one line citing testing rule 14

#### Scenario: A skip for a missing tool
- **WHEN** a test carries `pytest.mark.skipif` on a tool that is not on the machine
- **THEN** `make check-semgrep` passes

#### Scenario: Validation skipped in a test
- **WHEN** a test calls `model_copy(update=` on a model
- **THEN** `make check-semgrep` fails with one line citing testing rule 6

#### Scenario: A caught contract violation
- **WHEN** code outside `tests/` catches an icontract violation
- **THEN** `make check-semgrep` fails with one line citing `AP-CONTRACT-WEAKENED`

#### Scenario: An expected violation in a test
- **WHEN** a test asserts a violation with `pytest.raises`
- **THEN** `make check-semgrep` passes

### Requirement: Few rules stay review only
Of the 22 testing rules at most 14, and of the 40 catalogue entries at most 20, SHALL be "review
only" (rules-to-checks DEC-4).

#### Scenario: The count at the close
- **WHEN** the "Checked by" values are counted when this change closes
- **THEN** at most 14 of the 22 testing rules and at most 20 of the 40 catalogue entries say "review only"

### Requirement: A promoted rule's text lives in its check
When a rule becomes a check, the clause the check enforces SHALL move into the check's message or
output and SHALL leave the prose of the testing checklist or the catalogue; no other prose file
SHALL receive it. The edits to `cosmic-python`'s reference files SHALL delete at least as many bytes
as they add (rules-to-checks DEC-19).

#### Scenario: Rule 6 promoted
- **WHEN** `mfy-model-copy-update` gates
- **THEN** its message says that `model_copy(update=…)` skips validation, and testing rule 6 no longer carries that sentence

#### Scenario: The byte sum
- **WHEN** the change's edits to the two `cosmic-python` reference files are summed
- **THEN** the sum is zero or negative, and the prose budget lint stays green
