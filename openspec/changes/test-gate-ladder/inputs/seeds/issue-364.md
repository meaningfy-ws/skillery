<!-- Secondary input, verbatim from meaningfy-ws/skillery#364 (2026-11-29). Never groomed. -->

# [request] project-setup: testing-setup.md — per-session compose project and the testmon traps

Part of #360.

### Kind
A fix to the wording of `project-setup/references/testing-setup.md`.

### The failure case
- The reference says *"testcontainers in a module-scoped fixture"*. Under xdist, every worker starts its own stack, and fixed ports or a shared compose project collide between parallel runs and between repositories. rdf-persistence (`testkit/containers/fixtures.py:86-114`) uses session-scoped fixtures, one `COMPOSE_PROJECT_NAME=<prefix>-<uuid>` per session, and a free host port passed to the compose file through a variable.
- It also does not mention testmon's trap: **testmon turns selection off under `-m` unless `--testmon-forceselect` is set**. Also absent: testmon records nothing under coverage, so the seed runs without `--cov`.

### Fix
- Correct the datastore bullet to say this.
- Add: load the container plugin only from the conftests of the container folders, so the unit lanes run without testcontainers.
- Add the two testmon facts.

### Depends on
Nothing; this can ship now.

