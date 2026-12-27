.PHONY: build-docs install validate validate-quiet lint test mods validate-spine prototype-static prototype-e2e fix-spec-links bundles skill-inventory roadmap branches worktree-setup artefact-overview check-records page-read records-rdf check-specs specs-project platform-roundtrip check-own-code format

install:
	python3 -m venv .venv && . .venv/bin/activate && pip install -q -r requirements-dev.txt -r requirements-quality.txt
	npm ci --no-audit --no-fund
	npm ci --no-audit --no-fund --prefix docs

# validate = the guardrail (CLI report) + the test suite (incl. negative tests) + the strict docs build
# + the architecture records + the projected use-case specs
validate: lint check-own-code test mods build-docs check-records check-specs

# The architecture records in architecture/, checked by the scaffold's own scripts where they are
# (no copy, no QUALITY_VERSION). check-records also checks that the architecture page was read;
# page-read records that reading, a listed person's act, so neither validate nor CI runs it.
ARCH_SCRIPTS = skills/project-setup/assets/templates/quality
ARCH_SCHEMA = quality/architecture-records/records.yaml
PAGE_READ_BACK = openspec/architecture-read-back.txt
RECORDS_BASE ?= https://example.org/skillery/architecture/

check-records:
	. .venv/bin/activate && python $(ARCH_SCRIPTS)/check_records.py architecture $(ARCH_SCHEMA) openspec/changes
	. .venv/bin/activate && python $(ARCH_SCRIPTS)/check_page.py architecture $(PAGE_READ_BACK)

# page-read READER="<name on architecture/readers.txt>"
page-read:
	. .venv/bin/activate && python $(ARCH_SCRIPTS)/check_page.py architecture $(PAGE_READ_BACK) --record "$(READER)"

records-rdf: check-records
	@mkdir -p build
	. .venv/bin/activate && python $(ARCH_SCRIPTS)/render_records.py architecture $(ARCH_SCHEMA) $(RECORDS_BASE) build/architecture.ttl

# specs-project = write openspec/specs/ from architecture/use-cases/; a spec no use case names stays
specs-project:
	. .venv/bin/activate && python $(ARCH_SCRIPTS)/project_specs.py architecture openspec

check-specs:
	. .venv/bin/activate && python $(ARCH_SCRIPTS)/project_specs.py architecture openspec --check

# build-docs = the documentation site of the working tree in .gates/site/; a warning, such as a broken
# xref, fails it (a broken anchor does not). Antora refuses a linked worktree, so it builds a throwaway
# repository holding the files git sees here. Publishing is the release workflow's
# (docs/modules/ROOT/pages/development/releasing.adoc).
build-docs:
	@mkdir -p .gates
	@# never --quiet: it silences the warnings that must be read in the log
	tmp=$$(mktemp -d) && trap 'rm -rf "$$tmp"' EXIT \
		&& git ls-files -z -co --exclude-standard | tar --null --ignore-failed-read -T - -cf - 2>/dev/null | tar -xf - -C "$$tmp" \
		&& unset GIT_DIR GIT_WORK_TREE GIT_INDEX_FILE \
		&& git -C "$$tmp" init -q && git -C "$$tmp" add -A \
		&& git -C "$$tmp" -c user.name=build -c user.email=build@localhost -c commit.gpgsign=false \
			-c core.hooksPath=/dev/null commit -qm build \
		&& ln -sfn "$(CURDIR)/docs/node_modules" "$$tmp/docs/node_modules" \
		&& { (cd "$$tmp" && docs/node_modules/.bin/antora --log-failure-level=warn --clean \
			--to-dir "$(CURDIR)/.gates/site" docs/antora-playbook.local.yml) > .gates/build-docs.log 2>&1 \
			|| { cat .gates/build-docs.log; exit 1; }; }

# validate-quiet = validate through the quiet gate: the full log goes to .gates/validate.log,
# the terminal gets the verdict only.
validate-quiet:
	skills/epic-delivery/scripts/quiet-gate.sh .gates/validate.log make validate

lint:
	@mkdir -p .gates
	. .venv/bin/activate && python -m tools.repo_lint --json .gates/lint.json

# check-own-code = our own Python held to the scaffold's Ruff settings (ruff.toml), with the shipped
# commands of `lint` and `check-integrity`; mypy type-checks tools/ (mypy.ini); the guard compares the
# settings files with origin/develop.
OWN_CODE = tools skills tests

check-own-code:
	. .venv/bin/activate && ruff check $(OWN_CODE)
	. .venv/bin/activate && { ruff format --check $(OWN_CODE) || { echo "unformatted files: run make format"; exit 1; }; }
	. .venv/bin/activate && mypy
	. .venv/bin/activate && python $(ARCH_SCRIPTS)/check_test_integrity.py --settings origin/develop

format:
	. .venv/bin/activate && ruff format $(OWN_CODE)

# fix-spec-links = auto-correct relative-link depth in openspec/specs after an
# `openspec archive` (the archive copies a delta's links verbatim). Run it right
# after archiving; `lint` (broken_links) is the safety net if you forget.
fix-spec-links:
	. .venv/bin/activate && python -m tools.repo_lint --fix

# bundles = render everything derived from bundles.yaml (+ agent frontmatter + VERSION):
# .claude-plugin/marketplace.json, the bundles/ copy tree (+ openspec/schemas/meaningfy)
# and package.json version. Run after a membership, agent-frontmatter or VERSION change; the
# gate (bundle_gates) runs inside `lint`.
bundles:
	. .venv/bin/activate && python -m tools.bundle_gen generate

test:
	. .venv/bin/activate && python -m pytest tests/ -q -n auto

# prototype-static / prototype-e2e = the gates of the product-discovery template: need Node 22, so
# their files are not test_*.py and `test` does not collect them (CI: jobs validate, prototype-e2e).
prototype-static:
	. .venv/bin/activate && python -m pytest tests/prototype/static_gates.py -q

prototype-e2e:
	. .venv/bin/activate && python -m pytest tests/prototype/browser_gate.py -q

# platform-roundtrip = capture, load into an empty instance and compare, per platform, on disposable
# containers. Needs Docker and PLATFORM_SECRET (any throwaway value); run by hand before a stage PR that
# touches an adapter, no CI lane. The instances are removed after the run, also a failed one.
PLATFORM_COMPOSE = docker compose -f tests/platform/compose.yaml

platform-roundtrip:
	$(PLATFORM_COMPOSE) down -v
	$(PLATFORM_COMPOSE) up -d --wait && . .venv/bin/activate && PLATFORM_COMPOSE="$(PLATFORM_COMPOSE)" python tests/platform/roundtrip.py; status=$$?; $(PLATFORM_COMPOSE) down -v; exit $$status

# mods = the mods' tests, in lib/ and beside it, under Node and their type check (navigator DD-24)
mods:
	node --test --experimental-strip-types 'mods/*/lib/*.test.ts' 'mods/*/*.test.ts'
	node --test 'mods/*/*.test.mjs'
	for m in mods/*/; do if [ -f $$m/tsconfig.json ]; then sh tools/mod_types.sh $${m%/} || exit 1; fi; done

# skill-inventory = regenerate the catalogue map architecture/modules/architecture/pages/catalogue-map.adoc (skills and agents by
# bundle and by facet, bundle requirements, relations), derived from each SKILL.md, each agent,
# bundles.yaml and facets.yaml. Freshness enforced by tests/test_skill_inventory.py (`make test`).
skill-inventory:
	. .venv/bin/activate && python -m tools.skill_inventory

# roadmap = regenerate docs/development/roadmap.html from openspec/roadmap.yaml and
# the change folders; exits 1 and writes nothing on a source error. Freshness of the page is
# enforced by tests/test_roadmap.py and tests/test_roadmap_page.py.
roadmap:
	. .venv/bin/activate && python -m tools.roadmap

# artefact-overview = regenerate docs/modules/ROOT/pages/development/architecture-artefacts.adoc from the scaffold's
# registry of artefacts; exits 1 and writes nothing on a registry problem. Freshness enforced by
# tests/test_artefact_overview.py.
artefact-overview:
	. .venv/bin/activate && python -m tools.artefact_overview

# branches = the branch and worktree census: reports duplicate, prefix, archived, orphan, unpushed,
# dirty and merged strays; changes nothing, exits 0 (owner: meaningfy-git-workflow).
branches:
	python3 skills/meaningfy-git-workflow/scripts/census.py

# worktree-setup = make this worktree able to run the gates: links .venv and node_modules from the
# main checkout and installs the roadmap merge driver and hooks; idempotent, never over a foreign
# hook (owner: meaningfy-git-workflow; Orca's repo setup hook).
worktree-setup:
	sh skills/meaningfy-git-workflow/scripts/worktree-setup.sh

# validate-spine = the structural gate on the OpenSpec spine (needs node + npx).
# Kept separate from `validate` so the Python guardrail runs without a node
# toolchain. The clarity gate (semantic, on the PLAN) is run by a human/agent,
# not here. Pinned version lives in openspec/openspec-version.txt.
validate-spine:
	@v=$$(cat openspec/openspec-version.txt); \
	npx --yes @fission-ai/openspec@$$v schema validate meaningfy && \
	npx --yes @fission-ai/openspec@$$v validate --all --strict
