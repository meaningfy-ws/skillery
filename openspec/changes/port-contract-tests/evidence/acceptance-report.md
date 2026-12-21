# Acceptance report: port-contract-tests

Change: `openspec/changes/port-contract-tests` (an EPIC, a planned piece of work with its own folder of specification files).

## 1. In short

Services in a Meaningfy project are tested against a fake of each port (the abstract class that
names what a storage or messaging adapter must do). Nothing checked that the fake behaves like the
real adapter, so the fake could drift and service tests stayed green against behaviour the adapter
contradicted (known gap G6). There is now one shared suite per port, run against the fake and every
real adapter, and a check that fails a project when a port lacks that suite. Ports also name the
exceptions they may raise, and the suite proves each one.

## 2. What was done

- **Stage 1**, PR [#799](https://github.com/meaningfy-ws/agent-skills/pull/799): the check script
  `check_port_contracts.py` (finds ports, shared suites, implementations and named exceptions) with
  its tests.
- **Stage 2**, PR [#803](https://github.com/meaningfy-ws/agent-skills/pull/803): the check entered
  the assurance profile (the per-project table of which checks block, report or are off) as the
  `make check-port-contracts` target; the scaffold script installs it; rule 5 of the testing
  checklist was rewritten; `CHANGELOG.md` has a line.

## 3. How it was done

A shared suite is a plain pytest class named `<Thing>Contract`; the fake's test class (unit lane)
and each real adapter's test class (integration lane) inherit it. The check reads source with
Python's `ast` module and never imports project code. Each abstract method lists its exceptions
under a `Raises:` docstring section, and the suite must raise each one. The check is off in the
Script tier, advisory in Standard and enforced in Critical.

## 4. Decisions to vet

- **D-1 and D-4** (stage reviews): 0 Critical findings, 3 Major and 8 Minor in total, all rejected
  under the review floor and listed in follow-up issue #801. Consequence: they stay unfixed until
  triaged. Recommendation: triage #801 later; none blocks.
- **D-2**: rule 5 as built differs from the plan's wording: it names the make target as its checker
  (the form the catalogue parser accepts) and says "shared suite". Consequence: none beyond
  wording. Recommendation: accept.
- **D-3**: stage 2 merged under `merge-on: local-gates` (local gates earn the merge; CI was not
  waited for). Consequence: a red CI would be a follow-up. Recommendation: accept; check CI on #803.

## 5. Demo and assessment

Run: `uv run pytest tests/test_port_contracts.py tests/test_project_setup_templates.py
tests/test_assurance_profile.py`, then `make validate`. Seen: 207 tests passed; `make validate`
exited 0.

Success measure (proposal): on fixture trees, a port with no contract class fails the check, and a
fake returning orders in the wrong order fails the shared suite.

- Port with no contract fails: **pass** (`test_contract_class_missing` and the
  port-without-contract case).
- Drifted fake fails the shared suite: **pass** (`test_drifted_fake_fails_shared_suite`: the fake's
  class fails, the real-adapter stand-in passes).
- Not reached by exempting, skipping or loosening: **pass**; the tests run unmodified.

## 6. Measurements

DEC-10 (size cap): rule 5 file is 6501 bytes before, 6500 after: 1 byte smaller, target met.
`cosmic-python` and `project-setup` prose: no byte added to rule or skill text beyond that rule.
No other target is defined.

## 7. Left open

Follow-up issue #801 (11 rejected review findings). Only `abc.ABC` ports are checked; a
`typing.Protocol` port is out of scope (DEC-4). CI on #803 was not waited for (D-3).

## 8. Your answer

Reply `accept port-contract-tests` or `reject port-contract-tests: <what is wrong>`.
