# Q&A record: test-setup-lanes

Secondary, never groomed. Shaped on 2026-12-19 by a planner subagent, one of nine for the
coding-contracts initiative. The subagent cannot ask the owner: the owner's decisions below come
from the shared brief (`coding-contracts-brief.md`, decisions of 2026-12-19, round 2 decisions 10
to 16); the planner's recommended answers were adopted by the lead for the owner, 2026-12-19
(brief, decision 15). No question is open.

Read at intake:

- the seed `seeds/handover.md`: WP 5 (*Hypothesis profiles*), WP 7 (*Characterisation tests*),
  gaps G5 and G7, their rows of the work-package table, *Where each check runs*, *Constraints every
  package keeps*;
- the shared brief: the nine EPICs, the owner's nine decisions, the economy rules, the file owners;
- `skills/project-setup/assets/templates/tests/conftest.py` (marker map, no Hypothesis profile);
- `skills/project-setup/assets/templates/root/Makefile.tmpl` (lanes `test`, `test-unit`,
  `test-feature`, `test-e2e`, `test-integration`, `test-fast`, `test-changed`, `profile-tests`,
  `coverage-report`; `CHECKS`);
- `skills/project-setup/assets/templates/root/pytest.ini`, `ruff.toml.tmpl`, `pyproject.toml.tmpl`;
- `skills/project-setup/assets/templates/test-queue/test-control.mk` and `test_lanes.py`;
- `skills/project-setup/references/testing-setup.md`, `modernizing-existing-projects.md`;
- `skills/project-setup/assets/templates/docs/modules/ROOT/pages/develop/testing.adoc`;
- `skills/cosmic-python/references/testing-checklist.md` (rule 10);
- `skills/epic-delivery/references/team-and-briefs.md` (*Adversarial tester*), `stage-loop.md`
  (narrow check, task gate);
- `skills/test-strategy/references/inventory.md` (CHK-5), `software.md`;
- `tests/test_project_setup_templates.py` (lane dry runs, the queue lane check) and
  `tests/fixtures/project-setup/lane-dry-runs.json`;
- `tools/repo_lint/lint.py` (`PROSE_BUDGET`, `_prose_size`), `skill-budget.yaml`;
- `openspec/specs/lean-project-templates/spec.md`, `openspec/specs/test-control/spec.md`.

## Findings at intake (facts, checked in the worktree)

- F-1 The seed's claim holds: `ruff.toml.tmpl` selects `TID251` and bans `os.getenv` and
  `os.environ`; its per-file ignores exempt only `**/config_resolver.py` (and, with
  `--ui-tool`, `tests/e2e/conftest.py`). `tests/conftest.py` is therefore banned from reading the
  environment.
- F-2 `tests/conftest.py` registers no Hypothesis profile; Hypothesis 6.170.15 is pinned in the
  `test` group of `pyproject.toml.tmpl`. Today every run uses Hypothesis's default: 100 random
  examples and a 200 ms deadline.
- F-3 Lanes select tests by marker; the marker is stamped by folder in
  `pytest_collection_modifyitems` (`_MARKER_BY_DIR`). `make test` runs `tests/` whole, with no
  `-m`. `test-fast` and `test-changed` select `unit or feature`. Under `--test-queue`,
  `test-control.mk` replaces `test-changed` with a testmon selection.
- F-4 `tests/test_project_setup_templates.py` records the dry run of every lane in
  `tests/fixtures/project-setup/lane-dry-runs.json`; a change to a lane's recipe changes that
  fixture. Under `--test-queue`, `tests/unit/test_lanes.py` holds every lane that runs `$(PYTEST)`
  to `--dist loadgroup` and `$(NOT_QUARANTINE)`.
- F-5 Prose budget (`make lint`, 24 576 bytes of body plus references): `project-setup` is at
  24 504 (72 bytes left), `cosmic-python` at 24 551 (25 left). `epic-delivery` is exempt.
- F-6 `testing-setup.md` says `test-fast` skips slow tests "(CI runs them)" and "`ci-quick` each
  push, `ci-full` on merge"; `ci.yaml.tmpl` and `ci-and-infra.md` say CI is a light lint and runs
  no tests. Rule 10 of the testing checklist says "CI runs them derandomised"; CI runs no test.
- F-7 A probe in a scratch project (`/tmp/tsl-probe`, Hypothesis 6.170.15, pytest 9.0.3), with the
  three profiles registered in `tests/conftest.py` and `dev` loaded there: a bare run gives 25
  examples; `--hypothesis-profile=gate` gives 100, the same 100 on two runs, also under `-n 2` and
  when one file is named; `--hypothesis-profile=tester` gives 1000; the flag overrides the
  conftest's default; two bare runs give different examples; an unregistered profile stops pytest
  with `InvalidArgument: Profile 'nope' is not registered`.
- F-8 No skill names "characterisation" today; the only behaviour pin in the modernisation path is
  "A repo without tests gets the smoke harness before step 6".

## Owner decisions that apply (shared brief, 2026-12-19)

## Q: Which recorded failure does this EPIC answer
- Asked because: failure-first (`AGENTS.md`).
- Answer: the seed's gap table is the recorded failure case; this EPIC cites G5 and G7 (brief,
  decision 7).
- → DEC-1

## Q: May the EPIC edit `test-strategy`
- Asked because: CHK-5 in `test-strategy/references/inventory.md` repeats "CI runs derandomised".
- Answer: no; only CHK-68 and the mutation gap row change in `test-strategy` (brief, decision 2).
  CHK-5 is not edited; "CI runs derandomised" stands as an accepted risk (brief, decision 12;
  `design.md` RISK-6).
- → DEC-8

## Q: May the EPIC add to a `SKILL.md` body
- Asked because: economy rule 1.
- Answer: not to `cosmic-python/SKILL.md` or `epic-delivery/SKILL.md`; new text goes to a
  reference file (brief, economy rule 1). This EPIC edits no `SKILL.md`.
- → DEC-7

## Answers adopted by the lead for the owner, 2026-12-19 (brief, decision 15)

## Q: How is a profile selected per lane
- Asked because: the seed passes `--hypothesis-profile=dev` in `test-fast` and `test-changed`;
  the builder's narrow check is a bare pytest on one file and gets no flag (F-3, F-7).
- Options: (a) the conftest loads `dev` by default, only `make test` passes `gate`, the tester
  passes `tester` (recommended); (b) the seed's form, a flag on `test-fast`, `test-changed` and
  `test`, and Hypothesis's random default elsewhere.
- Adopted: (a). The narrow check and every other lane then run 25 examples, and
  `test-control.mk` needs no edit.
- → DEC-3

## Q: Where is the characterisation pin run
- Asked because: the seed says "they run in the full gates until the EPIC closes" and names "a
  `characterisation` folder and lane".
- Options: (a) the folder's marker by path, a lane `make test-characterisation`, run by `make test`
  and left out of `test-fast` and `test-changed` (recommended); (b) the marker only, no lane;
  (c) a new entry in `CHECKS`.
- Adopted: (a). `make test` already runs `tests/` whole, so `CHECKS` stays as it is.
- → DEC-4

## Q: Where in the modernisation plan does the pin go
- Asked because: the seed says both "before the first slice that moves code" and "a modernisation
  EPIC's first task is the pin"; step 4 (Poetry to uv) can move resolved dependency versions.
- Options: (a) step 1, before every other step (recommended); (b) just before the first step that
  edits code (today's step 5, Ruff).
- Adopted: (a); the pin replaces the smoke-harness sentence (F-8). The owner fixes it as step 1;
  `strict-typing` numbers its step after it (brief, decision 16).
- → DEC-5

## Q: Do golden files need a snapshot library
- Asked because: a library (syrupy and the like) adds a pin and an update mode that rewrites the
  recorded output, which is the gaming case of G2.
- Options: (a) plain files compared with plain asserts, no new pin (recommended); (b) pin a
  snapshot library.
- Adopted: (a).
- → DEC-6

## Q: How does the EPIC stay within the prose budget
- Asked because: F-5; the seed asks `testing-setup.md` to describe the profiles and the lane.
- Options: (a) the profiles are explained in the conftest template's comment, the only prose
  additions are the pin step and rule 10's six words, offset by the stale CI clauses of F-6 and
  the smoke-harness sentence (recommended); (b) a budget exemption for `project-setup` in
  `skill-budget.yaml`; (c) move `project-setup` text to `assurance-profile` (EPIC 3).
- Answer (owner, brief, decisions 10 and 11): no exemption, so not (b); each skill's edits delete
  at least as many bytes as they add, and content goes to `assets/` or `scripts/` before prose.
  Applied: the profiles explained in the conftest; `project-setup` net -16 bytes (the *Lanes* bullet
  rewritten without its stale CI clauses, the smoke sentence deleted), `cosmic-python` net -1
  (`design.md` D-4, D-5).
- → DEC-7

## Q: How is the change proven
- Asked because: the seed's constraint asks a replayable scenario per skill change; `AGENTS.md`
  asks a Gherkin scenario for a behavioural agent change; scenarios cost a model run and run
  locally only.
- Options: (a) pytest probes in `tests/test_project_setup_templates.py` that scaffold a repository
  and run the scaffold's own `conftest.py` and lanes, no scenario run, no `.feature` (recommended);
  (b) add a scenario under `tests/scenarios/`.
- Answer (owner, brief, decision 13): (a), pytest checks only. The change is to templates and one clause of a brief; no agent decides anything
  new.
- → DEC-10

## Test-scenario interview (drafted from the seed's *Done when*)

What the EPIC must prove:

1. `make test` twice on unchanged code runs the same examples (seed, WP 5).
2. `make test-fast` runs 25 examples per property (seed, WP 5); a bare pytest run does too.
3. The tester's run with `--hypothesis-profile=tester` runs 1000.
4. A test under `tests/characterisation/` is selected by `make test` and
   `make test-characterisation`, and by neither `test-fast` nor `test-changed`.
5. Every other lane's dry run is unchanged (the recorded fixture).
6. The modernisation reference puts the pin first and says what happens to each golden file at the
   close (seed, WP 7: "the close lists each golden file as converted or deleted").

Edge cases: a profile name the conftest does not register; a property with its own `@settings`;
the queue profile's lane check over the new lane; a scaffold without Hypothesis installed.

## Invariant interview (drafted; adopted with the answers above)

- The gate lane gives the same examples on every run of unchanged code and dependencies. Holds:
  two `make test` runs, same 100 examples. Breaks: a lane without `derandomize`.
- Each lane runs the profile the table names: `gate` in `make test`, `dev` everywhere else unless a
  flag says otherwise. Holds: `make -n test-fast` carries no profile flag and runs 25. Breaks: a
  second lane gains `--hypothesis-profile=gate` and slows the loop.
- A test's marker follows its folder, so a characterisation test is never in the fast lanes.
  Holds: `tests/characterisation/test_cli.py` gets `characterisation` only. Breaks: it gets `unit`.

## Risk interview (drafted; adopted with the answers above)

- RISK-1 The prose budget of `project-setup` and `cosmic-python`: likely, blocks `make lint`;
  mitigated by net-zero edits (decision 10).
- RISK-2 Shared files edited by other EPICs (Makefile, modernisation reference, checklist, tester
  brief): likely, a rebase; accept, the second to land rebases.
- RISK-3 A Hypothesis upgrade changes the derandomised examples: certain over time, harmless; accept.
- RISK-4 Golden files rewritten to make a slice pass: possible, hides a behaviour change; mitigated
  by the integrity guard of `integrity-guard` later, by review now.
