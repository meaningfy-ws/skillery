## ADDED Requirements

### Requirement: Each test lane runs a named Hypothesis profile

The scaffold's `tests/conftest.py` SHALL register three Hypothesis profiles, `dev` (25 examples),
`gate` (100 examples, derandomised) and `tester` (1000 examples), each without a deadline, and
SHALL load `dev` as the default. `make test` SHALL pass `--hypothesis-profile=gate`; no other lane
SHALL pass a profile. The profile SHALL be chosen by the flag, never by an environment variable.
Answers gap G5 of the seed.

#### Scenario: The full gate runs the same examples twice

- **WHEN** a freshly scaffolded repository with one property test runs that test twice with the
  profile flag that `make test` passes
- **THEN** the flag is `--hypothesis-profile=gate`, and both runs try the same 100 examples

#### Scenario: The fast lanes and a bare run use the dev profile

- **WHEN** the same property test runs with no profile flag, as in `make test-fast` or a narrow check
- **THEN** it tries 25 examples, and no lane recipe but that of `make test`, in the Makefile or in
  `test-control.mk`, carries `--hypothesis-profile`

#### Scenario: The tester names its own profile

- **WHEN** the property test runs with `--hypothesis-profile=tester`
- **THEN** it tries 1000 examples

### Requirement: A characterisation lane pins behaviour during a modernisation

The scaffold SHALL stamp the `characterisation` marker on every test under
`tests/characterisation/`, register the marker in `pytest.ini`, and offer the lane
`make test-characterisation`. `make test` SHALL run these tests; `make test-fast` and
`make test-changed` SHALL NOT select them. The modernisation reference SHALL make the pin the first
step of the plan and SHALL say that at the close each golden file becomes a scenario test or is
deleted with a decision id. Answers gap G7 of the seed.

#### Scenario: A pin is selected by its own lane and not by the fast lanes

- **WHEN** a scaffolded repository holds `tests/characterisation/test_pin.py` and a unit test
- **THEN** the selection `characterisation and not unit` collects the pin, and the selection of
  `make test-fast` does not

#### Scenario: Every other lane is unchanged

- **WHEN** a repository without `test-control.mk` dry-runs each test lane
- **THEN** each dry run equals the recorded one, and only `test` and `test-characterisation`
  differ from before this change

#### Scenario: The modernisation plan starts with the pin

- **WHEN** a reader opens section *2. Plan* of `modernizing-existing-projects.md`
- **THEN** step 1 is the pin in `tests/characterisation/`, and it names the close: each golden
  file becomes a scenario test or is deleted with a decision id
