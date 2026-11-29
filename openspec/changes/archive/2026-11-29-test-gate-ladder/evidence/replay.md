# Replay: rdf-persistence through the merged skill text (task 1.5, DEC-6)

A paper replay on 4a1ca6c, read-only against rdf-persistence as it is now (RISK-4): its `AGENTS.md:72-86`, `fixtures.py:86-114`, `Makefile:52-75` and `run_queue.py` against *The gate ladder* (`test-strategy` `references/software.md:53-67`) and `project-setup` `references/testing-setup.md:20-30`.

| rdf-persistence item | Maps to | Verdict (match / gap) |
|---|---|---|
| Gate row "Narrow checks" (edited test file, `make lint`) | Narrow-check rung: edited test file by name, and lint; no queue | match |
| Gate row "Task gate" (`make test-changed check-quality`) | Task-gate rung: selected tests plus the non-test checks. `tests/changed.py` does not queue; the `test-fast` fallback (exit 75) does, as the rung says | match |
| Gate row "Test seed" (`make test-seed`, the lead) | Seed rung: lead, stage start, fast lane with slow tests, no coverage, queued (`SEED_RUN` through `run_queue`) | match |
| Gate row "Full gates" (`make check-all`; `make test-containers` when adapters changed) | Full-gates rung, "every lane"; both commands run through the queue (`$(PYTEST)`). `check-all` itself leaves containers and perf out, which the project's second command covers | match |
| Gate row "Docs gate" (`make check-docs`) | No rung: `epic-delivery`'s ledger | match |
| Gate row "GitNexus" (`make reindex`, impact) | No rung: `epic-delivery`'s ledger | match |
| `Makefile:63-66`, `run_queue.py` (lock at `$XDG_CACHE_HOME/meaningfy/pytest.lock`, `TEST_QUEUE=off`, `ifdef CI` runs plain pytest) | Queue line: named module, one lock per user (the path is under the user's cache), narrow runs and CI do not queue | match (the module's docstring says "machine-wide"; same file, so no contradiction) |
| `Makefile:290` seed: `--testmon --testmon-forceselect`, `-m`, no `--cov`, `-p no:randomly` | Seed facts: `-m` needs `--testmon-forceselect`; no coverage, own run | match |
| `pytest.ini:8-10`: no `--cov` in `addopts` | Lane conventions: `--cov` only in Makefile recipes | match |
| `Makefile:68-69` `--dist loadgroup`, `NOT_QUARANTINE` | Lane conventions: `loadgroup` on every parallel lane; `quarantine` is a marker | match |
| `tests/conftest.py:20` `slow` "not stamped by path" | Lane conventions: `slow` and `quarantine` set per test | match |
| `fixtures.py:92-96` `rp-test-<uuid8>` as `COMPOSE_PROJECT_NAME`, session scope | Datastores: one `COMPOSE_PROJECT_NAME=<prefix>-<uuid>` per session | match |
| `fixtures.py:86-89, 105-107` free port into compose through `RP_*_PORT` | Datastores: a free host port through a variable | match |
| `fixtures.py:99-114` `DockerCompose` context, environment restored | Datastores: torn down at session end | match |
| `fixtures.py:152-175` session-scoped `fuseki`, `redis`, `garage`, `zitadel` | Datastores: session-scoped testcontainers fixtures | match |
| `tests/conftest.py:62-77` and four folder conftests calling `load_container_plugin` from `pytest_configure`; `UNIT_LANE` and `GENERATOR_E2E` ignore those folders | Container plugin bullet, whole | match |
| "Flushed per test" and "marked by path" for datastores | Done in tests' own fixtures and `_containers_for_markers`, not in lines 86-114; the bullet is a rule the project follows elsewhere | match |

Verdict: every row and the fixture map derive from the merged text, with no gap and no contradiction. The outcome equals the worked example in `design.md`.
