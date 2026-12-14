# test-control.mk: the test-queue profile (written by `scaffold.sh --test-queue`; the Makefile includes it).
#
# What it does
#   - Heavy lanes go through the machine's test queue (package rdf-persistence-test-control, pinned in
#     pyproject.toml [tool.uv.sources]): a lane waits for its turn, then runs. `-n @workers` is replaced
#     by the runner once it holds the lock; PYTEST_N=<n> fixes the worker count.
#   - Under CI (the CI variable is set) nothing queues: plain `uv run pytest`, `-n auto`.
#   - test-seed records which tests cover which code (testmon) once; test-changed then runs only the
#     tests the change reaches. .testmondata* is git-ignored.
#   - Every parallel lane distributes with `--dist loadgroup` (PARALLEL below) and leaves quarantined
#     tests out; tests/unit/test_lanes.py checks both.
# No queue code lives in the skill: the package holds it. To drop the profile, delete this file and the
# two pins; the Makefile then runs plain serial pytest.

TEST_CONTROL = 1

ifdef CI
PYTEST   = uv run pytest
SEED_RUN = uv run
WORKERS  = $(or $(PYTEST_N),auto)
else
PYTEST   = uv run python -m rdf_persistence_test_control.run_queue -- pytest
SEED_RUN = uv run python -m rdf_persistence_test_control.run_queue --
WORKERS  = $(or $(PYTEST_N),@workers)
endif
PARALLEL = -n $(WORKERS) --dist loadgroup
EMPTY    :=
NOT_QUARANTINE = $(EMPTY) and not quarantine
# An `or` selection is parenthesised before the suffix: `a and not quarantine or b` leaks b's quarantine.
UNIT_OR_FEATURE = (unit or feature)$(NOT_QUARANTINE)

.PHONY: test-seed test-changed

test-seed: ## Record which tests cover which code (testmon), so test-changed can select
	@ $(SEED_RUN) pytest $(TEST_PATH) --testmon -m "$(UNIT_OR_FEATURE)"

test-changed: ## Developer lane: only the tests the change reaches (testmon); run test-seed first
	@ $(PYTEST) $(TEST_PATH) $(PARALLEL) --testmon --testmon-forceselect -m "$(UNIT_OR_FEATURE)"
