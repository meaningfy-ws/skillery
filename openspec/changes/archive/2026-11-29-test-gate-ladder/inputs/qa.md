# Q&A record: test-gate-ladder (secondary, never groomed)

Seeds: `seeds/issue-365.md` and `seeds/issue-364.md` (the bodies of meaningfy-ws/skillery#365 and
#364, verbatim). Context the developer gave with the request:
- the principle *When a check runs* is already in `test-strategy`;
- `epic-delivery` applies the gates (`stage-loop.md` step 2, the check ledger) and is not duplicated;
- rdf-persistence is the reference;
- the tooling stays in `rdf_persistence.testkit` (#362);
- #363, #366, #367 and #389 are out.

Two rounds (the SMALL cap), 2026-11-29.

Read at intake:
- skillery: `test-strategy` (`SKILL.md`, `references/software.md`), `project-setup`
  (`SKILL.md`, `references/testing-setup.md`), `epic-delivery/references/stage-loop.md`, the specs
  `test-strategy` and `lean-project-templates`, `skill-budget.yaml`,
  `tools/repo_lint/lint.py` (`prose_budget`, `design_budget`), the archived change
  `2026-11-29-epic-delivery-test-gates`, and issues #360, #362, #363;
- rdf-persistence: `AGENTS.md:60-95`, `Makefile:45-80, 286-300`,
  `rdf_persistence/testkit/containers/fixtures.py:80-120`, `tests/conftest.py:50-80`,
  `docs/modules/ROOT/pages/develop/testing.adoc:172-261`, and
  `openspec/changes/archive/2026-11-26-test-memory-followups/evidence/seed-spike.md`.

Intake findings:
- `project-setup`'s prose is 24,570 of 24,576 bytes.
- Markers by folder and `timeout_method = signal` are already in `testing-setup.md`.
- The precise coverage fact is that testmon 2.4.0 raises `TestmonException` beside pytest-cov with
  branch coverage on, and records nothing.
- pytest allows `pytest_plugins` only in the rootdir conftest, so the container folders' conftests
  load the plugin from `pytest_configure`.

## Round 1

## Q: project-setup has 6 bytes of headroom and #364 adds about 600. How do we fit it?
- Asked because: `prose_budget` fails a skill over 24,576 bytes that has no exception.
- Answer: move the testmon facts to `test-strategy`, which is already exempt.
- → DEC-3

## Q: Where do #365's lane conventions live?
- Asked because: two of the five are already in `testing-setup.md`; #365 asks for `test-strategy`.
- Answer: `testing-setup.md`. `project-setup` owns the pytest setup.
- → DEC-4

## Q: Where in test-strategy does the gate ladder go?
- Asked because: the body is 9.4 KB against its 6 KB target.
- Answer: a section in `references/software.md`. *When a check runs* gets one pointer, and
  `stage-loop.md` step 2 gets a citation only.
- → DEC-1, DEC-2

## Q: Risk: what outside this EPIC could change and make the text wrong? Which do we mitigate?
- Asked because: R-0002, the general risk question.
- Answer: mitigate three:
  - testmon behaviour moves: name 2.4.0;
  - a project has no queue: say "where the project has the queue" and name the testkit;
  - the ladder and the stage loop drift: cite, and a spec scenario.
- Accepted: rdf-persistence evolves. The text states rules, not its file:line.
- → RISK-1 to RISK-4

## Round 2

## Q: About 450 bytes still go into project-setup. How do we fit them?
- Asked because: round 1 moved only the testmon facts.
- Answer: trim `project-setup`'s own prose to fit. No exception.
- → DEC-5

## Q: What must the EPIC prove?
- Asked because: the test-scenario interview.
- Answer: all four:
  - the spec scenarios;
  - a paper replay of rdf-persistence's gate table and container fixtures;
  - `make validate` green;
  - a new pytest test.
- → DEC-6

## Q: Does the ladder name the queue mechanism?
- Asked because: #362 kept the tooling in rdf-persistence; RISK-2's mitigation needs a name.
- Answer: name it (`rdf_persistence.testkit.run_queue`, one lock per user). The Makefile wiring
  stays with #363.
- → DEC-7

## Q: How is the coverage fact worded?
- Asked because: the issue's wording ("records nothing under coverage") is looser than the spike.
- Answer: the precise wording: testmon 2.4.0 beside pytest-cov with branch coverage raises
  `TestmonException` and records nothing.
- → DEC-8
