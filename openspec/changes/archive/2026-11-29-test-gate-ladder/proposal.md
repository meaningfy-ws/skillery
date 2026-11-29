<!-- Parents: meaningfy-ws/skillery#365 and #364 (inputs/seeds/), sub-issues of #360; specs
     test-strategy (One discipline, stated once; A check runs only when its result is uncertain)
     and lean-project-templates (Polling is denied and gates have one owner). Q&A: inputs/qa.md. -->

# EPIC: The gate ladder, and test sessions that do not collide

**Golden-thread parents:** `test-strategy`: *One discipline, stated once* and *A check runs only
when its result is uncertain*. `lean-project-templates`: *Polling is denied and gates have one
owner*. Issues #365 and #364, both under #360.

## Appetite

**SMALL.** One capability is touched in a few places: how test runs are set up and who runs which.
The existing structure is reused as it is:
- one section in `test-strategy/references/software.md` and one pointer in its `SKILL.md`;
- one bullet rewritten and four added in `project-setup/references/testing-setup.md`, trimmed to
  fit its budget;
- one citation in `epic-delivery`;
- one small pytest test.

One stage, one PR.

## Why

Every Meaningfy repository that runs agent teams on a shared machine needs the same answer: which
gate each role runs, and which runs take the machine's test queue. Skillery does not give it, so
rdf-persistence (`AGENTS.md:72-86`) and mwb2 each restate a gate table of their own. And
`testing-setup.md` gives advice that breaks under parallel runs:
- "testcontainers in a module-scoped fixture": with xdist, every worker starts a stack, and fixed
  ports or a shared compose project collide between runs and between repositories;
- it says nothing about testmon's two traps, so a seed run either selects nothing (`-m` without
  `--testmon-forceselect`) or records nothing (under branch coverage).

#363's template needs both pieces of method before it can be written.

## Solution outline

1. **The gate ladder, stated once,** in `test-strategy` `references/software.md`. Four rungs, each
   with its owner, moment, scope and queue:
   - the narrow check;
   - the task gate;
   - the seed;
   - the full gates.

   Heavy lanes queue where the project has the queue (`rdf_persistence.testkit.run_queue`, one lock
   per user). Narrow runs, the task gate's selection and CI do not queue. The ladder cites *When a
   check runs* and does not restate it.
2. **The seed rung carries testmon 2.4.0's two traps:**
   - with `-m` (or `-k`), testmon turns selection off unless `--testmon-forceselect` is set;
   - beside pytest-cov with branch coverage it raises `TestmonException` and records nothing, so
     the seed runs without coverage, as its own run.
3. **`testing-setup.md` keeps parallel sessions apart:**
   - The datastore bullet: a session-scoped fixture, one `COMPOSE_PROJECT_NAME=<prefix>-<uuid>` per
     session, and a free host port passed to the compose file through a variable.
   - The container plugin is loaded only by the container folders' conftests (from
     `pytest_configure`, because pytest allows `pytest_plugins` only in the rootdir conftest), so
     the unit lanes run without testcontainers.
   - It gains three lane conventions: `slow` and `quarantine` are set by hand, coverage flags live
     only in the Makefile, and tests that share state use `--dist loadgroup` with `xdist_group`.
4. **`epic-delivery` cites the rungs** in `stage-loop.md` step 2 and adds no new rule.

Success: every row of rdf-persistence's gate table, and its container fixtures, can be derived from
the new skill text with nothing missing or contradicting. `project-setup` stays within 24 KB.

## Key decisions

- **DEC-1**: The ladder lives in `test-strategy` `references/software.md` as one section. *When a
  check runs* in `SKILL.md` gets one pointer sentence. Rejected: a `SKILL.md` section, because the
  body is already over its 6 KB target.
- **DEC-2**: `epic-delivery` gets a citation of the rungs in `stage-loop.md` step 2 and nothing more.
  The CHK-20 and CHK-21 rows and the ledger are unchanged. Rejected: rewording step 2 around the
  rungs, which would restate them.
- **DEC-3**: The testmon facts live on the ladder's seed rung in `test-strategy`, not in
  `testing-setup.md`, because `project-setup` has 6 bytes of headroom. Rejected: an over-budget
  exception for `project-setup`.
- **DEC-4**: The lane conventions live in `testing-setup.md`, beside the markers and timeouts it
  already holds. Rejected: `test-strategy`, as #365 proposed, which would split the pytest setup
  across two owners.
- **DEC-5**: `project-setup`'s additions are paid for by trimming its own prose. Each cut removes a
  repetition or a wording, never a rule, and the skill stays at or under 24,576 bytes. Rejected: an
  `over_budget` exception.
- **DEC-6**: The proof:
  - the spec scenarios of this change;
  - a paper replay (`evidence/replay.md`) of rdf-persistence's gate table and container fixtures;
  - one new pytest test that guards the single homes;
  - `make validate` green.
- **DEC-7**: The ladder names the queue mechanism, `rdf_persistence.testkit.run_queue` with one lock
  per user at `$XDG_CACHE_HOME/meaningfy/pytest.lock` (#362), and says "where the project has the
  queue". The Makefile wiring is #363's.
- **DEC-8**: The coverage fact uses the spike's precise wording: testmon 2.4.0 beside pytest-cov with
  branch coverage raises `TestmonException` and records nothing. Rejected: the issue's looser "records
  nothing under coverage".

## Rabbit-holes

- **The template.** The Makefile lanes, `test-seed`, `tests/queue.py` and the `AGENTS.md.tmpl` gate
  table are #363's. This EPIC writes the method #363 cites. Order: this EPIC, then #363, then #366.
- **The seed step in the stage loop.** The ladder says the lead seeds at stage start. Writing that
  step into `epic-delivery` is #366's (it waits for #363's `test-seed`).
- **Restating the principle.** The ladder says which rung runs what. When a run is skipped is
  *When a check runs*', cited.
- **Trimming `project-setup`.** The cut is wording, not rules. The checker lists every removed
  sentence and where its rule still lives.

## No-gos

- No template, Makefile or `scaffold.sh` change (#363).
- No builder guards or seed step in `epic-delivery` (#366), and no hook (#367).
- No #389 work, and no memory-release plugin text (#360 item 5).
- No new matrix row or `CHK-` id; CHK-20 and CHK-21 stay.
- No `test-strategy` or `project-setup` description change, so no trigger probes are owed.
- No copy of rdf-persistence's file:line references into skill text.
- No `over_budget` exception for `project-setup`.

---

## What Changes

- `skills/test-strategy/references/software.md`: a new section, *The gate ladder*.
- `skills/test-strategy/SKILL.md`: one pointer sentence in *When a check runs*.
- `skills/project-setup/references/testing-setup.md`: the datastore bullet is corrected, the
  container-plugin bullet and the three lane conventions are added, and prose is trimmed to fit.
  Other `project-setup` files may be trimmed too.
- `skills/epic-delivery/references/stage-loop.md`: one citation in step 2.
- `tests/test_test_strategy.py`: one test that the testmon facts and the compose-project rule each
  have one home.
- `CHANGELOG.md`: one `[Unreleased]` line.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

- `test-strategy`: the gate ladder and the seed's testmon facts.
- `lean-project-templates`: the testing reference keeps parallel test sessions apart.

## Impact

Skill text in three skills and one test file. There is no code or tooling change and no dependency.
#363 is unblocked.
