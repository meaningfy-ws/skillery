<!-- PLAN (design half), derived 2026-11-14 from proposal.md (DEC-1..DEC-15, frozen). Type:
     Implementation. Attacked the same day by a fresh subagent (F-1..F-22, folded in, see § Attack
     record); the developer's answers of round 8 (inputs/qa.md) are folded in. Written against EPIC
     A's design.md while A is being delivered: every point that must be re-checked against A's real
     matrix is marked [A] and listed in D-12. Revised 2026-11-15 by owner decision (D-35): the
     weekly mutation runs are dropped; the texts they had are corrected in place or marked
     dropped, and no id is renumbered. Re-shaped 2026-12-03 by owner decision (proposal DEC-16,
     DEC-17; inputs/reshape-2026-12-03.md): stages 2 and 3 re-derived in D-49 to D-60, attacked
     (§ Attack record, AT-1 to AT-12), RISK-12 to RISK-16 and new error-matrix rows added; earlier
     texts they override carry a pointer and are not rewritten. The owner's answers to Q-25 to
     Q-27 and the new order are D-61 and D-62. -->

> Derives from: EPIC `harden-checks-and-tests` ([`proposal.md`](proposal.md)), DEC-1..DEC-15; parent
> EPIC A [`test-strategy`](../archive/2026-11-14-test-strategy/proposal.md) and its PLAN
> ([`design.md`](../archive/2026-11-14-test-strategy/design.md)). A was delivered and archived on
> 2026-11-14, after this PLAN was gated; the re-check of D-12 against A as merged is task 1.1.

## Context

What exists today, checked on `develop` at 6a54619:

| Area | Today | Where |
|---|---|---|
| Ruff selection | `E F I B UP SIM C90 N RUF100`, `E501` ignored, pin `ruff==0.15.11` | [`ruff.toml.tmpl`](../../../skills/project-setup/assets/templates/root/ruff.toml.tmpl), [`pyproject.toml.tmpl`](../../../skills/project-setup/assets/templates/root/pyproject.toml.tmpl) |
| Catalogue | 6 principles, 7 best practices, 13 anti-patterns, no checker column | [`principles-and-anti-patterns.md`](../../../skills/cosmic-python/references/principles-and-anti-patterns.md) |
| Clean-code and SOLID rules | 5 + 5 bullets without ids | [`cosmic-python/SKILL.md` § Core principles](../../../skills/cosmic-python/SKILL.md#core-principles-from-meaningfy-engineering) |
| Testing checklist | 16 numbered items; Hypothesis is item 10 | [`testing-checklist.md`](../../../skills/cosmic-python/references/testing-checklist.md) |
| Tester | A brief for `implementer`, names targets and no method; runs at LARGE and above | [`team-and-briefs.md` § Adversarial tester](../../../skills/epic-delivery/references/team-and-briefs.md#adversarial-tester), [`epic-delivery.workflow.json`](../../../skills/epic-delivery/assets/workflows/epic-delivery.workflow.json) (`reviews.<appetite>.tester`) |
| Import contracts | A `layers` contract with full module names, no `exhaustive`; grooming is prose | [`dot-importlinter.tmpl`](../../../skills/project-setup/assets/templates/root/dot-importlinter.tmpl), [`architecture-guardrails.md` § grooming](../../../skills/project-setup/references/architecture-guardrails.md#keeping-the-contracts-living-grooming) |
| Scaffold | [`scaffold.sh`](../../../skills/project-setup/scripts/scaffold.sh) renders a fixed list of templates by name (lines 272–283, 412–431) and creates `<pkg>/commons/` and `<pkg>/__main__.py` (lines 297–306, 345); the Makefile is rendered for all three archetypes | — |
| Project CI | Calls `make lint`, `typecheck`, `check-architecture`, `test`, `clean-code` one by one, never `check-quality` | [`ci.yaml.tmpl`](../../../skills/project-setup/assets/templates/ci/ci.yaml.tmpl) (lines 105–118) |
| Top-level folders | `TOP_LEVEL_FOLDERS` has no `quality` | [`tools/repo_lint/lint.py`](../../../tools/repo_lint/lint.py) (line 462) |
| Artifact types | Five | [`governance.md`](../../../docs/development/governance.md#the-five-artifact-types), [`AGENTS.md`](../../../AGENTS.md) (line 11), [`CLAUDE.md`](../../../CLAUDE.md) (line 4) |
| External tools | Each has an entry in [`dependencies.yaml`](../../../dependencies.yaml), local-only engines included (clingo) | live spec `external-dependency-register` |
| Mutation testing, Semgrep, ls-lint, checkmake, Schemathesis | Nowhere in the catalogue | — |
| Releases | The `releases` branch holds the whole released tree, so a new top-level folder ships at every tag `vX.Y.Z`; the repository is public | [`releases.yml`](../../../.github/workflows/releases.yml) |
| skillery CI | Installs only `pyyaml` and `pytest`; `plugin-eval.yml` installs `requirements-dev.txt` | [`validate.yml`](../../../.github/workflows/validate.yml) |

The navigator accepts any string or `null` in `reviews.<appetite>.tester`
(`mods/navigator/lib/workflow.ts`, line 191) and no navigator test pins the MEDIUM value, so the
tester's new range needs no mod change.

### Files this plan names by short name

| Short name | File |
|---|---|
| `Makefile.tmpl`, `dot-gitignore`, `dot-pre-commit-config.yaml` | [`Makefile.tmpl`](../../../skills/project-setup/assets/templates/root/Makefile.tmpl), [`dot-gitignore`](../../../skills/project-setup/assets/templates/root/dot-gitignore), [`dot-pre-commit-config.yaml`](../../../skills/project-setup/assets/templates/root/dot-pre-commit-config.yaml) |
| `config-files.md` | [`project-setup/references/config-files.md`](../../../skills/project-setup/references/config-files.md) (§ `ruff.toml` and the template table, both folded into the templates by `lean-skills` stage 3) |
| `decisions.md` | [`project-setup/SKILL.md`](../../../skills/project-setup/SKILL.md) (rows D2, D4, D12 of *Decisions*; `decisions.md` was folded in by `lean-skills` stage 3) |
| `ci-and-infra.md` | [`project-setup/references/ci-and-infra.md`](../../../skills/project-setup/references/ci-and-infra.md) |
| `layout.md`, `checklists.md` | [`project-setup/SKILL.md`](../../../skills/project-setup/SKILL.md) (*Before you hand over*; both files were cut by `lean-skills` stage 3, the tree is `scripts/scaffold.sh`'s) |
| `modernizing-existing-projects.md` | [`project-setup/references/modernizing-existing-projects.md`](../../../skills/project-setup/references/modernizing-existing-projects.md) |
| `stage-loop.md` | [`epic-delivery/references/stage-loop.md`](../../../skills/epic-delivery/references/stage-loop.md) (the check ledger, line 136; *revised 2026-11-16 (D-46):* line 110, the tester's row line 125) |
| `example-testing-patterns.md` | `cosmic-python/references/example-testing-patterns.md` (no longer edited, D-32; deleted by `lean-skills` stage 2) |
| The L3 lens | [`meaningfy-code-review/SKILL.md`](../../../skills/meaningfy-code-review/SKILL.md) (the lens table, line 74; *revised 2026-11-16 (D-46):* line 75) |
| `working-with-agents.md` | [`docs/practice/ai-coding/working-with-agents.md`](../../../docs/practice/ai-coding/working-with-agents.md) (line 44) |
| The reviewer's scenarios | [`tests/features/agents/code-reviewer.feature`](../../../tests/features/agents/code-reviewer.feature) |
| `CONTRIBUTING.md`, `dependencies.yaml` | [`CONTRIBUTING.md`](../../../CONTRIBUTING.md), [`dependencies.yaml`](../../../dependencies.yaml) |
| `tests/test_quality.py`, `requirements-quality.txt`, `docs/development/quality.md`, everything under `quality/` and `skills/project-setup/assets/templates/quality/` | New files of this change |

### Issue #215: what Ruff really flags

Probed on 2026-11-14 with Ruff 0.17.5 on the fixtures in
[`inputs/ruff-probe/`](inputs/ruff-probe/) (`uvx ruff check --config inputs/ruff-probe/ruff.toml`).
`good.py` stays silent under every code below.

| Case | Code | Flags | Does not flag |
|---|---|---|---|
| HTTP call without a timeout | `S113` | `requests.get(url)`; `requests.post(url, timeout=None)`; `httpx.get(url, timeout=None)` | `requests.Session().get(url)`; `httpx.get(url)`, `httpx.Client().get(url)`, `httpx.AsyncClient().get(url)` (httpx has a 5 s default, so only the `Session` case is a real gap: accepted, D-2) |
| Naive `datetime` | `DTZ001`, `DTZ003`, `DTZ005`, `DTZ006`, `DTZ007`, `DTZ011` (select the family `DTZ`) | constructor, `utcnow()`, `now()`, `fromtimestamp()`, `strptime()` without `%z`, `date.today()` | — |
| Bare `except` | `E722` (already selected through `E`) | `except:` | `except Exception:` |
| Blind `except` | `BLE001` | `except Exception:`, `except BaseException:` | — |
| Env read outside config | `TID251` with `banned-api` for `os.getenv`, `os.environ` | both forms | — |
| Magic value in a comparison | `PLR2004` with `allow-magic-value-types = ["bytes"]` | `kind == "resource"`, `n > 42` | string dict keys, `hasattr(o, "name")` |
| `assert a and b` | `PT018` | composite assertion | — |
| Too many arguments | `PLR0913` | 7 arguments (limit 5) | — |
| SPARQL built from strings | none: `S608` flags only SQL with `FROM` | — | f-string and `+` SPARQL: needs Semgrep (DEC-3) |
| Deep nesting | none in stable: `PLR1702` is preview-only | — | review only |

### Tool facts the plan relies on

Verified on 2026-11-14 by running each tool (Semgrep 1.185.0, ls-lint 2.3.2, checkmake 0.3.2,
Hypothesis 6.170.15, Schemathesis 4.33.4, import-linter 2.16), the second time on a
project scaffolded by `scaffold.sh`:

| Tool | Fact | Consequence |
|---|---|---|
| Semgrep | `semgrep scan --test <dir>` runs `x.yaml` against `x.py` beside it; a rule without a fixture exits 0 | Our own test checks fixture presence (D-8) |
| Semgrep | `--error` exits 1 on any finding, whatever the severity | Report-only rules live in their own folder and run without `--error` (D-3) |
| Semgrep | `# nosemgrep: id -- reason` suppresses; a reason cannot be required; a bare `# nosemgrep` also suppresses a rule that looks for it | The reason rule runs in its own pass with `--disable-nosem` (D-6) |
| Semgrep | Local rules need no login and no network with `--metrics=off` | Offline runs work after the fetch |
| Semgrep | Registry rules cannot be pinned; `semgrep/semgrep-rules` has no tags | External sources are pinned by commit id (D-7) |
| Semgrep | A rule with `paths: include:` does not match its fixture unless the fixture path matches too | A path-scoped rule also includes its own fixture file name |
| ls-lint | A negated regex on `.py` bans file names; rules joined with a pipe are alternatives, so "snake case and not banned" cannot be one rule; `exists` counts by extension, not by file name; `.dir: snake_case` fails on `.github`, `.claude` and kebab-case OpenSpec change folders | ls-lint bans names only; required files are `test -f` lines; snake case stays with Ruff `N999` (D-5) |
| checkmake | `[minphony] required = a,b` fails on a missing or non-phony target (undocumented key, works in 0.3.2); the only built-in finding on `Makefile.tmpl` is `maxbodylength` on `clean` | Required targets are checked; the body limit is set in the shared file (D-5) |
| Hypothesis | The built-in `ci` profile (derandomised) loads when `CI` is set | No conftest wiring |
| Schemathesis | `schemathesis.openapi.from_asgi(...)`, `@schema.parametrize()`, `case.call_and_validate()` | Checklist item 10 names these (D-9) |
| import-linter | `exhaustive = true` works only on a `layers` contract with `containers` and fails on any module of the container that no layer lists, `__main__` and `commons` included; `exhaustive_ignores` lists exceptions | The template's contracts move to the container form and list both (D-11) |
| import-linter | A `forbidden` contract with `include_external_packages` is green on the skeleton and red on `import requests` in the forbidden layer | `AP-IO-IN-MODELS` is checked by import-linter (D-3) |
| import-linter | A comment line inside `ignore_imports` is dropped by the INI parser; an inline comment becomes part of the entry | The decision comment sits on the line above (D-11) |

## Goals / Non-Goals

**Goals:** the five outcomes of the proposal's Solution outline, cut into the three stages of the
Appetite; the three proofs of DEC-15; the Definition of Done of
[`docs/development/README.md` §9](../../../docs/development/README.md#9-definition-of-done).

**Non-Goals:** the proposal's No-gos. In particular: no new catalogue entry besides
`AP-SPARQL-FROM-STRINGS`; no rule for something Ruff already flags; no check run on skillery's own
code; no tool installed in skillery's CI; no description change in any skill (so no new trigger
probe is owed); no change to `ci-cd-delivery`; nothing for the doc-only archetype (DEC-8 gives docs
folders to EPIC C). `Makefile.tmpl` is one file for all three archetypes, so a doc-only project
also gets the new targets; its `check-quality` already fails today at `lint`, which has no package
to read, and that stays as it is. The `scripts/quality/` templates are
rendered inside `scaffold.sh`'s `CODE` block, so a doc-only project does not get them.

## Decisions

New choices made while planning. Settled ones are cited by `DEC-n`. Four were the developer's, on
2026-11-14 (`inputs/qa.md`, round 8): Q-21 (D-2), Q-22 (D-13), Q-23 (D-1) and Q-24 (D-5).

### D-1 The `quality/` tree and the scripts' home

```
quality/
  README.md                         the one prose file: every check, its tool, its file, its owner
  semgrep/rules/<id>.yaml + <id>.py       gating rules, fixture beside the rule
  semgrep/report-only/<id>.yaml + <id>.py rules that print and never fail
  semgrep/suppressions/<id>.yaml + <id>.py the one rule of D-6, run in its own pass
  semgrep/external.json             manifest of external sources (D-7)
  ls-lint/python-project.yml        banned file names (D-5)
  checkmake/python-project.ini      Makefile hygiene and required targets (D-5)
```

The artifact type is named **Quality check** (D-36; the PLAN first called it Check). `quality/` holds rule files and configurations only (DEC-4,
confirmed by the developer, Q-23). A repo lint `quality_files` (added to `ALL_CHECKS`) allows under
`quality/` only `README.md` at its root and files ending `.yaml`, `.yml`, `.json`, `.ini` (under
`quality/semgrep/` a `.yml` file is refused: Semgrep rules are `.yaml`, D-40) and, as Semgrep
fixtures only, `.py` beside a rule of the same name; it skips `__pycache__`.
`TOP_LEVEL_FOLDERS` gains `quality`. EPIC C adds `quality/vale/` beside these (DEC-7); nothing here
blocks it.

**The scripts and the tool checksums are `project-setup` templates** (Q-23), copied into
every scaffolded project by `scaffold.sh`:

| Template (`skills/project-setup/assets/templates/quality/`) | In the project | Decision |
|---|---|---|
| `check_contracts.py` | `scripts/quality/check_contracts.py` | D-11 |
| `external_sources.py` | `scripts/quality/external_sources.py` | D-7 |
| `tools.sha256` | `scripts/quality/tools.sha256` | D-4 |

All the scripts are standard library only. A project upgrades them by copying the newer template
(`modernizing-existing-projects.md` says so); the drift between projects is the price the developer
accepted with Q-23.

### D-2 The Ruff selection

`ruff.toml.tmpl` adds exactly the codes that check a catalogued rule or a hygiene case of DEC-3.
The Ruff pin in `pyproject.toml.tmpl` and the `rev` in `dot-pre-commit-config.yaml` move together
to the version the stage builder verifies the fixtures with (0.17.5 or later).

```toml
select = [ ...the nine existing entries...,
    "S113",    # request without timeout (hygiene, #215)
    "DTZ",     # naive datetime (hygiene, #215)
    "BLE001",  # blind except (hygiene, #215; bare except is E722)
    "TID251",  # banned API: env reads outside config (PR-CONFIG-DECOUPLED)
    "PLR2004", # magic value in a comparison (BP-CONSTANTS-ENUMS, AP-FREESTR-ANYLAYER)
    "PLR0912", "PLR0913", "PLR0915",  # branches, arguments, statements (clean code: small functions)
    "PT018",   # composite assertion (testing checklist item 11)
]
[lint.pylint]
allow-magic-value-types = ["bytes"]
[lint.flake8-tidy-imports.banned-api]
"os.getenv".msg = "Read configuration through the typed config class (cosmic-python:PR-CONFIG-DECOUPLED)."
"os.environ".msg = "Read configuration through the typed config class (cosmic-python:PR-CONFIG-DECOUPLED)."
[lint.per-file-ignores]
"**/config_resolver.py" = ["TID251"]   # the one module that reads the environment
"tests/**/*.py" = ["PLR2004"]          # literal expected values are the point of a test
```

Thresholds stay at Ruff's defaults (5 arguments, 12 branches, 50 statements) and `C901` at 10: the
catalogue names a target ("<25 lines"), not a limit. Considered and left out: `T20`, the rest of
`S`, `PLR1702` (preview-only), `ARG`, `ERA`: none checks a rule in DEC-3's scope; a wider selection
belongs with the follow-up catalogue EPIC (#210). The selection is green on the scaffold skeleton
(checked 2026-11-14).

**The `Session` gap is accepted** (Q-21): `S113` does not flag `requests.Session().get(url)`. No
rule is added (DEC-3: no further catalogue entry); the gap is recorded on issue #215 and as RISK-9.

### D-3 The "Checked by" value and its lint

| Where | Form |
|---|---|
| The three catalogue tables | A last column `Checked by` |
| Testing checklist items 1–16 | The item ends with `*Checked by:* <value>` |
| Clean-code and SOLID bullets in `cosmic-python/SKILL.md` | The bullet ends with `*Checked by:* <value>` |

*Revised 2026-11-16 (D-42):* the bullets are now the fourth catalogue table, `## Clean code and
SOLID` (`CC-` ids), so the column goes on four tables and no bullet remains. The values are
written in the short form of D-43.

A value is one or more of the following, separated by `; `:

| Checker | Written as |
|---|---|
| Ruff | `Ruff` then one or more codes in backticks |
| import-linter | `import-linter` then the contract kind in words |
| Semgrep | `Semgrep` then the rule id in backticks |
| ls-lint | `ls-lint` (the tool DEC-8 gives file names to; DEC-2's order has no place for names) |
| A gate the template already has | `make` then the target in backticks (`make` `test` for the coverage gate, `make` `clean-code` for xenon) |
| None | `review only, because <reason>` (reason of at least 3 words; never combined with a tool) |

A tool that checks only part of a rule is written with the tool first, then `(partial: <what is left
to review>)`; it is the only parenthesis a value may hold. The word `make` is plain and its target
is in backticks. Two full values as they are written in the catalogue:

```
Ruff `PLR2004`; Semgrep `mfy-free-string-key` (partial: subscripts and attribute names are report-only)
review only, because duplication across files needs a reader
```

`tests/test_quality.py` (pure Python, runs in CI) fails when: an entry, item or bullet has no value;
a value does not parse; a named Semgrep id has no rule file under `quality/semgrep/rules/` or
`quality/semgrep/report-only/`; a rule id in those two folders is named by no value; a named Ruff
code is not covered by the `select` of `ruff.toml.tmpl` (a selected family such as `DTZ` covers
`DTZ005`); a named `make` target is not in `Makefile.tmpl`.

**What a rule's message cites** (DEC-4: the rule text has one home). One of three forms, checked by
the same test:

| The rule checks | The message holds |
|---|---|
| A catalogue entry | `cosmic-python:<ID>`, for example `cosmic-python:AP-SPARQL-FROM-STRINGS` |
| A testing checklist item | `cosmic-python:testing-checklist#<n>`, for example `cosmic-python:testing-checklist#12` |
| The suppression convention (D-6, the one rule in `semgrep/suppressions/`) | `project-setup:config-files#suppressions` |

**First assignment.** It is the stage builder's starting point; each tool row is confirmed by a
fixture that fails without the check, test-first, and a row whose fixture cannot be made to work
becomes `review only, because …` with the reason found (the proposal's rabbit-hole "ALL of them").
The table is shorthand: it names the checker of each entry, and its notes in parentheses explain
the choice to the builder. The builder writes each value in the grammar above; for a review-only
row the reason is the one in the table below this one.

| Entry | Checked by |
|---|---|
| `PR-SURVEY-FIRST`, `PR-SSOT-DRY`, `PR-REUSE-COMPACT` | review only (a working step or a judgement on meaning; no shape in the code) |
| `PR-MODELS-OVER-DICTS`, `AP-DICT-AS-MODEL` | Semgrep `mfy-dict-as-model` (report-only) |
| `PR-COMPONENT-FIRST`, `AP-CROSS-VARIANT-IMPORT` | import-linter, the tier and layer contracts with `exhaustive` (D-11) |
| `PR-CONFIG-DECOUPLED` | Ruff `TID251` |
| `BP-CONSTANTS-ENUMS`, `AP-FREESTR-ANYLAYER` | Ruff `PLR2004` (comparisons); Semgrep `mfy-free-string-key` (report-only; subscripts, `hasattr`, `getattr`) |
| `BP-DOMAIN-REVEALING-NAMES`, `AP-GENERIC-MODULE-NAMES` | ls-lint (partial: every name but the five banned ones is reviewed) |
| `BP-EXCEPTIONS-MODULE`, `AP-EXCEPTIONS-EMBEDDED` | ls-lint (no `errors.py`); Semgrep `mfy-exception-outside-exceptions-module` |
| `AP-IO-IN-MODELS` | import-linter, a `forbidden` contract on external I/O packages |
| `AP-SPARQL-FROM-STRINGS` (new, DEC-3) | Semgrep `mfy-sparql-built-from-strings` |
| `BP-COVERAGE-PER-LAYER` | `make` `test` (partial: the gate is overall, the per-layer split is reviewed) |
| `BP-VALIDATE-AT-BOUNDARY`, `BP-IDIOMATIC-SMALL`, `BP-CONSTANTS-HOME`, `AP-DUP-CONST`, `AP-MISPLACED-SHARED-INFRA`, `AP-VERBATIM-EXTERNAL`, `AP-DUP-VALIDATION`, `AP-LOGIC-IN-EDGES`, `AP-OVER-FRAGMENTATION`, `AP-PARALLEL-LAYOUTS` | review only (cross-file duplication, placement or licence judgement; Semgrep's free engine reads one file at a time) |
| Clean code: small functions | Ruff `C901`, `PLR0912`, `PLR0913`, `PLR0915`; `make` `clean-code` |
| Clean code: no magic strings | Ruff `PLR2004` |
| Clean code: names, nesting, DRY; SOLID: all five | review only |
| Checklist 3 (no network outside container and e2e tests) | Semgrep `mfy-test-network-call` |
| Checklist 7 (RDF compared as graphs) | Semgrep `mfy-test-rdf-string-compare` |
| Checklist 11 (one assert per idea) | Ruff `PT018` (partial: the message on each assert is reviewed) |
| Checklist 12 (no real sleeps) | Semgrep `mfy-test-real-sleep` |
| Checklist 1, 2, 4, 5, 6, 8, 9, 10, 13, 14, 15, 16 | review only |

Reasons for the review-only rows (the text after "because"). *Revised 2026-11-16 (D-43):* the
skill gets the short form of each reason; this table keeps the full one.

| Rows | Reason |
|---|---|
| `PR-SURVEY-FIRST` | it is a working step that leaves no trace in the code |
| `PR-SSOT-DRY`, `PR-REUSE-COMPACT`, `AP-DUP-CONST`, `AP-DUP-VALIDATION`, clean code: DRY | duplication across files needs a reader |
| `BP-VALIDATE-AT-BOUNDARY`, `AP-LOGIC-IN-EDGES`, `AP-MISPLACED-SHARED-INFRA`, `BP-CONSTANTS-HOME` | where a rule or a helper belongs is a judgement on meaning |
| `BP-IDIOMATIC-SMALL`, `AP-VERBATIM-EXTERNAL` | the origin and licence of code are not visible in its shape |
| `AP-OVER-FRAGMENTATION`, `AP-PARALLEL-LAYOUTS` | whether files form one concern or one layout needs the component names |
| Clean code: names | a tool checks the case of a name, not what it reveals |
| Clean code: nesting | Ruff's nesting rule is preview-only; `C901` bounds complexity |
| SOLID: SRP, OCP, LSP, ISP, DIP | each is a judgement on responsibilities and contracts |
| Checklist 1, 2, 13 | the test folder layout below the tier is the project's own |
| Checklist 4, 5, 6 | which double or builder fits is a choice between correct options |
| Checklist 8, 9, 16 | whether every rule or example has its case needs the rule table |
| Checklist 10 | whether an invariant exists is a design judgement; the tester's report lists the properties |
| Checklist 14 | a flaky test shows only across runs |
| Checklist 15 | traceability is checked by reading, in the `bdd-gherkin` traceability check |

The `AP-IO-IN-MODELS` contract, added to `dot-importlinter.tmpl` in stage 1 (the catalogue says
`models/`; the scaffold's layer is `domain`, the divergence `decisions.md` D7 records):

```ini
[importlinter]
root_package = <<PACKAGE>>
include_external_packages = True

[importlinter:contract:domain-no-io]
name = The domain layer does no I/O (cosmic-python:AP-IO-IN-MODELS)
type = forbidden
source_modules =
    <<PACKAGE>>.domain
forbidden_modules =
    requests
    httpx
    urllib3
    aiohttp
    sqlalchemy
    psycopg
    pymongo
    redis
    boto3
    SPARQLWrapper
    fastapi
    flask
```

A project adds its own I/O packages to the list.

That is eight Meaningfy Semgrep rules: five gating in `rules/` (`sparql-built-from-strings`,
`exception-outside-exceptions-module`, `test-network-call`, `test-rdf-string-compare`,
`test-real-sleep`), two in `report-only/` (`dict-as-model`, `free-string-key`) and one in
`suppressions/` (D-6). A report-only rule moves to `rules/` by a pull request the owner approves,
after its findings on one real project have been read. In a "Checked by" value a report-only rule
is written `(partial: report-only)`.

What each rule flags, the near miss its fixture must leave alone, and its path scope (the SPARQL
rule is the worked example below):

| Rule | Bad case (`ruleid:`) | Near miss (`ok:`) | `paths` |
|---|---|---|---|
| `mfy-exception-outside-exceptions-module` | `class GraphStoreError(Exception):` in `graph_store.py` | The same class in `exceptions.py`; a class whose base is not an exception | Exclude `**/exceptions.py`, `**/tests/**` |
| `mfy-test-network-call` | A call to `requests.<method>`, `httpx.<method>` or `urllib.request.urlopen` | The same call under `tests/integration/` or `tests/e2e/`; `fake_client.get(url)` | Include `**/tests/unit/**`, `**/tests/feature/**` |
| `mfy-test-rdf-string-compare` | `assert g.serialize(format="turtle") == expected` | `assert isomorphic(g, expected)`; `assert len(g.serialize()) > 0` | Include `**/tests/**` |
| `mfy-test-real-sleep` | `time.sleep(1)`; `await asyncio.sleep(1)` | A call of an injected `sleep(1)` parameter; `await asyncio.sleep(0)` | Include `**/tests/**` |
| `mfy-dict-as-model` (report-only) | `return {"uid": uid, "dataset_name": name}, 200`; `return {"a": x, "b": y}` | `return {}`; `return Model(**row)`; a dict literal passed as an argument | Include `**/entrypoints/**`, `**/services/**` |
| `mfy-free-string-key` (report-only) | `row["status"]`; `hasattr(obj, "name")`; `getattr(obj, "name")` | `row[STATUS]`; `row[0]`; `getattr(obj, attr)` | Exclude `**/adapters/**`, `**/tests/**` |

A path-scoped rule also includes its own fixture file name (tool facts).

### D-4 Fetch and tools in a project

One pin, `QUALITY_VERSION`, in `Makefile.tmpl`. `make bundles` writes `v` + the root `VERSION` into
that line, as it does for its three other rendered files; the version-sync gate covers it and
`validate.yml`'s `git diff --exit-code` path list gains the file. A project raises the pin by hand.
The variable takes any git ref, which lets a sample project point at a merge commit before the
release exists. Between a stage's merge and its release the pin on `develop` names a tag without
that stage's `quality/` content; installs come from `releases` only, so only a scaffold made from a
checkout meets this, and it sets the ref by hand (task 1.15 does).

```make
QUALITY_VERSION   = v3.15.0
QUALITY_DIR       = $(REPO_ROOT)/.quality
SEMGREP_VERSION   = 1.185.0
LS_LINT_VERSION   = 2.3.2
CHECKMAKE_VERSION = 0.3.2

quality-fetch: ## Fetch the shared checks at the pinned skillery release
	@ if [ "$$(cat $(QUALITY_DIR)/.version 2>/dev/null)" != "$(QUALITY_VERSION)" ]; then \
	    tmp=$$(mktemp -d) && \
	    curl -fsSL https://github.com/meaningfy-ws/skillery/archive/$(QUALITY_VERSION).tar.gz \
	      | tar -xz -C $$tmp --strip-components=1 && \
	    test -d $$tmp/quality || { echo "$(ICON_ERROR) no quality/ at $(QUALITY_VERSION)"; rm -rf $$tmp; exit 1; } ; \
	    rm -rf $(QUALITY_DIR) && mv $$tmp/quality $(QUALITY_DIR) && rm -rf $$tmp && \
	    echo "$(QUALITY_VERSION)" > $(QUALITY_DIR)/.version ; fi
```

The template's `SHELL` already sets `pipefail`, so a failed download fails the recipe and an
existing `.quality/` is left as it was; `.version` is written last, so an interrupted run is
retried in full. No GNU-only `tar` flag is used. The recipe was run on 2026-11-14: a bad pin, a ref
without `quality/`, a rerun and an old folder all behaved as stated.

`make quality-tools` (depends on `quality-fetch`) installs into `.quality/`: Semgrep in its own
virtual environment (`python3 -m venv .quality/venv`, `pip install semgrep==$(SEMGREP_VERSION)`),
so its dependencies never meet the project's; the ls-lint and checkmake release binaries for the
machine's OS and architecture into `.quality/bin/`, each verified with `shasum -a 256 -c` against
`scripts/quality/tools.sha256` before it is made executable. The binaries come from the tools'
GitHub releases: `https://github.com/loeffel-io/ls-lint/releases/download/v$(LS_LINT_VERSION)/ls-lint-<os>-<arch>`
and `https://github.com/checkmake/checkmake/releases/download/v$(CHECKMAKE_VERSION)/checkmake-v$(CHECKMAKE_VERSION).<os>.<arch>`
(the `linux`/`amd64` names were run; the builder reads the other three asset names from the release
pages when writing the checksums). `uname -s` gives the OS in lower case; `uname -m` maps
`x86_64` to `amd64` and `aarch64` or `arm64` to `arm64`. Each binary is saved under a name that
carries tool, version, OS and architecture, and `tools.sha256` holds one `shasum` line per saved
name, for example `<64 hex>  ls-lint-2.3.2-linux-amd64`; `quality-tools` checks the one line of
the machine's platform and fails when there is none. The three tool versions are Makefile variables beside the pin, and the checksum file
sits in the same project (D-1), so a project moves a tool's version and its checksums in one commit.
After the installs `quality-tools` runs `python3 scripts/quality/external_sources.py fetch` (D-7). `.quality/` joins `dot-gitignore`. Hypothesis and
Schemathesis are pinned in the `test` group of `pyproject.toml.tmpl` (stage 2).

CI (`ci.yaml.tmpl`): one `actions/cache` step on `.quality/`, keyed by the hash of `Makefile` and
`scripts/quality/tools.sha256`, then one step per new target (`make check-semgrep`,
`make check-layout`, `make check-makefile`) after the architecture step, in the template's
one-target-per-step style (`project-setup` D12).

`scaffold.sh` gains the render lines for the D-1 templates (code archetypes only);
`config-files.md`'s template table lists them.

### D-5 The checks a project runs

`check-quality` becomes `lint typecheck check-architecture check-semgrep check-layout
check-makefile`; `check-semgrep`, `check-layout` and `check-makefile` depend on `quality-tools`.

| Target | Command (abridged) | Fails on |
|---|---|---|
| `check-semgrep` | Pass 1: `semgrep scan --config .quality/semgrep/rules $(external gate paths) --error --metrics=off --quiet $(PACKAGE_NAME) $(TEST_PATH)`. Pass 2: the same with `--config .quality/semgrep/suppressions --disable-nosem`. Pass 3, without `--error`: `.quality/semgrep/report-only` and the external report-only paths | A finding of pass 1 or 2 |
| `check-layout` | `ls-lint --config .quality/ls-lint/python-project.yml`, then `test -f` for each required file | A banned file name; a missing required file |
| `check-makefile` | `checkmake --config .quality/checkmake/python-project.ini Makefile` | A missing or non-phony required target; a checkmake rule |
| `check-architecture` | `lint-imports`, then `python3 scripts/quality/check_contracts.py .importlinter` (D-11) | A contract; an uncovered package; an undecided ignore |

- **DEC-8 as narrowed by the developer (Q-24).** ls-lint does one thing: no `.py` file is named
  `utils`, `helpers`, `port`, `factory`, `manager` or `errors`, anywhere but in `.quality`, `.venv`
  and `node_modules` (`mutants` dropped with D-35, D-40). Snake-case names stay with Ruff `N999` (selected through `N`).
  Folder names are not checked.
- **Required files** are four `test -f` lines in the `check-layout` recipe, each printing the
  missing path: `$(PACKAGE_NAME)/__init__.py`, `tests/conftest.py`, `ruff.toml`, `.importlinter`.
- **Required targets** (shared `checkmake` file): `install`, `lint`, `typecheck`,
  `check-architecture`, `check-quality`, `check-all`, `test`, `test-unit`, `quality-fetch`,
  `clean`. A skillery test fails when one of them is missing from `Makefile.tmpl`. The shared file
  sets `maxbodylength` to 15 lines, the longest recipe the template needs, and the README says why.

### D-6 Suppressions carry a reason

`quality/semgrep/suppressions/mfy-suppression-without-reason.yaml` (`languages: [generic]`) flags a
`# nosemgrep` comment that has no ` -- <reason>` and a `# noqa` comment that has no ` -- <reason>`
(in any letter case, and `# ruff: noqa` and `# flake8: noqa` too, D-40).
It runs in its own pass with `--disable-nosem`, because a bare `# nosemgrep` would otherwise
suppress the rule that looks for it. The convention is stated once, in
`project-setup/references/config-files.md` under a new heading *Suppressions*, which the rule's
message cites (D-3). The rule sits outside `rules/` and `report-only/`, so the "a rule nothing
names" check of D-3 does not apply to it.

### D-7 External sources

`quality/semgrep/external.json` is a list of entries:

```json
{ "id": "semgrep-rules-python-requests", "repo": "https://github.com/semgrep/semgrep-rules",
  "commit": "<40 hex>", "paths": ["python/requests/security"], "licence": "Semgrep Rules License v1.0",
  "why": "…", "mode": "report-only" }
```

`mode` is `report-only` or `gate`. `scripts/quality/external_sources.py` reads
`.quality/semgrep/external.json` and has two commands:

| Command | Does | Output |
|---|---|---|
| `external_sources.py fetch` | For each entry whose folder `.quality/external/<id>/` is absent: downloads `<repo>/archive/<commit>.tar.gz`, unpacks it whole into a temporary folder and moves it into place | One line per source fetched; exit 1 on a failed download, leaving no folder for that source |
| `external_sources.py paths gate` (or `report-only`) | Nothing on disk | On one line, `--config .quality/external/<id>/<path>` for every path of every entry of that mode; an empty line when there is none |

`check-semgrep` takes its `$(external gate paths)` from
`$$(python3 scripts/quality/external_sources.py paths gate)` and skips pass 3's external part when
the `report-only` line is empty. The stage PR proposes at most five candidate sources, each with its licence and
reason; the owner approves each in the review and unapproved ones are removed before merge, so the
manifest may ship as an empty list. Raising a `commit` is a new approval (DEC-13).
`tests/test_quality.py` checks every field, the 40-character commit and the mode; that a new entry
starts `report-only` is a review finding, not a test (a test cannot see the base branch).

### D-8 skillery's own tests of `quality/` (DEC-12)

All in `tests/test_quality.py`, fixtures under `tests/fixtures/quality/`. The script templates are
loaded from `skills/project-setup/assets/templates/quality/` by path.

| Group | Needs | In CI |
|---|---|---|
| Fixture presence and marks, id prefix, message form (D-3), manifest fields, allowed files, "Checked by" (D-3), required targets exist in `Makefile.tmpl`, the three scripts' unit tests | Python only | Runs |
| The Ruff fixtures: each bad case flagged by its code, `good.py` silent | Ruff | Skips: "ruff not on PATH" |
| `semgrep scan --test` on the three rule folders | Semgrep | Skips: "semgrep not on PATH" |
| The shared ls-lint file on a good and a bad tree | ls-lint | Skips: "ls-lint not on PATH" |
| The shared checkmake file on the rendered `Makefile.tmpl` and on one with `test` removed | checkmake | Skips: "checkmake not on PATH" |
| Property tests of the scripts (D-13, proof 2) | Hypothesis | Skips through `pytest.importorskip("hypothesis")` |

The skip follows `tests/test_formal_reasoning.py` (`pytest.mark.skipif(shutil.which(...) is None)`).
Semgrep, Ruff and Hypothesis are installed locally from a new `requirements-quality.txt` that
`make install` reads and no workflow does (`plugin-eval.yml` installs `requirements-dev.txt`, so
they must not go there). `CONTRIBUTING.md` says how to install the two binaries.
`dependencies.yaml` gains entries for Semgrep, ls-lint, checkmake, Hypothesis and
Schemathesis (D-35: five, mutmut is not added; they are tools, so they stay in this EPIC and
not in the register work of `orchestrate-external-skills`; kind, source, pin, used by `project-setup`'s templates and `quality/`), and
`make skill-inventory` regenerates the dependency tables that follow from it.

### D-9 The tester (stage 2)

*Re-derived 2026-12-03:* the brief and the report check below are replaced by D-53; the
technique by D-54; what stage 2 still owes is listed in D-50.

- **Range:** not set by this EPIC any more (D-30). The tester's cell at MEDIUM and its condition
  are written by `delivery-process-and-tools` (its DEC-3); this EPIC edits no field of
  `epic-delivery.workflow.json`.
- **Brief** (`team-and-briefs.md`), replacing the current one:

  > **Goal:** break the behaviour of stage `<s>` of `<id>`, in the adversary stance of
  > `test-strategy` (`ROB`, `ADQ`). Write tests only, never production code. **Method:** state the
  > properties the stage must hold, taken from the PLAN's error matrix and the stage's spec
  > scenarios; test each by the methods of the testing checklist, item 10 (`cosmic-python`). Where
  > the stage changed no Python code, say so and test edge cases, bad input, failures and limits by
  > hand. **Read:** the stage's tasks, scenarios and diff range. **Standing rules:** as for the
  > builder. **Report:** base report + a table of properties (property, test, result) + each
  > failing test with what it shows + Upstream findings.

- **Technique** (DEC-14): checklist item 10 is extended, in `cosmic-python`, with which method
  fits when: a stateful test (`RuleBasedStateMachine`) for an object whose behaviour depends on
  the order of calls; Schemathesis (`schema.parametrize()`, `case.call_and_validate()`) where the
  project has an OpenAPI contract. No example code is added to the skill, and the list of
  invariants and the note on the `ci` profile are not written (D-32, D-33).
- **Other statements of the range** are repointed, not restated:
  `docs/practice/ai-coding/working-with-agents.md` (line 44, "Larger EPICs add an adversarial
  tester") and [`tests/features/epic-delivery.feature`](../../../tests/features/epic-delivery.feature)
  (four new scenarios, one per scenario of the spec requirement *The
  adversarial tester works by stated methods*; the MEDIUM row is no longer this EPIC's, D-30: a parser stage, a stage with an OpenAPI contract, a
  report without properties, a stage without Python). `stage-loop.md`'s worked examples are a
  SMALL and a LARGE one and stay true.
- **Report check:** the lead returns a Python-stage report without a properties table as
  incomplete; the tester's row in `stage-loop.md`'s check ledger (line 136) says so.

### D-10 The weekly mutation report (dropped 2026-11-15, D-35)

Dropped by owner decision: nothing of it is delivered. It held the lock order for mutmut and
`linkml`, `[tool.mutmut]`, the targets `mutation-report` and `mutation-pr`, `mutation_report.py`,
the workflow `ci/mutation.yml.tmpl` and the setup note. Later text that cites D-10 for a script,
a pin or a file is corrected in place or marked dropped.

### D-11 The import-contract check (stage 3)

*Revised 2026-12-03 (DEC-17, D-57):* the *Per EPIC* bullet below is removed; the rest stands.

- **Coverage is import-linter's own.** `dot-importlinter.tmpl` moves to the container form, listing
  everything `scaffold.sh` creates at the package's top level:

  ```ini
  [importlinter:contract:layers]
  name = Cosmic-python layers
  type = layers
  containers = <<PACKAGE>>
  exhaustive = true
  layers =
      (__main__)
      (entrypoints)
      (services)
      (adapters)
      (domain)
      (commons)
  ```

  `commons` is the lowest layer: every layer may import it and it imports none. A top-level module
  a project adds (`exceptions.py`, `config.py`) is listed as a layer or in `exhaustive_ignores`
  with a decision comment. The commented multi-component block is rewritten the same way (tiers as
  layers of the root container). The import-linter pin moves to the version the builder verifies
  `exhaustive` with (2.16 or later).
- **`check_contracts.py`** (reads the raw lines of `.importlinter`) fails when: no `layers`
  contract has `exhaustive = true` with the root package among its `containers`; or an entry of
  `ignore_imports` or `exhaustive_ignores` has no comment line directly above it matching
  `\b(DEC|D|ADR)-\d+\b`. It prints `file:line: entry: reason` per failure and exits 1; a missing
  file exits 2.
- **Verified on the scaffold:** task 3.3 scaffolds the product and library archetypes and runs
  `make check-architecture` on each skeleton, green.
- **Per EPIC** (*superseded by D-57: removed*): the L3 lens text in `meaningfy-code-review` gains the contract judgement (the
  `pr-review-modes` delta); `epic-delivery`'s reviewer brief and ledger name the moment (the last
  build stage); `architecture-guardrails.md` § grooming points to both and drops "periodically".
  *Revised 2026-11-16 (D-44):* the lean text no longer says "periodically"; the pointer replaces
  its "At a natural review point" bullet, within the budget of D-44.
  Its proof is three scenarios in `tests/features/agents/code-reviewer.feature`, one per scenario
  of the spec requirement (the last build stage, an earlier stage, a repository without
  `.importlinter`); skillery has no import contracts, so this EPIC's own review cannot show it.

### D-12 What depends on EPIC A

B's delivery starts when A is merged (DEC-14). Each stage opens with a task that re-checks this list
against A as merged:

| # | Assumed from A's PLAN | Used by |
|---|---|---|
| A-1 | `skills/test-strategy/references/inventory.md` and `software.md` exist with the D-2 columns; a `gap` row names its EPIC | Tasks 1.14, 2.6, 3.7; the "gap left behind" test |
| A-2 | Next free `CHK-<n>`; the draft's software ids (`CHK-19`, `CHK-28`, `CHK-31`, `CHK-40`) may be renumbered | The new inventory rows |
| A-3 | Which software rows A marked `gap` for B | Rows to flip to `exists` |
| A-4 | `tests/test_test_strategy.py` fails on an uncited id and on its one-home patterns (`polyfactory`, `red…green`, `(verification\|validation) asks`) | New text in `cosmic-python`, `project-setup`, `epic-delivery` avoids them |
| A-5 | Checklist item 6 as A's DEC-9 rewrote it | Its "Checked by" value |
| A-6 | Stance and question ids (`adversary`, `ROB`, `ADQ`, `VER`) | The tester brief; the rows |
| A-7 | Every phase of `epic-delivery.workflow.json` has `criteria` | D-9 edits one field only |
| A-8 | The pointer line of A's D-8 in `cosmic-python`, `project-setup`, `epic-delivery`, `meaningfy-code-review` (*superseded by D-51 for `meaningfy-code-review`*) | Extended with the new question ids where a row was added |

New inventory rows [A]: the wider Ruff selection (`VER`); the Meaningfy Semgrep rules (`VER`); the
ls-lint and checkmake checks (`VER`); the import-contract check
(`VER`). Changed rows: the tester (`ROB`, with methods; its range as R3 leaves it, D-30); property-based tests
(`ROB`, with stateful tests and Schemathesis); L3 (`VER`, with the per-EPIC judgement; *superseded
by D-57: not changed*). Owners per
DEC-14: `cosmic-python` (rules and techniques), `project-setup` (wiring), `epic-delivery` (the
brief and the moment).

### D-13 Definition of Done items

| Item | Where |
|---|---|
| Failure case | `evidence/failure-case.md`: the method-less tester (Q-2), and one antipattern that passed review unflagged, taken from a past PR |
| Docs | `governance.md` (six types), `AGENTS.md` (line 11 and the type table; "four rendered files"), `CLAUDE.md` (line 4), a new `docs/development/quality.md` (how to add a rule, a source, a tool; registered for `doc_register_complete`), `README.md` row, one `CHANGELOG.md` line per stage |
| `project-setup` references | `config-files.md` (Ruff, *Suppressions*, the template table), `decisions.md` (D4 selection), `ci-and-infra.md` (cache, the three steps), `architecture-guardrails.md`, `layout.md` (`.quality/`, `scripts/quality/`), `checklists.md` |
| Existing projects | `modernizing-existing-projects.md`, a section *Adopting the shared checks*: one target per pull request, in the order Ruff (the four steps below this table), `check-makefile`, `check-layout` (rename the banned files first), `check-semgrep`, then the import contracts (move to the container form; give each existing `ignore_imports` entry its decision comment, with a new ADR where none exists). A target joins `check-quality` in the pull request that makes it green. Upgrading: copy the newer `scripts/quality/` templates |
| Register | `dependencies.yaml` (D-8) |
| Gherkin | `tests/features/epic-delivery.feature` (D-9); `tests/features/agents/code-reviewer.feature` (D-11; *superseded by D-57: not written*) |
| Generated files | `make bundles`, `make skill-inventory` after every skill edit |
| Scenario sign-off | The developer signs off this change's spec scenarios when accepting the gated PLAN, recorded in `evidence/acceptance.md` |
| Proof 1 (DEC-15) | `tests/test_quality.py` green |
| Proof 2 | `evidence/tester-report.md`: stage 3's tester report with its properties table. The stage 3 lead briefs the tester with the brief text read from the repository (stage 2 is merged; the installed skill may be older). The tester's property tests target `check_contracts.py` and are guarded by `importorskip` (D-8) |
| Proof 3 | `evidence/sample-project.md`: the output of a failing and a passing `make check-architecture`. The sample repository is chosen by the developer at stage 3 (Q-22): the stage 3 lead asks before task 3.8, with the recommendation "a new private scratch repository scaffolded by `project-setup`, archived afterwards" |
| Acceptance demo | Mandatory at VERY LARGE: the three proofs shown to the developer, verdict in `evidence/acceptance.md` |

**Adopting the wider Ruff selection in an existing project** (the proposal's rabbit-hole; written
into the section *Adopting the shared checks*):

1. Add the new codes in three pull requests, quietest first: `S113`, `DTZ`, `BLE001`; then
   `PT018`, `TID251`; then `PLR0912`, `PLR0913`, `PLR0915`, `PLR2004`.
2. In each, run `ruff check --statistics` and fix the findings.
3. Where one code has more than 50 findings, list the files that still fail under that code in
   `[lint.per-file-ignores]` of `ruff.toml`, with a comment line above naming the issue that tracks
   their clean-up; remove a file from the list when it is clean.
4. Never use `ruff check --add-noqa`: it writes `# noqa` comments without a reason, which the
   suppression rule of D-6 then fails.

## Algorithm / approach

**Three stages, each its own PR into `develop`, each releasable.**

| Stage | Delivers | Proof |
|---|---|---|
| 1 | `quality/` and the Quality check type; the Ruff selection; the eight Semgrep rules; "Checked by"; fetch, tools and the three new `make` targets; ls-lint and checkmake | DEC-15 (1) |
| 2 | The tester's brief and report; checklist item 10 (the range is R3's, D-30); *since 2026-12-03* #389's stopping rule, rules 8 and 10 narrowed, the sort, `bdd-gherkin`'s row check and the coverage guidance (D-53 to D-56) | DEC-15 (2), recorded in stage 3 (D-58) |
| 3 | The import-contract check; *the L3 judgement removed 2026-12-03 (D-57)* | DEC-15 (3) |

Stage 1 is delivered in two parts, a tool side and a prose side; the split and the order of the
stages among the other open EPICs are in D-34.

Within a stage the order is test first: the failing test or fixture, then the artifact. Every
template change is run on a real scaffold before the stage's PR (IT-04, IT-06, task 3.3): the
attack showed that facts true on toy fixtures failed on the skeleton.

**Worked example: one gating rule and its fixture.**

`quality/semgrep/rules/mfy-sparql-built-from-strings.yaml`:

```yaml
rules:
  - id: mfy-sparql-built-from-strings
    languages: [python]
    severity: ERROR
    message: "SPARQL built from strings (cosmic-python:AP-SPARQL-FROM-STRINGS). Bind values through the store's query API."
    patterns:
      - pattern-either:
          - pattern: f"...{$X}..."
          - pattern: $A + $B
          - pattern: $A % $B
          - pattern: $A.format(...)
      - pattern-regex: (?is)\b(select|ask|construct|describe|insert\s+data|delete\s+(data|where))\b.*\{
```

`quality/semgrep/rules/mfy-sparql-built-from-strings.py`:

```python
def bad(name):
    # ruleid: mfy-sparql-built-from-strings
    return f"SELECT ?s WHERE {{ ?s rdfs:label '{name}' }}"

QUERY = "SELECT ?s WHERE { ?s a ex:Thing }"

def good():
    # ok: mfy-sparql-built-from-strings
    return QUERY

def also_good(d, name):
    # ok: mfy-sparql-built-from-strings
    return f"please select one of {d} or ask {{name}}"
```

The pattern above is a first draft and fails the third case (it flags the English sentence); the
builder tightens it until all three hold, for example by requiring a `?variable` or `WHERE`. A
gating rule's fixture always holds a near miss of this kind. A rule scoped by path
(`mfy-test-real-sleep`, `paths: include: ["**/tests/**", "**/mfy-test-real-sleep.py"]`) lists its
own fixture.

**Worked example: an ignored import.**

```ini
ignore_imports =
    ; ADR-7 legacy bridge, removed with the loader rewrite
    mypkg.loader.services -> mypkg.api.adapters
    mypkg.loader.services -> mypkg.api.models
```

`check_contracts.py` prints `.importlinter:14: mypkg.loader.services -> mypkg.api.models: no
decision comment on the line above` and exits 1: each entry needs its own line.

**Test specifications.** Unit tests in `tests/test_quality.py` unless named otherwise.

| Id | Under test | Input | Expected | Edge cases |
|---|---|---|---|---|
| TC-01 | `top_level_folders` | a repo with `quality/` | no finding | `quality` as a file; `Quality/` |
| TC-02 | `quality_files` lint | `quality/semgrep/notes.md` | names the file | `quality/README.md` passes; a nested `README.md` fails; a `.py` with no rule of its name fails; `__pycache__` is skipped; a rule or configuration file that `quality/README.md` does not name fails |
| TC-03 | Fixture presence and message form | `x.yaml` without `x.py` | names `x` | fixture with `ruleid:` only; with `ok:` only; rule id not `mfy-`; message with none of the three D-3 forms |
| TC-04 | "Checked by" parser | each of the three shapes | parsed value | empty cell; `review only` without reason; `review only` joined to a tool; two tools; `(partial: …)`; a `make` target |
| TC-05 | "Checked by" cross-check | a value naming `mfy-x` with no rule file; a rule in `rules/` no value names | names entry and id | the `suppressions/` rule is not required to be named; a Ruff family covering a code; a code not selected; a `make` target not in the template |
| TC-06 | Manifest check | entries with one field wrong each | names the entry and field | empty list; `commit` of 39 characters; unknown `mode` |
| TC-07 | `check_contracts.py` | `.importlinter` fixtures | exit code and `file:line` messages | no exhaustive root contract; comment two lines above; inline comment; `exhaustive_ignores` entry; file with no `ignore_imports`; missing file (exit 2, message) |
| TC-08 | *Dropped 2026-11-15 (D-35); it tested `mutation_report.py`* | | | |
| TC-09 | `external_sources.py` | a manifest and a fake download function | fetches the absent source only; prints the paths of the asked mode | empty manifest; a source already present; a failed download (exit 1, nothing left behind) |
| TC-10 | Required targets | `checkmake` file against `Makefile.tmpl` | every required target present and phony | a target renamed in the template |
| TC-11 | Version pin | `Makefile.tmpl` after `make bundles` | `QUALITY_VERSION` equals `v` + `VERSION` | `tests/test_bundle_gen.py`: stale pin fails the gate |
| TC-12 | Gap rows [A] | `software.md` | no `gap` row names this EPIC after stage 3 | skipped with a message until A's file exists |
| TC-13 | Ruff fixtures | `tests/fixtures/quality/ruff/` under the template's selection | each bad case flagged by its code; `good.py` silent | skipped when Ruff is absent |
| TC-15 | The stopping rule and its neighbours (D-54, D-55; stage 2) | `testing-checklist.md`, `principles-and-anti-patterns.md`, `bdd-gherkin/SKILL.md` | *Where to stop:* rule 22 holds "minimal necessary and sufficient", "for confidence" and "report names". *Rules that fail through one branch:* rule 8 holds "distinct failure branch" and "share one negative case". *A property and its examples:* rule 10 holds `RuleBasedStateMachine`, "Schemathesis" and "instead of the example cases". *Examples rows in one class:* `bdd-gherkin`'s *Quality checks* hold "One `Examples:` row per equivalence class or boundary". *Coverage below the floor:* the `BP-COVERAGE-PER-LAYER` row holds "80%" and "never add a test only to raise the number" | each phrase missing fails, naming the scenario |

Integration tests:

| Id | Flow | Setup | Verification |
|---|---|---|---|
| IT-01 | Semgrep rule tests | Semgrep on PATH | `semgrep scan --test` exits 0 for the three rule folders; skipped otherwise |
| IT-02 | ls-lint on trees | ls-lint on PATH; a good tree and one with `pkg/utils.py` and `tests/helpers.py` | exit 0; exit 1 naming both |
| IT-03 | checkmake on the template | checkmake on PATH; `Makefile.tmpl` rendered with a package name | exit 0; exit 1 with `test` removed |
| IT-04 | Scaffold run | The product and the library archetype scaffolded from the stage's branch, `QUALITY_VERSION` set to the branch's commit | `make check-quality` green on each skeleton, and still green after adding the folders `openspec/changes/add-billing-component/` and after adding only a `dict-as-model` case (printed, exit 0), and after the two path near misses of D-39 (`requests.get(url)` under `tests/integration/`; an exception class in `<pkg>/exceptions.py`). Red after each of: `utils.py`; an f-string SPARQL query; `requests.get(url)`; `import requests` in `domain`; a bare `# nosemgrep`; `# nosemgrep: mfy-test-real-sleep` without a reason; deleting `ruff.toml`. Recorded in the stage PR |
| IT-05 | Fetch | The same project, after its first fetch | a second `make quality-fetch` offline exits 0; with the pin `v0.0.0` it exits non-zero and `.quality/` is unchanged; in a fresh clone with that pin `.quality/` is absent |
| IT-06 | Contract check | The sample project (D-13) | A failing and a passing `make check-architecture`, in `evidence/sample-project.md` (the three dispatches of the weekly workflow are dropped, D-35) |
| IT-07 | Tester report | Stage 3 of this EPIC | `evidence/tester-report.md` |

**Idempotency.** `quality-fetch` and `quality-tools` do nothing when the version file and the tools
are present. `make bundles` rewrites the pin to the same value.
All checks are pure reads.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Write a Semgrep rule for what a Ruff code flags | Select the Ruff code | DEC-2's order; one tool per rule |
| Put the rule's explanation in the Semgrep `message` | Cite the owner in one of D-3's three forms | DEC-4: the rule text has one home |
| Ship a gating rule whose fixture has no near miss | Mark an `ok:` case that looks close to the bad one | The SPARQL draft flagged an English sentence |
| Add `semgrep` or `hypothesis` to `requirements-dev.txt` | `requirements-quality.txt`, read by `make install` only | `plugin-eval.yml` installs `requirements-dev.txt`; no heavy tool in CI |
| Put a script or a prose page under `quality/` | Scripts are `project-setup` templates; prose is `docs/development/quality.md` | DEC-4 and Q-23 |
| Force a brittle rule to give an entry a tool | `review only, because <reason>` | The proposal's rabbit-hole "ALL of them" |
| Promote a new rule or source straight to gating | Start it in `report-only` | DEC-13: noise makes teams ignore checks |
| Add Semgrep to the project's dependency groups | Its own environment under `.quality/venv` | Semgrep pins many dependencies |
| Use ls-lint for snake case, folder names or required files | Ruff `N999`; `test -f` lines | It cannot combine rules, and it fails on `.github` and kebab-case folders |
| Put an inline comment after an `ignore_imports` entry | A comment line directly above it | The INI parser makes an inline comment part of the entry |
| Verify a template change on a toy fixture only | Scaffold a project and run the target | Four attack findings were of this kind |
| Move or delete `inputs/ruff-probe/` | Copy its cases to `tests/fixtures/quality/ruff/` | This file links to it; `broken_links` scans `openspec/changes/` |
| Restate the tester's methods in the brief | Point to checklist item 10 | DEC-14 |
| Edit `epic-delivery.workflow.json` or a paragraph of the stage loop | Cite `delivery-process-and-tools`, which owns them (D-30) | One owner for the stage loop and the review sets |
| Copy example code into a skill, or write general knowledge into one | A link to a real project file, or nothing; sort the prose first (D-32, D-33) | The lean rule: a skill holds the house rule, short |
| Add a property on top of the example cases of the same invariant | Write the property instead of them, or keep the examples (rule 10 as D-54 narrows it) | #389: each extra test runs in every gate for the life of the project |
| Edit `meaningfy-code-review`, the builder card or the stage loop beyond the sort's clause | Leave them to the review-economy EPIC, #366 and their owners (D-51, D-56) | DEC-17; one owner per text |
| Set a test count as a target in a rule or a proof | State when to stop (rule 22); record counts as evidence only (D-58) | A count invites cutting below the scenarios |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A is not merged when a stage starts | The stage's first task (D-12) | Stop; B does not start before A |
| A's matrix differs from D-12's assumptions | The same task | Adjust the rows and ids to A as merged; a difference that changes a `DEC-` goes to the developer |
| A catalogue entry, item or bullet without a value; an unparsable value | TC-04 in `make validate` | Write the value; the test names the entry |
| A value names a missing Semgrep rule, an unselected Ruff code or a missing `make` target; a rule nothing names | TC-05 | Add the rule, the code or the target, or correct the value |
| A rule without a fixture, a fixture without both marks, a message without an owner | TC-03, in CI too | Add what is missing |
| A rule no longer matches its fixture | IT-01, local only | Fix the rule; CI cannot catch this (RISK-3) |
| A first-assignment row cannot be made to work as a rule | The builder's fixture stays red or flags the `ok:` case | Record `review only, because …` with the reason; tell the lead |
| A file that is not a check under `quality/` | TC-02 | Move prose to `docs/development/quality.md`, a script to the templates |
| Ruff, Semgrep, ls-lint, checkmake or Hypothesis missing on a skillery machine or in CI | `skipif`, `importorskip` | Skip with the tool's name; never fail |
| A new template is not rendered into the project | IT-04: the target fails on a missing `scripts/quality/` file | Add the `render` line to `scaffold.sh` |
| checkmake's built-in rules fire on `Makefile.tmpl` | IT-03 | Shorten the recipe, or raise the limit in the shared file and say why in the README |
| `quality-fetch`: no network, a missing ref, a ref without `quality/` | `curl -f` with `pipefail`; the `test -d` | Exit non-zero naming the pin; an existing `.quality/` is unchanged |
| `quality-fetch` interrupted | `.version` absent or old on the next run | Full retry |
| A downloaded binary does not match `tools.sha256` | `shasum -c` | Delete the file, exit non-zero naming the tool and version |
| An OS or architecture with no checksum listed | `quality-tools` | Exit non-zero naming the platform; `layout.md` lists the supported four (linux and darwin, amd64 and arm64) |
| Semgrep cannot be installed on the machine's Python | `pip` in `quality-tools` | Exit non-zero with pip's message; RISK-5 |
| A gating rule is too noisy on a real project | Findings in `check-semgrep` | Suppress with a reason, and open an issue on skillery (`skillery-feedback`); the fix is to tune the rule or move it to `report-only` |
| A suppression without a reason, bare `# nosemgrep` included | Pass 2 of `check-semgrep` | Add the reason |
| The shared checks flood an existing project | The first run of each target | The adoption order of D-13: one target per pull request |
| An external source disappears, or its licence changes at a new commit | `external_sources.py` exits 1; the review of a commit bump | The pinned commit keeps working while the repository exists; remove or replace the entry by PR |
| A tester report on a Python stage without the properties table | The lead reads it (D-9) | Return it as incomplete |
| The tester is dispatched on a stage without Python | The brief | It says so and tests by hand |
| The tester's property tests fail on import in skillery's CI | CI is red on `hypothesis` | `pytest.importorskip("hypothesis")` at the top of the test module |
| `lint-imports` fails on a top-level module no layer lists | The contract's own message, naming the module | List it as a layer, or in `exhaustive_ignores` with a decision comment |
| `.importlinter` is missing | `check_contracts.py` exits 2 with a message | `check-layout` and `lint-imports` already fail on it |
| The pin in `Makefile.tmpl` is stale after a version bump | The version-sync gate (TC-11); `validate.yml`'s diff | `make bundles` |
| A changed skill passes 650 lines | `skill_too_long` | Move detail to a reference |
| An edited skill's bundle copy is stale | `bundle_gates` | `make bundles` |
| *Added 2026-12-03 (re-shape, D-49 to D-60):* | | |
| The tester names an existing test as proving an invariant, and the test does not assert it | The checker, reading the stage against the brief, which asks for the test and its assert (D-53) | An unmet item: the developer chooses a fix now as a `D-n` (one fixer writes the property) or an issue (`stage-loop.md` step 5); RISK-13 |
| The tester ran right after the riskiest task and wrote a property; a later task's builder then wrote a test for the same invariant | The sort in step 4 (D-56) | The property is deleted with "already proven by `<test>`", unless it failed first for an accepted finding |
| A builder's report names no scenario, row or branch per test (rule 22) | The lead's reading of the report | Returned for the missing field (T1); no test re-runs |
| Rule 22 read as "fewer tests than scenarios" | `bdd-gherkin`'s traceability check (`CHK-10`): a scenario without a test | Write the missing test; the rule's floor is one test per scenario, row or branch |
| Two rules of a rule table that look alike fail through different branches and share one negative case (narrowed rule 8) | Review (L2) or a defect later | Add the negative case for the second branch; accepted as review-only (rule 8's value) |
| The "Checked by" collector reads items 1 to 16 only and misses rules 17 to 22 | TC-04's live case on the real checklist | The collector reads every numbered item (D-52) |
| Rule 22 has no "Checked by" value when stage 2's pull request opens | TC-04 in `make validate` | Write `review only, it needs the PLAN's rows` (D-54) |
| `cosmic-python` passes 24,576 bytes after task 1.12 or stage 2 | `prose_budget` in `make lint` | An equal cut inside the skill in the same pull request; if none without losing a house rule, the builder stops, the lead asks the owner at that PR, and the values move to a data file under `quality/` on the owner's word (D-52, D-61) |
| `project-setup` passes 24,576 bytes after task 3.3's sentence | `prose_budget` | An equal cut inside `project-setup`, never the rule `test-gate-ladder` DD-4 restored; no `over_budget` entry (D-57) |
| Pinning Schemathesis in the `test` group breaks `uv lock` on a scaffold (as mutmut did with `linkml`) | `uv lock` in task 2.5 | The builder stops and reports; the lead asks the owner, recommending Hypothesis alone in the template and Schemathesis added by a project that has an OpenAPI contract |
| On a PLAN without `## Invariants`, the tester reads "per error-matrix row" across the whole matrix, not the stage's rows | The lead, writing the brief | The brief's *Read* names the stage's error-matrix rows (D-58) |
| Rule 22 and "rules 1-22" break `tests/test_test_suite_care.py` (T-11 expects rules 1 to 21 and a cap of 21; T-15 expects "rules 1-21") | `make validate` red on T-11 or T-15 | Tasks 2.5 and 2.6 update T-11 (range 1 to 22, 22 in the *Sources* tuple, cap 22) and T-15 ("rules 1-22") in the same pull request (D-54) |
| A stage 2 rule text drifts from the wording a scenario of the MODIFIED checklist requirement needs | TC-15 | Restore the phrase or update TC-15 with the scenario |
| EPIC C's invariants trace looks for a new property per invariant and finds an existing test named instead | C's task 2.11, if run after this EPIC's stage 2 (under D-62 its first run comes before) | The report's row names the test; the trace reads the row (D-59); RISK-14 |

## Risks / Trade-offs

- **RISK-1** External sources change or relicense (DEC-13). Likelihood medium, impact medium.
  Mitigated: commit pins, a licence per entry, a new approval on every bump.
- **RISK-2** Noise makes teams ignore the checks (DEC-13). Likelihood high for the two
  free-string rules, impact high. Mitigated: they ship report-only; five gating rules only, each
  with a near-miss fixture; suppressions need a reason; the adoption order of D-13.
- **RISK-3** A rule rots unseen, because skillery's CI never runs Semgrep (DEC-12). Likelihood low,
  impact medium. Accepted with DEC-12; the local `make validate` before each PR and IT-04 at each
  stage catch it.
- **RISK-4** *(moot, D-35)* Nobody picks up the mutation results (DEC-13, Q-11). The weekly
  runs are dropped, so there are no results to pick up.
- **RISK-5** A tool does not support a project's platform or Python (Semgrep on a new Python,
  no binary for an architecture). Likelihood medium, impact medium.
  Mitigated: pinned versions verified by IT-04 on the template's Python; the error names the tool;
  a project may drop one target from `check-quality` with a recorded decision.
- **RISK-6** A's matrix lands differently from its PLAN. Likelihood medium, impact low. Mitigated:
  D-12 and the first task of each stage.
- **RISK-7** checkmake's `required` key is undocumented and may change. Likelihood low, impact low.
  Mitigated: the pinned version; IT-03 fails on an upgrade that drops it.
- **RISK-8** *(moved, D-30)* The cost of a tester at MEDIUM is no longer a risk of this EPIC: the
  range and its condition are delivered by `delivery-process-and-tools` (its DEC-3).
- **RISK-9** `S113` misses `requests.Session` calls. Accepted by the developer (Q-21); recorded on
  issue #215.
- **RISK-10** The script copies in projects drift from the templates. Likelihood high over time,
  impact low. Accepted by the developer (Q-23); the modernisation guide names the upgrade.
- **RISK-11** A fact verified on a fixture fails on a real scaffold. Likelihood medium (it happened
  four times in the attack), impact high. Mitigated: every template change is run on a scaffold
  before its stage PR (IT-04, IT-06, task 3.3).
- **RISK-12** *(2026-12-03)* `cosmic-python` has no room: 1,979 bytes free against about 4.1 KB
  owed by task 1.12 and stage 2 (D-52). Likelihood high, impact medium (stage 2 waits).
  Mitigated by D-47's order: an equal cut in each pull request first; the data-file switch of
  D-61, asked of the owner by the lead at that PR, only if a house rule would go.
- **RISK-13** *(2026-12-03)* The tester names an existing test as proof to avoid writing one, or
  misjudges what a test asserts, and an invariant is left unproven. Likelihood medium, impact
  medium. Mitigated: the brief asks for the test and its assert, a claim the checker can read;
  proof 2 (D-58) shows the behaviour once. Accepted beyond that: under the floor a missing
  property is not re-written in the same stage.
- **RISK-14** *(2026-12-03)* EPIC C's invariants trace (its DEC-5, task 2.11) was written when the
  tester wrote a property for every invariant; after D-53 some invariants point to an existing
  test. Likelihood medium, impact low. Mitigated: the report has a row per invariant (D-59);
  C's planner is told through the lead.
- **RISK-15** *(2026-12-03)* The review-economy EPIC is not shaped yet, so #389's item 8 (L2 flags
  excess tests) and any per-EPIC contract judgement have no owner in the meantime. Likelihood
  medium, impact low. Accepted by the owner's decision (DEC-16, DEC-17); recorded on #389 and #391
  when stages 2 and 3 merge; the grooming bullet of `architecture-guardrails.md` stays (D-57).
- **RISK-16** *(2026-12-03)* Open issue #366 (test guards in the builder brief) or another change
  edits the builder card, the tester brief or the sort while stage 2 is open. Likelihood low,
  impact low. Mitigated: stage 2 does not edit the builder card (No-go); task 2.1 re-reads the
  tester brief, the sort and the checklist on current `develop` before editing.
- **Trade-off:** `.quality/` is fetched, not vendored (DEC-5): a fresh clone needs the network once.

## Attack record

A fresh subagent attacked the first draft (commit 8c94c03) on 2026-11-14, with experiments on a
project scaffolded by `scaffold.sh`. Findings and where they went:

| Id | Finding | Folded into |
|---|---|---|
| F-1 | ls-lint cannot require a named file, cannot join two rules, fails on kebab-case and dot folders | Q-24; D-5 rewritten; tool facts; anti-patterns; IT-02 |
| F-2 | mutmut and `linkml` do not lock together | Moot: mutmut is dropped (D-35) |
| F-3 | `exhaustive` is red on the scaffold's own `commons` and `__main__` | D-11's layer list; task 3.3 on real scaffolds |
| F-4 | The new targets never ran in the project's CI | D-4 (three steps) |
| F-5 | `scaffold.sh` renders a fixed file list; pre-commit `rev`; the template table | D-2, D-4; tasks 1.5, 1.13 |
| F-6 | A bare `# nosemgrep` suppresses the rule that looks for it | D-6 (own pass, `--disable-nosem`); IT-04 |
| F-7 | A commit id in the results makes every week a new diff | Moot (D-35) |
| F-8 | Tool versions and checksums in two places | Dissolved by Q-23: both live in the project (D-4) |
| F-9 | The specs contradicted the allow-listed rule; checklist items have no ids | D-3 (message forms), D-6 (own folder); both spec requirements |
| F-10 | Moving the probe fixtures breaks this file's link | Copy, not move (anti-patterns, task 1.5) |
| F-11 | `dependencies.yaml` entries owed | D-8, D-13; task 1.4 |
| F-12 | Hypothesis tests have no home in skillery; the installed brief may be old | D-8, D-13 (proof 2) |
| F-13 | No adoption path beyond Ruff | D-13 *Existing projects*; task 1.13, 3.3 |
| F-14 | The pin on `develop` names a tag without the content until the release | D-4 |
| F-15 | IT-05 contradicted the error matrix | IT-05 |
| F-16 | The stats file needs `export-cicd-stats`; the budget flag | Moot (D-35) |
| F-17 | No `timeout` on macOS; bare `python` | D-4 (`python3`); the `timeout` part is moot (D-35) |
| F-18 | Hard-coded `develop`; inline `git` and `gh`; `concurrency` | Moot (D-35) |
| F-19 | `CLAUDE.md` line 4; a sentence that does not exist; `validate.yml`'s diff list | D-13, D-4 |
| F-20 | No MEDIUM example exists in `stage-loop.md` | D-9 |
| F-21 | ls-lint as a checker; scripts in `quality/`; `ci-cd-delivery`; existing gates unnamed | D-3 (grammar), Q-23, Non-Goals |
| F-22 | The SPARQL draft flags an English sentence | Worked example; anti-patterns |

**Clarity gate, run 1 (independent scorer, on commit c64e432): 8.8/10, FAIL.** Twelve of thirteen
items passed. Gaps folded in:

| Gap | Fix |
|---|---|
| G1 | The `AP-IO-IN-MODELS` contract had no package list and no test → the contract block in D-3; IT-04; task 1.6 |
| G2 | "D-2's steps" for Ruff adoption did not exist → the four steps under D-13 |
| G3 | The L3 judgement had no test → three scenarios in `code-reviewer.feature` (D-11, D-13, task 3.4) |
| G4 | The first-assignment table did not follow the grammar; review-only rows had no reason → the shorthand note, two full examples, the reasons table (D-3) |
| G5 | `external_sources.py`'s commands, the tool versions and the binaries' sources were unstated → D-7, D-4 |
| G6 | The doc-only archetype → Non-Goals |
| G7 | Two tester scenarios had no test → four scenarios (D-9, task 2.2) |
| G8 | Same survivors with an open bot PR; the bot's identity → moot (D-35) |
| G9 | IT-04 missed three spec scenarios → IT-04 |
| Item 12 | Files named without a path → the table *Files this plan names by short name* |

**Clarity gate, run 2 (a second independent scorer, on commit 2f3898c): 9.0/10, PASS**, all
thirteen items, with no margin. Its ten recommendations were folded in afterwards and not
re-scored: a row per Semgrep rule and the report-only form (D-3); three dispatches in IT-06; the
README completed and tested (task 1.16, TC-02); the checksum line and platform mapping (D-4); the
stale-pull-request case and the script's inputs (D-10); "the default branch" in the mutation
requirement; what the Gherkin scenarios prove (task 2.4); the new entry in the L1 lens (task 1.7).
Three of them (three dispatches, the stale pull request, the mutation requirement) concerned the
weekly runs and went with them (D-35).

**Revised after the gate, not gated again (2026-11-14).** D-28 and D-29, under § Delivery
decisions, were added by owner decision after run 2. No clarity-gate run followed: the owner
wants at most two gate runs on any re-gate
([`cross-check-test-epics.md`](../archive/2026-11-16-delivery-retrospective/inputs/cross-check-test-epics.md),
decisions 3, 4 and 7).

**Revised after the gate, not gated again (2026-11-15).** D-30 to D-34, under § Delivery
decisions, were added when the open EPICs were read against the three refactoring EPICs and the
owner settled the result
([`reassessment-2026-11-15.md`](../archive/2026-11-16-delivery-process-and-tools/inputs/reassessment-2026-11-15.md),
S-1, S-6, S-9, S-10 and its order). No clarity-gate run followed (S-10). The texts they supersede
above are corrected in place and name the decision. *Extended the same day:* D-35 drops the weekly
mutation runs (tasks 3.5 and 3.6) and withdraws D-25, and settles that the tool entries of
`dependencies.yaml` stay in this EPIC, on the owner's answers recorded in the same file ("Candidate
drops" and "Questions the revisions left open"). No clarity-gate run followed.

**Revised after the gate, not gated again (2026-11-16).** D-42 to D-46, under § Delivery
decisions, reconcile the open tasks with the lean skills on `develop` after `lean-skills` was
archived. No clarity-gate run followed (S-10).

**Attack of the re-shape (2026-12-03).** The planner attacked the re-derived stages 2 and 3
itself (it ran as a subagent and could not dispatch one, so P-0006's attacker subagent at LARGE
and above was not used; the independent gate scorer follows). Counterexamples and where they went
(ids `AT-`, apart from D-12's `A-` rows):

| Id | Input, state or order under which it fails | Folded into |
|---|---|---|
| AT-1 | The tester names any test as proof to skip work | Brief asks for the test and its assert (D-53); error-matrix row; RISK-13 |
| AT-2 | At LARGE the tester runs after the riskiest task, before later builders write their tests, so its property and a later builder test duplicate | The sort deletes the property (D-56); error-matrix row |
| AT-3 | Rule 22 asks the builder's report for coverage per test, but the builder card's report line does not name it | T1 applies (a field the standing rules ask for); error-matrix row. The card is not edited (No-go) |
| AT-4 | Rule 10 ("a property instead of the examples") against rule 22 ("one test per scenario"): a scenario holding an invariant | Checked, holds: a property is a test, and the feature test of rule 15 runs real code at a higher tier (rule 19). Rule 10 says how to write, not what to delete (D-54) |
| AT-5 | The narrowed rule 8 hides a second failure branch | Error-matrix row; rule 8 stays review-only |
| AT-6 | `test-suite-care`'s `waste.md` restates the old rule 8 and would contradict the new one | D-54 edits that clause to a citation |
| AT-7 | The collector reads items 1 to 16; the checklist has 21, then 22 | D-52; error-matrix row |
| AT-8 | `cosmic-python` has 1,979 bytes, not 3,900 | D-52; RISK-12; Q-26 |
| AT-9 | A Schemathesis pin breaks the lock on a scaffold | Error-matrix row (task 2.5) |
| AT-10 | On this EPIC's own stage 3 (no `## Invariants`), "per error-matrix row" means thirty rows | D-58: the brief names the stage's rows; error-matrix row |
| AT-11 | C's invariants trace expects a new property per invariant | D-59; RISK-14 |
| AT-12 | DEC-17's "no file of `meaningfy-code-review`" against open task 1.7's L1 line | D-51; Q-25 |

The assumption which, if false, sinks stage 2: **the builders' tests are traceable to the
scenario, row or branch they cover.** If they are not, the tester cannot tell what is already
proven and the sort cannot judge "no kept test proves it", so the counterweight has nothing to
weigh. Rule 15 (feature tests name their scenario) and rule 22 (the builder's report names each
test's case) make it true for new work; on an old suite without them the tester falls back to
writing the property, which is today's behaviour, so the failure is a lost saving, not a lost
check.

## Delivery decisions

Recorded 2026-11-14, when the five changes of the test strategy work were read against each other
and against A as delivered. These override the decisions above where they differ.

- **D-14 A is delivered (corrects the header note, D-12's first sentence and error-matrix
  row 1).** EPIC A was merged and archived on 2026-11-14. Its skill is `skills/test-strategy/`
  and its live spec is `openspec/specs/test-strategy/spec.md`. The note "while A is being
  delivered" at the top of this file is history. Each stage still opens with its [A] task, since
  C, D and E also edit A's files.
- **D-15 The re-check of D-12 against A as delivered (corrects D-12, the Context note on the
  navigator and the `test-strategy` spec delta).** Read on 2026-11-14:
  - A-1 holds. The family files have the columns Question, Check, Technique owner, Tool, Moment,
    Decided by, Status. A gap for this EPIC is written `gap → B`.
  - A-2. The inventory ends at `CHK-144`. The draft's ids were renumbered: Hypothesis is `CHK-5`
    (`software.md` line 42, already `exists`), the tester brief is `CHK-17` (line 44, `exists`)
    and L3 is `CHK-82`. Every new row takes the next free id at delivery. No PLAN owns a number,
    because C, D and E add rows too.
  - A-3. Four rows are `gap → B`, all in `skills/test-strategy/references/software.md`:

    | Line | Question | Check as A wrote it | Technique owner | Filled in | Id |
    |---|---|---|---|---|---|
    | 33 | `VER` | static rules for every catalogue entry (Ruff, Semgrep, "Checked by") | `cosmic-python` | Stage 1, task 1.14 | next free ids at delivery, one per new row |
    | 34 | `VER` | the import-contract check on every PR | `project-setup` | Stage 3, task 3.7 | next free id at delivery |
    | 41 | `ADQ` | whether the tests bite (mutation testing) | `cosmic-python` | Not filled: becomes `accepted` in task 3.7 (D-35) | none |
    | 45 | `ROB` | stateful and contract-driven properties for the tester | `epic-delivery` | Stage 2, task 2.6 | next free id at delivery |

    The mutation row's technique owner is `cosmic-python`. Since D-35 the row is not filled and
    has no tool.
    The robustness gap is the tester's stateful and contract-driven methods, not Hypothesis
    itself: the `CHK-5` and `CHK-17` rows keep their ids and get new wording only.
  - The L3 row is `CHK-82` in `skills/test-strategy/references/architecture.md` (line 12), not
    in `software.md`. Task 3.7 edits that file for the per-EPIC judgement.
  - The sentence "`gap → B` rows are filled by the EPIC `harden-checks-and-tests`" in
    `software.md` (line 3) is removed by task 3.7, when the last such row is gone. *Revised
    2026-11-16 (D-45):* `lean-skills` cut that sentence; task 3.7 edits the gap legend of
    `skills/test-strategy/SKILL.md` instead.
  - A-4 holds (`tests/test_test_strategy.py`, lines 77 to 79). A-5 holds: item 6 names
    polyfactory and the checklist has 16 items. A-7 holds: all four phases have `criteria`.
  - A-6 differs: see D-16.
  - A-8 holds. The pointer lines already carry the ids these rows need (`cosmic-python`
    `VER, ADQ, ROB`; `project-setup` `VER, ADQ`; `epic-delivery` and `meaningfy-code-review`
    with `architecture.md` listed). A pointer line changes only if A's test asks for it.
  - The navigator's check of `reviews.<appetite>.tester` is at line 197 of
    `mods/navigator/lib/workflow.ts`, not line 191. The conclusion stands: no mod change.
  - Spec deltas against the live specs: the two MODIFIED requirements (`catalogue-governance`,
    `epic-delivery`) start from the live text and only add to it; the names of the ADDED
    requirements are free; no sibling change modifies the same requirements.
  - Still open in task 1.1: the stage branch is cut from current `develop`, and these
    differences are copied into the stage 1 PR.
- **D-16 The adversary asks `ROB` and `RSK` (corrects D-9's brief, D-12 row A-6 and the proposal's
  DEC-9 wording).** In A, the adversary stance asks `ROB` and `RSK`; `ADQ` belongs to the checker
  stance (`skills/test-strategy/SKILL.md`, "The five stances"). The tester's brief reads "in the
  adversary stance of `test-strategy` (`ROB`, `RSK`)". The mutation row stays an `ADQ` row,
  decided by the checker (not filled since D-35). DEC-9's choice (the tester takes the adversary stance) is unchanged.
- **D-17 TC-12 is switched on by task 3.7 (corrects the test table).** A's file exists, and the
  import-contract row stays `gap → B` until stage 3 (the mutation row becomes `accepted`, D-35). TC-12 is therefore written in
  stage 1 as skipped, with the message "switched on by task 3.7", and task 3.7 removes the skip.
- **D-18 The property tests live in their own file (corrects D-8, D-13 proof 2 and the
  error-matrix row on `importorskip`).** A module-level `pytest.importorskip("hypothesis")` skips
  the whole module, and CI installs only `pyyaml` and `pytest`. The tester's property tests go in
  `tests/test_quality_properties.py`, which opens with that line. `tests/test_quality.py` never
  imports Hypothesis, so its Python-only groups always run in CI.
- **D-19 No version number is assumed (corrects D-4's example and the fetch scenario).**
  `QUALITY_VERSION = v3.15.0` in D-4 is an example of the form only. The pin is `v` + `VERSION`
  as `make bundles` writes it. D or E stage 1 may be released before B stage 1, so no PLAN names
  the number. A release follows B stage 1, because projects fetch `quality/` at a release tag;
  until then only a hand-set ref works (task 1.15).
- **D-20 Spec corrections (completes D-1, D-4 and D-11).**
  - The pin is a fourth file `make bundles` renders. The requirement *Projects fetch the checks
    at one pin* gains a scenario for it. The live `dual-cli-distribution` spec and step 2 of
    `docs/development/releasing.md` name three; task 1.13 updates the releasing step.
  - The requirement *The quality folder holds the shared checks* no longer reads as a closed
    list: a later change may add a tool's folder (C adds `quality/vale/`).
  - *Superseded by D-57: the judgement and the `pr-review-modes` delta are removed.* The per-EPIC
    contract judgement is made by whoever takes L3 in the review set: the one
    reviewer at TINY and SMALL, the merged L3 reviewer of a small stage, the L3 reviewer
    otherwise. The `pr-review-modes` delta says so.
  - The scenario "A file that is not a check" stood in two deltas; it stays in `quality-checks`
    only.
  - The `test-strategy` requirement is a standing rule and is renamed *The software rows name
    the static, mutation and import-contract checks*; task 1.14 cites the new name. Since D-35
    it reads *The software rows name the static and import-contract checks*.
- **D-21 Issues (completes D-2 and RISK-4).** Task 1.16 closes issue #215 with a comment naming
  the Ruff codes and the Semgrep rule that cover its four cases (tasks 1.5 and 1.7). RISK-4,
  "nobody picks up the mutation results", was the revisit trigger of issue #211 (a tester or
  critic agent for standalone use); RISK-4 is moot since D-35, and #211 keeps no trigger from
  this EPIC.
- **D-22 The cost of the new checks is measured (completes IT-04).** Task 1.15 records the wall
  time of `make check-quality` on the scaffold, with a warm `.quality/`, in the stage PR and in
  `evidence/`.
- **D-23 If E stage 1 lands first (completes D-8).** `requirements-quality.txt` may then already
  hold pytest-xdist, coverage and pytest-cov (`test-suite-care` D-28). Task 1.4 keeps them.
  Tasks 1.12 and 2.4 already carry E's other two lines.
- **D-24 A stronger proof for the tester** *(proposed, the owner confirms at scenario
  sign-off)* **(would correct D-13 proof 2).** Proof 2 only shows that a report lists properties.
  The owner's complaint was "just an implementer with extra prompts" (`inputs/qa.md`, Q-2).
  Proposal: on one seeded stage, run the old brief once and the new brief once, and compare what
  each found in `evidence/tester-report.md`.
- **D-25 A reader for the weekly results** *(withdrawn 2026-11-15, D-35; it was never
  confirmed)*. It proposed that, in the Prepare step of `epic-delivery`, the lead reads
  `tests/mutmut-results/` for the files the stage touches. The results are no longer produced.
- **D-26 Vocabulary against A (corrects wording in D-1, D-3 and the proposal).** A's terms are
  stance, check, technique owner, tool and the status `accepted`. This PLAN uses "checker" for
  a tool (DEC-2, D-3), where A's checker is a stance; "item" for a checklist rule; and an
  artifact type named "Check", while every `CHK` row is a check. New text in tasks, specs and
  skills writes "the tool that checks" and "rule". The requirement name *Every catalogued rule
  names its checker* and the column name "Checked by" are kept as signed off. The type's name
  *(proposed, the owner confirms at scenario sign-off)*: rename the sixth type so it does not
  share the word with A's rows, for example "Quality rule".
- **D-27 Test ids (completes the test table).** `TC-01` to `TC-13` and `IT-01` to `IT-07` are
  this PLAN's ids. C's tests in `tests/test_quality.py` (its `TC-9` to `TC-12`, `IT-1` to
  `IT-4`) are C's own, and C prefixes them where a test name or comment could be confused.

Revised 2026-11-14 by owner decision, after the gate. The session measurements were compared with
this EPIC and the owner decided on the result
([`cross-check-test-epics.md`](../archive/2026-11-16-delivery-retrospective/inputs/cross-check-test-epics.md),
decisions 3, 4 and 7). The clarity gate was not run again on these entries.

- **D-28 At MEDIUM the tester runs on a condition** *(moved on 2026-11-15 to
  `delivery-process-and-tools` DEC-3, which defines the condition once and delivers it; kept
  here as history and delivers nothing, see D-30)* **(corrects D-9 *Range*, RISK-8 and the
  error-matrix row "A MEDIUM EPIC's lead skips the tester"; proposal DEC-9 as revised).** Reason:
  review and verification are 53% of all subagents and nothing records what a round found
  (findings F-7, R-5); a tester on every MEDIUM stage adds a dispatch where it has nothing to
  state.
  - *The condition.* At MEDIUM the tester runs on a stage when both hold: the stage changed
    code, and the PLAN names an invariant for that code (a row of its `## Invariants` section
    with a write path in the stage's diff). A PLAN with no such section, or with "None", names
    none, so its MEDIUM stages get no tester, as today. The lead judges both in Prepare.
  - *Why this condition.* The brief already tells a tester on a stage without Python code to
    say so and test by hand (D-9), and the tester writes one property per row of `## Invariants`
    (task 2.4). A stage that fails either half gives the tester no property to state.
    Considered and not taken: "the stage changed Python code" alone, which would dispatch a
    tester on every code stage, with or without a property to hold.
  - *Where it is stated.* Still one field: `reviews.MEDIUM.tester` becomes "Adversarial tester,
    when the stage changed code and the PLAN names an invariant for it", in the way
    `reviews.LARGE.ux.wording` already carries "when screens changed". The navigator reads the
    field as wording and counts no tester (`mods/navigator/lib/dispatch.ts`), so no mod change.
  - *LARGE and above are unchanged:* the tester runs on every stage there, as the live
    requirement has it. Whether the condition should also hold from LARGE up is the owner's to
    say; it would change live behaviour this EPIC does not touch (anti-pattern row "Change
    `reviews.MEDIUM.tester` only").
  - *What follows.* RISK-8 reads: the tester at MEDIUM costs one more dispatch on each stage
    that meets the condition; accepted with DEC-9. The error-matrix row reads: a MEDIUM lead
    skips the tester on a stage that meets the condition; the checker reads the review set; a
    finding. The `epic-delivery` delta, the MEDIUM row and scenario of task 2.2, task 2.3 and
    the CHANGELOG line of task 2.7 carry the condition. The scenarios the developer signed off
    in task 1.0 and that changed here are signed off again in task 2.1.
- **D-29 One result line for the tester, a reviewer and the checker** *(moved verbatim on
  2026-11-15 to `delivery-process-and-tools` DEC-18, now the one definition of the line; kept
  here as history and delivers nothing, see D-30)* **(adds to D-9 *Brief* and
  *Report check*).** Reason: the outcome of a review round is traced nowhere, so its value
  cannot be measured (findings F-7, F-15, R-9). This is the one definition of the line;
  `test-suite-care` (its D-35) and any later change point here and define none.
  - *The line* is the last line of the report, one per dispatch, in this form *(confirmed
    by the owner on 2026-11-14)*:

    ```text
    result: stage=<s> role=tester tests=<n> failed-first=<n> findings=<n> accepted=<n|->
    result: stage=<s> role=reviewer lens=<L1+L2> findings=<n> accepted=<n|->
    result: stage=<s> role=checker verdict=<pass|fail> findings=<n> accepted=<n|->
    ```

    `tests` is the number of tests written, `failed-first` the number that failed on their
    first run, `findings` the number reported, `accepted` the number the lead accepted.
  - *Who writes it.* The worker ends its report with the line and `accepted=-`, since it cannot
    know the lead's decision. In step 4 the lead writes each line again with the number
    accepted, in the stage's pull request. One form, two moments; a script reads either.
  - *Where it lives.* `references/team-and-briefs.md`, once under *What every brief names*, and
    named in the Report line of the tester's, the reviewer's and the checker's brief (task
    2.4). The lead returns a report without the line as incomplete, as for the properties
    table. The `epic-delivery` delta carries the requirement *A challenge or check result ends
    in one line*.

Revised 2026-11-15 by owner decision, after the gate. The open EPICs were read against the three
refactoring EPICs: R1 `lean-skills`, R2 `orchestrate-external-skills` and R3
[`delivery-process-and-tools`](../archive/2026-11-16-delivery-process-and-tools/proposal.md). What the owner settled
is in [`reassessment-2026-11-15.md`](../archive/2026-11-16-delivery-process-and-tools/inputs/reassessment-2026-11-15.md)
(S-1 to S-10 and the order). The clarity gate was not run again on these entries (S-10).

- **D-30 The tester's condition and the result line are delivered by R3 (S-6; corrects D-9
  *Range*, D-28, D-29, RISK-8, the error matrix, the anti-pattern row on the workflow file, the
  `epic-delivery` delta, tasks 2.1 to 2.4, 2.6 and 2.7, and proposal DEC-9).** R3 owns every
  change to the stage loop of `epic-delivery` and to the review sets.
  - *Moved.* The condition of D-28 is R3 DEC-3, which holds it at every appetite. The result
    line of D-29 is R3 DEC-18, with the same three forms. D-28 and D-29 stay above as history
    and deliver nothing.
  - *Removed from this change.* The MODIFIED requirement *The loop scales with the appetite*
    and the ADDED requirement *A challenge or check result ends in one line*, with their
    scenarios; task 2.3; the MEDIUM row of `tests/features/epic-delivery.feature` and the four
    scenarios of the condition and the line in task 2.2; the error-matrix row "A MEDIUM EPIC's
    lead skips the tester"; RISK-8; the condition and the line in the CHANGELOG line of
    task 2.7. This EPIC edits no field of `epic-delivery.workflow.json`, so stage 2 no longer
    runs `make mods`.
  - *Kept, because it only uses them.* The tester's brief (D-9) is replaced in stage 2 and its
    Report line keeps the result line as R3 wrote it; the brief cites R3 DEC-18 and defines
    nothing of the line. The properties the tester writes still come from the PLAN's
    `## Invariants` section (task 2.4), the same rows R3's condition reads.
  - *Other edits to `epic-delivery`, read against R3 DEC-3, DEC-4 and DEC-5.*

    | Edit of this EPIC | Verdict | Why |
    |---|---|---|
    | The tester's brief: stance, method, report fields (D-9, D-16; task 2.4) | Kept | It says how the tester works, not when it runs (DEC-3), how findings become fixes (DEC-4) or which set a stage takes (DEC-5) |
    | The tester's row of the check ledger: a Python-stage report without a properties table is incomplete (D-9; task 2.4) | Kept | A rule on what the report holds; it is added to the row as R3 left it and changes no step of the loop |
    | The reviewer's brief and the ledger row name the last build stage for the contract judgement (D-11; task 3.4; *superseded by D-57: removed*) | Kept | It gives one lens a moment and changes no review set. Under DEC-5 a MEDIUM stage takes the small set by default; D-20 already gives the judgement to whoever takes L3 |
    | `reviews.MEDIUM.tester` and the MEDIUM row of the feature file (D-9, D-28; tasks 2.2, 2.3) | Dropped | R3's (DEC-3, DEC-5) |
    | The sentence of `working-with-agents.md` on the tester's range (D-9; task 2.4) | Kept as a check | Repointed only if R3 left it untrue |
    | D-25, proposed: the lead reads the weekly results in Prepare | Withdrawn (D-35) | It would have changed a step of the loop and added reading to the lead, against R3 DEC-7; the results are no longer produced |

  - *Order.* Stage 2 starts only when R3 is merged, and writes on R3's text (D-34).
  - *Open for the owner.* DEC-9 of this EPIC moved the tester's range from LARGE to MEDIUM. R3
    DEC-3 says "at every appetite", and its rabbit-hole says the condition must not add a tester
    where the review set names none; the live MEDIUM set names none. This PLAN assumes R3 writes
    the tester into the MEDIUM set with the condition, as D-28 did, and no longer writes the
    cell itself. If R3's PLAN reads DEC-3 otherwise, the methods of stage 2 still hold and the
    tester keeps its live range.
- **D-31 The ten clean-code and SOLID bullets stay, each tied to its check (S-1; confirms D-3).**
  R1 would have removed the bullets as restated general knowledge. The owner settled that they
  stay, as short catalogue entries each tied to its check. D-3's "Checked by" value on every
  one of the ten is therefore kept, with its place in the first-assignment table and the
  reasons table, and TC-04 and TC-05 keep failing on a bullet without a value. R1's pilot on
  `cosmic-python` may shorten a bullet or move the ten into a catalogue table; it keeps all ten
  and their values. The value takes the form of the place it is in: the suffix on a bullet, the
  column in a table (D-3 has both). This EPIC mints no id for them (DEC-3).
- **D-32 No example code is copied into a skill (S-9; corrects D-9 *Technique* and task 2.5).**
  The worked stateful test and the worked Schemathesis test are not added to
  `example-testing-patterns.md`, and this EPIC no longer touches that file. This PLAN names no
  real project file that holds such a test, so there is no link to put in their place. What is
  lost: a shape an agent could copy for a `RuleBasedStateMachine` and for a Schemathesis test.
  What remains: checklist item 10 names both methods, their calls and when each fits, and the
  tester's report shows the properties. When a Meaningfy project holds such a test, the page of
  worked examples that R1 plans (its DEC-7) is the place for the link. Item 10 itself is cut to
  the house rule (D-33).
- **D-33 The new skill prose is sorted by the lean rule before it is written (S-9; narrows D-13
  rows *`project-setup` references* and *Existing projects*, D-9 and D-11; D-10 is dropped, D-35).** A check
  becomes a tool or a template and costs no context; a Meaningfy house rule stays, short;
  general knowledge is not written. The builder writes only what the last column names, within
  the sizes R1's standard sets.

    | New prose | Sort | What is written |
    |---|---|---|
    | "Checked by" values on the catalogue tables, the 16 checklist items and the ten bullets (D-3, D-31) | House rule, tied to a check | The value only, a few words per entry |
    | The entry `AP-SPARQL-FROM-STRINGS` and its id in the L1 region of `meaningfy-code-review` (task 1.7; *the lens id superseded by D-51*) | House rule | One catalogue row; one id in the lens row |
    | `config-files.md` § Ruff: the wider selection (D-2) | Check | Nothing new in prose: the codes and the reason for each are comments in `ruff.toml.tmpl`; the section points to the template |
    | `config-files.md` *Suppressions* (D-6) | House rule | The convention in two or three lines; the Semgrep rule checks it |
    | `config-files.md` template table (D-4) | House rule | One row per new template |
    | `decisions.md`: the D4 selection (D-2) | House rule | One line |
    | `ci-and-infra.md`: the cache step and the three target steps (D-4) | Check | A pointer only: they are `ci.yaml.tmpl` |
    | `layout.md`: `.quality/`, `scripts/quality/` (D-13) | House rule | One line per folder. The supported platforms are printed by the targets and are not written |
    | `checklists.md` (D-13) | Check | One line naming `make check-quality`, or none |
    | `modernizing-existing-projects.md`, *Adopting the shared checks* (D-13) | House rule, in part | The order (one target per pull request, the three groups of Ruff codes), the rule for more than 50 findings, "never `--add-noqa`" and "copy the newer script templates": about six lines. Step 2 (`ruff check --statistics`, then fix) is general knowledge and is not written |
    | `architecture-guardrails.md` § grooming (D-11; *superseded by D-57: the bullet stays, one sentence added*) | Check | The section shrinks to a pointer to `check_contracts.py` and to the L3 judgement; the script's messages state the rule |
    | The tester's brief and its ledger clause (D-9, D-16) | House rule | The brief replaces the old one at about the same size; one clause in the ledger row |
    | Checklist item 10 (D-9) | House rule, in part | Which method fits when, with the names of the calls: about three lines. Which invariants to look for and the `ci` profile are general knowledge or tool behaviour and are not written |
    | The stateful and the Schemathesis example (D-9) | Example code | Dropped (D-32) |
    | The L3 contract judgement in `meaningfy-code-review`, the reviewer's brief and the ledger row (D-11; *superseded by D-57: not written*) | House rule | The three things judged, once, in the lens; the brief and the ledger name the moment and point to it |
    | The rows of `test-strategy`'s inventory and family files (D-12, D-15) | House rule (a register) | One row per check, no prose |

  `quality/README.md`, `docs/development/quality.md`, `governance.md`, `AGENTS.md` and the other
  documents are not skill prose and are written as planned; the lines added to `AGENTS.md` stay
  within the size budget R3 sets for that file (its DEC-12).
- **D-34 Stage 1 has a tool side and a prose side; the order among the open EPICs (replaces the
  waves of 14 November; corrects D-12's first sentence, D-23, the stage table, D-8 and the
  proposal's *Order*).** The order the owner settled on 2026-11-15 replaces the order of
  14 November (B1, B2, then C and E1, then B3), which now holds only inside the test EPICs.
  - *The tool side of stage 1* adds no skill prose: the Quality check type and `quality/` with its
    README, the lint and its tests, the Ruff selection and its fixtures, the contract of task
    1.6, the eight Semgrep rules, ls-lint, checkmake, the manifest, the templates, `scaffold.sh`,
    the pin, the documents outside `skills/`, and the scaffold runs. It needs nothing from R1,
    R2 or R3 and is its own pull request, in wave 1. The release after wave 1 carries
    `quality/` (D-19).
  - *The prose side of stage 1* is every line of stage 1 written into a skill: the "Checked by"
    values (task 1.12), the entry `AP-SPARQL-FROM-STRINGS` and its place in the L1 region
    (*superseded by D-51: not written*), the
    `project-setup` references of tasks 1.5, 1.8 and 1.13, and the `test-strategy` rows of task
    1.14, which point to the column. It is a second pull request, in wave 3, after stage 1 of R1
    (the lean standard and its lint) and after R1's pilot on `cosmic-python`, so each line is
    written once, to the lean shape, as sorted in D-33.
  - *Between the two sides.* The cases of TC-04 and TC-05 that read the live catalogue are
    written on the tool side as skipped, with the message "switched on by task 1.12", as TC-12
    is (D-17); the parser's own cases run on fixtures from the start. Proof 1 of DEC-15 is
    complete when task 1.12 removes the skips. Two rule messages point ahead until then:
    `cosmic-python:AP-SPARQL-FROM-STRINGS` and `project-setup:config-files#suppressions`. The
    id and the heading are reserved by this PLAN.
  - *The order.*

    | Wave | Of this EPIC | Needs first |
    |---|---|---|
    | 1 | Stage 1, tool side | EPIC A (delivered). Free of R1, R2 and R3; R3 and stage 1 of R1 run in the same wave, and the lines both add to `AGENTS.md` and `tools/repo_lint` are rebased |
    | 3 | Stage 1, prose side, then stage 2 | R3 merged (D-30); stage 1 of R1 and its pilot on `cosmic-python` (wave 2) |
    | 5 | Stage 3 and the closing check | C (wave 4) and stage 1 of E (wave 3); the remaining stages of R1, so that `project-setup`, `epic-delivery` and `meaningfy-code-review` are each rewritten once |

  - *What follows.* E's stage 1 is in wave 3, after the tool side, so `requirements-quality.txt`
    exists before E adds to it and the case of D-23 no longer arises for task 1.4; the lines
    reconciled with E in tasks 1.12 and 2.4 still apply, since the three run in one wave. C
    still waits for this EPIC's `quality/` and tester.
- **D-35 The weekly mutation runs are dropped; the tool entries stay here (agreed by the owner
  on 2026-11-15, from "Candidate drops" and "Questions the revisions left open" in
  [`reassessment-2026-11-15.md`](../archive/2026-11-16-delivery-process-and-tools/inputs/reassessment-2026-11-15.md);
  drops D-10, tasks 3.5 and 3.6, TC-08 and D-25; corrects D-8, D-13, D-15, D-17, D-20, RISK-4,
  proposal DEC-10 and DEC-15).** The reason: nobody is named to read the results (RISK-4 was
  accepted for that reason) and the lock conflict of mutmut with `linkml` was unresolved.
  - *Removed.* Tasks 3.5 and 3.6 (ids kept, no checkbox); D-10 (kept as a stub); TC-08; the
    mutation-related rows of the error matrix, the anti-patterns, the attack record and D-33; the
    requirement *Mutation results arrive weekly and never fail a build* of `quality-checks`
    with its five scenarios; the three dispatches of IT-06 and the bot pull request of proof 3;
    the folder `tests/mutmut-results/` and the `mutants/` ignore line; the workflow
    `ci/mutation.yml.tmpl`; the mutation script template; the `mutmut` entry of
    `dependencies.yaml` (five tool entries, not six); stage 3's mutation half, so stage 3 is the
    import-contract check and the L3 judgement only.
  - *Withdrawn.* D-25 (the lead reads the mutation results in Prepare), never confirmed.
  - *RISK-4 is moot.* There are no results to pick up.
  - *The software row.* The `ADQ` mutation row (`software.md` line 41) is not filled. Task 3.7
    sets its status to `accepted`, with the reason, so no `gap → B` row remains and TC-12 holds.
    The requirement of the `test-strategy` delta is renamed *The software rows name the static
    and import-contract checks* and says so.
  - *Settled, record only.* The tool entries this EPIC adds to `dependencies.yaml` (Semgrep,
    ls-lint, checkmake, Hypothesis, Schemathesis) are tools, not skills, so they stay in this
    EPIC and are not part of the register work of `orchestrate-external-skills`. The few lines of
    skill text that two Semgrep messages cite may be written on the tool side in wave 1.
  - *Not dropped.* The rest of the "Candidate drops" for this EPIC stays: task 1.11, tasks 1.9
    and 1.10, task 1.8, D-24, and the re-walks of tasks 2.1 and 3.1.
  - *Read elsewhere.* The optional W-8 of `test-suite-care` reads the mutation results "when the
    repository has them" (its design, D-4 and D-20). That EPIC is not edited here; with the runs
    dropped, no repository has them.

Recorded 2026-11-15 at the start of the stage 1 tool side, on the developer's answers in the
epic session.

- **D-36 The open proposals of task 1.0 are settled (completes D-24 and D-26; corrects D-1's
  type name).** The sixth artifact type is named **Quality check** (D-26 confirmed with that
  name), so it shares no bare word with A's `CHK` rows. `governance.md`, `AGENTS.md`, `CLAUDE.md`,
  `quality/README.md` and `docs/development/quality.md` use it; the folder stays `quality/`. D-24
  is confirmed: in stage 3 the old and the new tester brief each run once on one seeded stage, and
  `evidence/tester-report.md` compares what each found.
- **D-37 The tools for the local runs (the stage 1 tool side).** The builders and the lead run
  Semgrep 1.185.0, Ruff 0.17.5, ls-lint 2.3.2, checkmake 0.3.2, import-linter and Hypothesis from
  one tool folder outside the repository, the versions D-4 pins. Nothing is installed system-wide.
- **D-38 A project ships its own `.semgrepignore` (completes D-4 and D-5; found by the builder of
  the rules).** Semgrep's built-in ignore list skips `tests/` and `test/`, so without a project
  file the three test rules (`mfy-test-network-call`, `mfy-test-rdf-string-compare`,
  `mfy-test-real-sleep`) never fire. A project file replaces the built-in list. `project-setup`
  gains the template `root/dot-semgrepignore`, rendered as `.semgrepignore` for every archetype
  (like the Makefile that runs `check-semgrep`); it ignores `.quality/`, `.venv/` and
  `node_modules/` and nothing else. IT-04's case "`requests.get(url)` in a unit test is red" proves
  it.
- **D-39 What a fixture cannot show (completes D-3's rule table and D-6; tool facts).** A bare
  `# nosemgrep` cannot be a `ruleid:` case: `semgrep scan --test` honours it even with
  `--disable-nosem`. The suppression fixture tests `# nosemgrep: <other-id>`, a bare `# noqa` and
  `# noqa: <code>` without a reason; the bare `# nosemgrep` is shown red by IT-04 only, through
  pass 2. A path near miss (the same call under `tests/integration/`, the class in
  `exceptions.py`) cannot sit in a one-file fixture either; it is shown by IT-04, and each fixture
  holds a near miss of code shape instead. The exception rule matches a base named `Exception`,
  `BaseException` or ending `Error`, `Timeout` or `Warning`; its "Checked by" value on the prose
  side is written `(partial: a base with another name is reviewed)`. *Revised 2026-11-16 (D-43):*
  written `(partial: other bases are reviewed)`.
- **D-40 The review round of the tool side (five lenses and the tester on PR #246, one round,
  no P1).** Accepted, fixed in one pass:
  - *Import contract.* `domain-no-io` lists all twelve packages of D-3 (`SPARQLWrapper`,
    `fastapi`, `flask` were missing).
  - *The manifest at the project boundary.* `external_sources.py` validates every entry before use
    and exits 2 naming it: `repo` starts `https://`; `id` matches `[a-z0-9-]+`; `commit` is a
    40-hex string; each path matches `[A-Za-z0-9_./-]+` with no `..` segment and no leading `/`;
    `mode` is known. Invalid JSON or a wrong shape exits 2 with a message. A truncated or cut
    download (`EOFError`, `http.client.HTTPException`) exits 1 like any failed download. A source
    folder that exists but is empty is fetched again. One archive is downloaded once per
    `repo`+`commit`. A trailing `/` on `repo` is dropped. `manifest_problems` in the tests reports
    odd shapes instead of crashing and refuses a non-string commit.
  - *Rules.* The SPARQL rule also matches the modify form (`INSERT {…} WHERE {…}`,
    `DELETE {…} WHERE {…}`) and the graph management forms (`DROP`, `CLEAR`, `LOAD`, `CREATE`,
    `COPY`, `MOVE`, `ADD`); `+=` and `"".join(...)` stay unchecked (partial, recorded for the
    prose side). The suppression rule is case-insensitive and also catches `# ruff: noqa` and
    `# flake8: noqa` without a reason. ls-lint no longer ignores `mutants` (D-35; D-5's text is
    corrected in place).
  - *Makefile template.* `QUALITY_DIR` is the fixed relative `.quality`, the folder the script
    assumes, and every new recipe quotes its paths. `quality-tools` checks Semgrep's version, not
    only its presence, and rebuilds the virtual environment when it differs or does not run (this
    also covers a cached environment whose Python moved, so the CI cache key is unchanged).
    `quality-fetch` names a failed download apart from a ref without `quality/`; a checksum
    mismatch names tool, version and platform; `check-layout` loops over the four files and uses
    `$(TEST_PATH)`; `check-semgrep` stops when the manifest script fails.
  - *Tests.* Fixtures for `PLR0912` and `PLR0915`; IT-03 asserts the missing target is named; a
    letters-only Ruff selector covers every code it prefixes, and `ALL` covers all; the test
    reuses the script's `MODES`; one test checks that each tool version agrees across
    `Makefile.tmpl`, `tools.sha256`, `requirements-quality.txt`, `pyproject.toml.tmpl`, the
    pre-commit `rev` and `dependencies.yaml`; forward references to
    `tests/test_quality_properties.py` say "from stage 3".
  - *Repo lint.* `quality_files` refuses a `.yml` file under `quality/semgrep/`; a file counts
    as named in `quality/README.md` only by its exact path under `quality/` in backticks; an
    unreadable README is a finding, not a crash.
  - *The pin.* The version-sync gate compares the pin exactly, not by suffix.
  - *IT-04.* Two green path cases: `requests.get(url)` under `tests/integration/` and an exception
    class in `<pkg>/exceptions.py` (D-39 moved them there; the test table's IT-04 row now names
    them).
  - *Docs.* The CHANGELOG line names every new gating check in the installer's words; each fact
    about `quality/` has one home (the README says what the checks are, `quality.md` how to add
    one, `CONTRIBUTING.md` points to it); `quality.md`'s "add a tool" names
    `requirements-quality.txt` and `make skill-inventory`; D-1's type name is corrected in place.

  Rejected, with the reason:
  - Moving the `quality/` validators from `tests/test_quality.py` into `tools/` (L5): D-8 gives
    them that home; the lint and the test check different things about the same files.
  - The catalogue collector that finds an entry with no value at all (L2): it reads the catalogue
    layout that `lean-skills`' pilot will leave, which is not known yet; task 1.12 writes it when
    it switches the live cases on.
  - Enforcing `(partial: report-only)` on a report-only rule's value (L2): a review point on the
    prose side, where the values are written.
  - A table of rendered files in `bundle_gen` (L5): it works, the risk is LOW, and a fifth file is
    not planned.
  - A checksum on the skillery archive, hashed Semgrep requirements, actions pinned by commit
    (L1): D-4 lets the pin be any ref and the fetched content is rule data; the template pins its
    actions by tag throughout.
  - The pin written with `?=`, `:=` or a trailing comment, CRLF Makefiles, `.PHONY` with a comment
    (tester): the template is ours, LF and uses `=`; the tests that asked for them are removed.
  - The import-linter grammar of D-3 versus its own first-assignment row (L2): recorded for task
    1.12.
- **D-41 The prose side is split; its `project-setup` part comes first (owner decision,
  2026-11-15; narrows D-34).** The `project-setup` references of tasks 1.5, 1.8 and 1.13 need
  nothing from the `lean-skills` pilot on `cosmic-python`, and v3.15.0 already ships a rule message
  that cites `project-setup:config-files#suppressions`. They are written now, sorted by D-33, in
  their own pull request. Task 1.12, the catalogue entry and the L1 lens line of task 1.7, task
  1.14 and the rest of 1.16 still wait for the pilot, as D-34 says. Found while writing them and
  fixed in the same pull request: `layout.md` still described a Poetry `packages` table.

Revised 2026-11-16, after the gate. EPIC `lean-skills` rewrote every skill to the lean standard
([`creating-skills.md`, The lean standard](../../../docs/development/creating-skills.md#the-lean-standard))
and was archived on 2026-11-16
([`2026-11-16-lean-skills`](../archive/2026-11-16-lean-skills/design.md), D-10 and D-14 to D-18).
Each open task that edits a skill was read against the text and the size on `develop` at 7d85edd.
The clarity gate was not run again on these entries (S-10).

- **D-42 The catalogue layout the pilot left (corrects D-3's *Where* table, D-31, the D-33 row on
  "Checked by", task 1.12 and the hand-over).** `lean-skills` D-10 moved the ten clean-code and
  SOLID bullets into a fourth table of `principles-and-anti-patterns.md`, `## Clean code and SOLID`,
  with the ids `CC-NAMES`, `CC-SMALL-FUNCTIONS`, `CC-NO-MAGIC-STRINGS`, `CC-SHALLOW-NESTING`,
  `CC-EXTRACT-THRESHOLD`, `CC-SRP`, `CC-OCP`, `CC-LSP`, `CC-ISP`, `CC-DIP`. `cosmic-python/SKILL.md`
  holds no catalogue entry.
  - *The column* goes on four tables: principles, best practices, anti-patterns, clean code and
    SOLID. No suffix on a bullet is written.
  - *The first assignment* maps as before: small functions, no magic strings, names and nesting
    are their `CC-` rows; "Clean code: DRY" is `CC-EXTRACT-THRESHOLD`, review only; the five SOLID
    rows are review only.
  - *Three entries are new* since D-3: `BP-ABC-INTERFACES`, `BP-INJECT-ADAPTERS`,
    `BP-STRICT-BASE-MODEL`. Each is review only, with the SOLID reason.
  - *The checklist* still has 16 items with the same numbers and content (3, 7, 10, 11, 12 as in
    D-3). The E clause of task 1.12 still applies only if `test-suite-care` stage 1 lands first;
    on 7d85edd it has not.
  - *The collector* that D-40 put off can be written: a row of the four tables or an item 1 to 16
    without a value fails. TC-04 and TC-05 may drop `SKILL.md` from their sources.
  - *Still true for task 1.7:* the anti-patterns table takes the `AP-SPARQL-FROM-STRINGS` row, and
    the L1 row of `meaningfy-code-review` takes its id. *Superseded by D-51: the L1 row is not
    edited.*
- **D-43 `cosmic-python` has room for short values only (completes D-3 and D-33; corrects D-39's
  wording; tasks 1.7, 1.12, 2.5).** On 7d85edd the skill is 6,767 bytes of body and 13,909 of
  references: 20,676 of 24,576, so 3,900 bytes are free, and it has no `over_budget` entry. The 55
  values (39 entries, 16 items) written with D-3's full reasons come to about 4.2 KB; with the
  `AP-SPARQL-FROM-STRINGS` row and the three lines of item 10 the skill would end about 0.8 KB
  over. So each value is written short: a review-only reason of three to five words, a partial
  note of at most five. That is about 3.1 KB, or 3.6 KB with the row and item 10. The full
  reasons stay in D-3, which the skill does not need.

    | D-3 reason or note | Written in the skill |
    |---|---|
    | `PR-SURVEY-FIRST` | it leaves no trace |
    | duplication across files | duplication needs a reader |
    | where a rule or a helper belongs | placement is a judgement |
    | origin and licence | licence is not visible |
    | one concern or one layout | cohesion needs component names |
    | Clean code: names | meaning is not visible |
    | Clean code: nesting | the nesting rule is preview-only |
    | SOLID; the three new `BP-` entries | a judgement on responsibilities |
    | Checklist 1, 2, 13 | the layout is the project's |
    | Checklist 4, 5, 6 | a choice between correct options |
    | Checklist 8, 9, 16 | it needs the rule table |
    | Checklist 10 | invariants are a design judgement |
    | Checklist 14 | flakiness shows across runs |
    | Checklist 15 | `bdd-gherkin` checks it by reading |
    | names partial; exception partial | `(partial: only five banned names)`; `(partial: other bases are reviewed)` |
    | coverage partial; `PT018` partial | `(partial: per layer is reviewed)`; `(partial: messages are reviewed)` |
    | SPARQL partial (D-40) | ``(partial: `+=` and `join` are reviewed)`` |

  The builder of task 1.12 measures with `prose_budget` before the pull request; task 2.5 writes
  item 10 into what is left. If the skill is still over: no `over_budget` entry, since that needs
  an assessment. First cut within `cosmic-python` (its body is 600 bytes over the 6 KB target);
  if that is not enough, the owner chooses between moving the values to a file under `quality/`
  that TC-04 reads (S-9) and an exemption.
- **D-44 `project-setup` is at its budget (task 3.3).** On 7d85edd it is 8,315 + 16,182 = 24,497
  of 24,576 bytes: 79 free, no `over_budget` entry. The prose of task 3.3 in
  `architecture-guardrails.md` and `modernizing-existing-projects.md` is net zero or smaller over
  the skill. *Superseded by D-57: the grooming bullet stays and the L3 judgement is not pointed
  to.* The pointer to `check_contracts.py` and the L3 judgement replaces the grooming
  bullet "At a natural review point…"; step 8 of the modernizing plan names
  `make check-architecture` in place of words, with no new line. `check_contracts.py`,
  `dot-importlinter.tmpl`, `Makefile.tmpl`, `pyproject.toml.tmpl` and `scaffold.sh` are material
  and not counted. More room comes from a cut within `project-setup`, never an exemption.
- **D-45 The `gap → B` sentence moved (corrects D-15 and task 3.7).** `lean-skills` (commit
  c6406d2) cut the sentence from line 3 of `software.md`. The one statement left is the gap legend
  in `skills/test-strategy/SKILL.md` ("`gap → B` is the EPIC `harden-checks-and-tests`"). Task 3.7
  removes that clause once no `gap → B` row is left (TC-12). Lines 33, 34, 41 and 45 of
  `software.md` and `CHK-82` at line 12 of `architecture.md` hold as D-15 cites them; the
  inventory still ends at `CHK-144`. `test-strategy` is `over_budget`; the rows add no prose.
- **D-46 The other open skill tasks hold (record).** Task 1.14: the rows as D-15 cites them.
  Task 2.4: the brief under `## Adversarial tester` in `team-and-briefs.md`, the tester's ledger
  row (line 125 of `stage-loop.md`) and R3's condition in Prepare are on `develop`;
  `epic-delivery` is `over_budget` and the brief is replaced at about the same size. Task 2.5: the
  `test` group of `pyproject.toml.tmpl` has neither Hypothesis nor Schemathesis; item 10 reads as
  D-3 cites it; its size is D-43's. Task 2.6: `CHK-5`, `CHK-17` and line 45 hold. Task 3.4 (*superseded by D-57: removed*): the L3
  row is at line 75 of `meaningfy-code-review/SKILL.md`, whose body (10,765 bytes) is already over
  the advisory 6 KB target, so the judgement is one sentence in the row (D-33); the reviewer's
  brief is under `## Reviewer`, and the ledger has no L3 row of its own, so the moment goes in the
  "Review set of the appetite" row. Task 3.2 writes material only.
- **D-47 A skill with no room (owner, 2026-11-16).** Standing rule, asked in one question round:
  a planned addition to a skill at or near 24 KB is paid for in the same pull request by an equal
  cut from that skill, or the prose moves to a tool or a template (S-9). Only when neither works
  does the builder ask the owner for an `over_budget` entry. So D-43's short values are the way
  task 1.12 fits `cosmic-python`, and D-44's zero-net edit is the way task 3.3 fits
  `project-setup`; the owner is asked only if those fail.
- **D-48 B stage 1's tool side has landed.** PR #246 merged the `quality/` folder, Ruff, Semgrep
  and the Makefile template's quality targets on 2026-11-15, so the branches of other PLANs that
  read "if B stage 1 has landed" apply (for example `test-suite-care` D-21, D-27, D-28).

Re-shaped 2026-12-03 by owner decision ([`inputs/reshape-2026-12-03.md`](inputs/reshape-2026-12-03.md);
proposal DEC-16 and DEC-17). Stages 2 and 3 are re-derived on `develop` at 0deed86 and read
against the changes archived since 2026-11-16. These entries override every earlier text of this
file where they differ; the earlier texts carry a pointer here and are not rewritten.

- <a id="d-49"></a>**D-49 The re-shape (record).** The owner folded issue #389 into stage 2 (DEC-16, amending
  DEC-3) and removed the L3 once-per-EPIC contract judgement from stage 3 (DEC-17, revising
  DEC-11); #210 stays the follow-up. This is an EPIC-level re-shape, logged in the proposal's
  status, its DECs and `inputs/`; the planner did not re-open the decisions. Stage 1's done tasks
  stand; its open tasks 1.7 and 1.12 change (D-51, D-52). The scenarios this re-shape adds or
  changes are signed off again in task 2.1, alone (`epic-delivery`, Prepare). The re-derived PLAN
  is gated again by an independent scorer, at most two runs (`epic-planning` step 8), logged in
  `evidence/clarity-gate.md` after the two runs of the earlier PLAN: run 3 (8.3/10, fail; its
  eleven gaps are folded into this file, `tasks.md` and `proposal.md`) and, reading only those
  gaps, run 4.
- <a id="d-50"></a>**D-50 What the archived changes left of stage 2 (corrects D-9, D-30, D-46 and tasks 2.1 to
  2.6).** Read on 0deed86:

  | Planned in stage 2 | On `develop` now | Verdict for stage 2 |
  |---|---|---|
  | The tester's range and condition (D-28, moved by D-30) | `delivery-process-and-tools` DEC-3 and D-5; `stage-loop.md` lines 17 to 20; spec *The adversarial tester runs on its condition* | Nothing to do; the brief cites Prepare |
  | The tester after the riskiest task | `tester-after-riskiest-task` D-1 to D-3; brief line 133 "(run right after the riskiest task: that task's diff only)"; ledger row line 191 | Keep the clause and the row word for word |
  | The result line (D-29) | `delivery-process-and-tools` DEC-18; `team-and-briefs.md` item 7 | Keep; define nothing |
  | Which properties the tester writes | `test-suite-care` D-56 wrote "one property per invariant in the PLAN's `## Invariants` section, or per error-matrix row where it has none" into the brief (lines 131 to 132) | Narrowed by D-53 (#389 item 4) |
  | The report's two fields (what each test attacks; failed first) | `test-suite-care` (brief lines 133 to 136; spec *A stage's adversarial tests are distilled*) | Kept, as columns of D-53's property rows |
  | The sort in step 4 | `test-suite-care`; `stage-loop.md` lines 92 to 100 | Narrowed by D-56 (#389 item 5) |
  | The ledger clause "a Python-stage report without a properties table is incomplete" (D-9) | Not written | Moved into the brief's closing sentence (D-53); the ledger row is not edited |
  | Hypothesis, stateful tests, Schemathesis in item 10 | Not written; item 10 at lines 34 to 35 | Written by D-54 together with #389 item 3 |
  | Hypothesis and Schemathesis pins (task 2.5) | Neither in `pyproject.toml.tmpl`'s `test` group (only `.hypothesis/` in `dot-gitignore`) | Still owed |
  | `software.md` rows | `CHK-5` is line 43, `CHK-17` line 45, the `ROB` gap row line 46, the mutation row line 42; `CHK-17`'s moment still reads "once per stage, where the review set names it", untrue since DEC-3 | Task 2.6 cites the rows by id, not by line, and rewrites `CHK-17`'s moment |
  | `epic-delivery.feature` | Scenarios of the condition, the floor and the result line (lines 53 to 101) | Task 2.2's new scenarios go beside them |

  Two archived No-gos left #389 to whoever took it: `epic-delivery-test-gates` and
  `test-gate-ladder` each say "No change to how many tests are written (#389)". `test-gate-ladder`
  D-1 placed *The gate ladder* after the matrix in `software.md` to keep clear of this EPIC's rows;
  it holds.
- <a id="d-51"></a>**D-51 This EPIC edits no file of `meaningfy-code-review` (DEC-17; corrects task 1.7, D-11
  *Per EPIC*, D-12 row A-8 and its "Changed rows" sentence on L3, D-13 *Gherkin*, D-20's third
  bullet, D-30's reviewer row, D-33's two `meaningfy-code-review` rows and D-46 on task 3.4).**
  - *Stage 1.* Task 1.7 keeps the catalogue entry `AP-SPARQL-FROM-STRINGS` and drops "name it in
    the L1 lens". The owner's DEC-17 says this EPIC edits no file of the skill, and issue #391
    item 2 proposes that a lens skip catalogue entries a static check enforces, which this one is
    (a gating Semgrep rule). The L1 line goes to the review-economy EPIC with #389 item 8
    (confirmed by the owner, Q-25, D-61).
  - *Stage 3.* Task 3.4, the three scenarios in `tests/features/agents/code-reviewer.feature`,
    the L3 sentence and the reviewer-brief moment are removed (D-57).
- <a id="d-52"></a>**D-52 The "Checked by" collector reads every checklist item; the budget is short (corrects
  D-42, D-43 and task 1.12; DEC-16).**
  - *Items.* `test-suite-care` stage 1 landed (PR #298): the checklist has 21 items, and task
    1.12's E clause applies (items 17 to 21 each get a review-only value). Stage 2 adds rule 22.
    The collector of D-42 reads every numbered item of `testing-checklist.md`, not items 1 to 16,
    so rule 22 fails `make validate` until its value is written; task 2.5 writes it (D-54).
  - *Budget.* On 0deed86 `cosmic-python` is 7,364 bytes of body and 15,233 of references: 22,597
    of 24,576, so 1,979 bytes are free (measured with `tools/repo_lint`'s `_prose_size`), not
    D-43's 3,900. Task 1.12 at D-43's short form needs about 3.4 KB for 60 values (four tables,
    21 items); stage 2 (D-54) adds about 0.7 KB. Short by about 2.1 KB in all.
  - *Handling, by D-47.* Each pull request pays for its own additions with an equal cut inside
    `cosmic-python`, measured with `prose_budget` before the pull request. If the cut for task
    1.12 cannot be found without losing a house rule, the values move to a data file under
    `quality/` that TC-04 reads, on the owner's word at that PR (D-61; no `over_budget` entry). Stage 2 starts only when task 1.12 is merged, so it measures on the
    real remainder.
- <a id="d-53"></a>**D-53 The tester's brief, re-derived (replaces D-9 *Brief* and *Report check*; DEC-9, DEC-14,
  DEC-16; #389 item 4).** It replaces lines 130 to 137 of `team-and-briefs.md`. Today's brief is
  783 bytes; this one is 946 (+21%), the cost of the *Method* the old one lacks. `epic-delivery` is
  `over_budget`, so no cut is owed, and the builder keeps the brief at or under 950 bytes:

  > **Goal:** break stage `<s>` of `<id>` as the adversary of `test-strategy` (`ROB`, `RSK`): edge
  > cases, bad input, failures, limits. Tests only, never production code. **Method:** one property
  > per invariant in the PLAN's `## Invariants` section, or per error-matrix row where it has none;
  > name the test and assert that already proves it, else write one (testing checklist rules 10 and
  > 22). No Python changed: say so and try edge cases by hand. **Read:** the stage's tasks, scenarios
  > and diff range (run right after the riskiest task: that task's diff only). **Standing rules:** as
  > for the builder. **Report:** base report + a row per property and per test added: what it attacks
  > (or "none" and why), the test (new or existing), the method, failed on its first run (docstring
  > "found <defect id>" or "probe of <decision id>") + each failing test with what it shows +
  > Upstream findings and the result line, at most `<subagent_report_max_lines>` lines.

  After the brief, one sentence joins the paragraph on findings (line 139): "A report on a
  Python stage without its property rows is incomplete: the lead returns it and re-runs
  nothing." The ledger row (line 191) and every word of the condition, the riskiest task and
  the result line stay as they are. The methods are named by pointing to rule 10 (DEC-14; the
  anti-pattern "Restate the tester's methods in the brief"). The sentence of
  `docs/practice/ai-coding/working-with-agents.md` line 44, "Larger EPICs add an adversarial
  tester", is replaced by "An adversarial tester joins a stage on its condition (`epic-delivery`,
  the stage loop's Prepare)" (the lead's decision after gate run 3; task 2.4).
- <a id="d-54"></a>**D-54 The testing checklist, coverage and `test-suite-care`'s restatement (DEC-16; #389 items
  1, 2, 3 and 7; completes D-9 *Technique* and D-33's item-10 row).** In
  `skills/cosmic-python/references/testing-checklist.md`:
  - *Rule 22*, last rule of *Suite size and cost*, before the `test-suite-care` line: "Write the
    minimal necessary and sufficient set: one test per spec scenario, error-matrix row or rule
    branch, and stop; no case is added for confidence. A builder's report names, for each test
    it adds, the scenario, row or branch it covers." Its *Sources* row: `| 22 | Tests added for
    confidence | a recorded failure (issue #389) |`. Its "Checked by" value: `review only, it
    needs the PLAN's rows`.
  - *Rule 8*, narrowed: "Every rule of a rule table (a permission matrix, a validation rule set)
    gets a positive case and each distinct failure branch a negative case, in a parametrised
    table, plus a test that every rule has a row. Rules that fail through one branch share one
    negative case."
  - *Rule 10*, the methods and the counterweight together: "Property-based tests (Hypothesis)
    cover invariants: round trip, order independence, bounds; a stateful test
    (`RuleBasedStateMachine`) where behaviour depends on the order of calls; Schemathesis
    (`schema.parametrize()`, `case.call_and_validate()`) where the project has an OpenAPI
    contract. A property is written instead of the example cases of its invariant, never on top
    of them, and only where named equivalence classes cannot cover the input. CI runs them
    derandomised. Every other random generator is seeded." It says how to write, not what to
    delete: an existing example that found a defect is not removed by it.
  - *`BP-COVERAGE-PER-LAYER`* in `references/principles-and-anti-patterns.md` (line 28) gains:
    "Coverage reports gaps against the scenarios; never add a test only to raise the number." The
    80% floor stays (#389 item 7: keep the floor, change the guidance). `SKILL.md` line 43 cites
    the id and is not edited.
  - *`test-suite-care`.* `references/waste.md` line 27 restates rule 8 ("keeps rule 8's positive
    and negative row per rule"), against the live requirement that it cites rules by number and
    does not restate them. It becomes "keeps the rows rule 8 requires". #389 said this file needs
    no change; that holds only for the old rule 8.
  - *Size.* About +0.7 KB on `cosmic-python`, paid by an equal cut in the same pull request (D-52).
  - *Tests that pin the old count* (found by the clarity gate, run 3). `tests/test_test_suite_care.py`
    holds two: T-11 asserts the checklist's rule numbers are exactly `range(1, 22)` (line 480),
    that the *Sources* table has a row for 6, 14 and 17 to 21 (line 482), and that every
    "rule <n>" cited in `test-suite-care` is at most 21 (line 486); T-15 asserts "rules 1-21"
    appears twice in `software.md` and once in `inventory.md` (lines 509 to 510). Task 2.5 changes
    T-11 to `range(1, 23)`, adds 22 to the *Sources* tuple and raises the cap to 22; task 2.6
    changes T-15 to "rules 1-22" (twice in `software.md`, once in `inventory.md`). T-12 (the brief
    holds "what it attacks" and "failed on its first run", and the ledger row ends "Distilled in
    step 4") stays green with D-53's brief, unchanged.
  - *Proof of the five new scenarios* of the MODIFIED requirement *The testing checklist carries
    the rules that keep a suite small and quick*: TC-15 (TC-14 is taken by D-40's tool-version test), a textual check in the style of T-15, in
    `tests/test_quality.py`'s Python-only group (it runs in CI). The scenarios are judgements a
    test cannot run; TC-15 proves each rule is stated where the scenario needs it.
- <a id="d-55"></a>**D-55 `bdd-gherkin` (DEC-16; #389 item 6).** Its *Quality checks* list gains, after the
  `Scenario Outline` line (line 66): "- [ ] One `Examples:` row per equivalence class or boundary;
  no two rows in one class." Step 5 ("Cover edge cases explicitly") is not changed: an edge case is
  a boundary, so the two agree. 19,496 bytes are free.
- <a id="d-56"></a>**D-56 The sort keeps only what nothing else proves (DEC-16; #389 item 5).** In step 4 of
  `stage-loop.md` (line 95), "one property per invariant the tester brief names" becomes "one
  property per invariant the tester brief names that no kept test already proves (testing
  checklist rule 22)". A property that repeats a kept test is deleted with the reason "already
  proven by `<test>`". The live requirement *A stage's adversarial tests are distilled before the
  stage merges* is MODIFIED to match. `delivery-process-and-tools` DEC-17 gave the stage loop one
  owner and asked the test EPICs to edit it no more; `test-suite-care` has edited the sort since,
  and the owner's decision of 2026-12-03 names the sort. This edit changes one clause of the sort
  and no step, moment or set.
- <a id="d-57"></a>**D-57 Stage 3 without the L3 judgement (DEC-17; corrects D-11 *Per EPIC*, D-12's L3 row, D-13
  *Gherkin*, D-20's third bullet, D-30, D-33's `architecture-guardrails.md` row, D-44 and tasks
  3.3, 3.4 and 3.7).**
  - *Removed:* task 3.4 (id kept, no checkbox); the `pr-review-modes` delta, whose only
    requirement was the judgement; the update of `CHK-82` in task 3.7; the three scenarios of
    `code-reviewer.feature`.
  - *`architecture-guardrails.md` § grooming:* the bullet "At a natural review point, ask the
    developer…" stays, since no judgement replaces it until the review-economy EPIC decides. The
    first bullet gains "`make check-architecture` fails on an unlisted package or an ignored
    import without a decision comment". `project-setup` has 10 bytes free on 0deed86, and
    `test-gate-ladder` DEC-5 refuses it an `over_budget` entry, so the sentence is paid for by an
    equal cut inside `project-setup` in the same pull request (D-47). The rule `test-gate-ladder`
    DD-4 restored in `modernizing-existing-projects.md` is not a candidate.
  - *`modernizing-existing-projects.md` step 8* names `make check-architecture` in place of words,
    with no new line (D-44 holds).
  - *What judges the contracts per EPIC now:* nothing of this EPIC. The L3 lens already checks
    each touched ADR's Confirmation "by its tool where one exists", and `make check-architecture`
    is that tool on every PR. When stage 3 merges, a comment on #391 records that the per-EPIC
    judgement is the review-economy EPIC's to decide (task 3.10).
  - *Unchanged:* D-11's container form, `check_contracts.py`, the pin, the scaffold runs and
    proof 3. The import-linter pin is `2.11` today; task 3.3 raises it to the version the builder
    verifies `exhaustive` with (2.16 or later).
- <a id="d-58"></a>**D-58 Proof 2 also measures the counterweight (completes D-24 and D-13 proof 2; DEC-15,
  DEC-16).** In stage 3 the old and the new brief each run once on the same stage (D-24). "Old" is
  the brief on `develop` before stage 2 merges, kept in `evidence/tester-brief-before.md` by task
  2.1. `evidence/tester-report.md` records for each run: the properties stated, the tests written,
  the invariants it found already proven (with the test named), the tests kept after the sort, and
  the findings. Acceptance: the new brief's report has a row for every invariant or error-matrix
  row of the stage, and writes no test for one it names as already proven. No count is set as a
  target: there is no baseline to set it from. **The tester's condition for stage 3 is made
  explicit:** this EPIC's PLAN has no `## Invariants` section, so no invariant row names the
  tester (`stage-loop.md` lines 17 to 20). In Prepare the stage 3 lead records a `D-n` under
  `## Delivery decisions` asking for the tester for proof 2 (DEC-15) and writes `tester: yes,
  D-<n>` in the PR body. Both runs are deliberate: the new-brief run is the stage's tester and its
  findings go to step 4 as usual; the old-brief run exists only for the comparison, and its
  tests are deleted in the sort with the reason "proof-2 comparison run" unless one failed first
  for an accepted finding. The brief falls back to the error-matrix rows. The lead names in the brief's *Read* the rows stage 3 owns (those on
  `check_contracts.py`, `lint-imports` and a missing `.importlinter`), not the whole matrix, and
  gives both runs the same rows.
- <a id="d-59"></a>**D-59 EPIC C reads the brief (record; no edit to C).** `activity-test-profiles` DEC-5 says "B's
  brief already takes its properties from the PLAN as written", and its task 2.11 traces an
  `## Invariants` row to the tester's property. Under the owner's order (D-62) C's stage 2 runs
  **before** this EPIC's stage 2, so C's trace first meets today's brief and finds the tester's
  new property for the invariant. Any later trace, after this EPIC's stage 2, meets D-53's brief:
  the tester writes a property only where no test proves the invariant, and its report row names
  the test, new or existing. Both are read from the report: before, from the added test whose
  "what it attacks" names the invariant; after, from the invariant's row, which names a test. C's planner is told through the lead; this EPIC edits nothing of C
  (RISK-14).
- <a id="d-60"></a>**D-60 Order and hand-overs (corrects D-34's wave table for stages 2 and 3, and the proposal's
  *Order*).** `delivery-process-and-tools`, `lean-skills` and the `cosmic-python` pilot are
  archived, so nothing outside this EPIC blocks the prose side of stage 1 except Q-26. The order:
  stage 1's prose side (tasks 1.7, 1.12, 1.14, 1.16); then stage 2, which needs 1.12's collector
  and its budget (D-52); then C, which needs stages 1 and 2 (its D-16); then stage 3 and the
  closing check (D-34 unchanged). Stage 3 no longer waits for a rewrite of `meaningfy-code-review`.
  When stage 2 merges, a comment on #389 names items 1 to 7 as delivered and item 8 as handed to
  the review-economy EPIC (task 2.7); #389 is closed only if the owner agrees (Q-27).
  *The order of this entry is replaced by D-62; the #389 hand-over by D-61.*

Answered by the owner on 2026-12-03, in one round (recorded in
[`inputs/reshape-2026-12-03.md`](inputs/reshape-2026-12-03.md)).

- <a id="d-61"></a>**D-61 The owner's answers to Q-25, Q-26 and Q-27 (confirms D-51; completes D-52 and D-60;
  corrects tasks 1.7, 1.12, 2.5 and 2.7).**
  - *Q-25.* The L1 line is dropped from task 1.7 and handed to the review-economy EPIC, together
    with #389 item 8 and the L3 contract judgement. D-51 stands as written.
  - *Q-26, the budget switch.* In each pull request that adds prose to `cosmic-python` (task 1.12,
    task 2.5), the builder first pays the addition with an equal cut inside the skill (D-47).
    Only if no such cut exists without dropping a house rule are the "Checked by" values moved to
    a data file under `quality/` that TC-04 reads. **Who decides and when:** the builder stops at
    that point and reports which house rule would go; the lead raises it to the owner as one
    question, with that recommendation, at that pull request and before it opens; the owner
    decides. No `over_budget` entry is asked for. If the owner chooses the data file, its form,
    the TC-04 change and the skill's one-line pointer are recorded as a `D-n` of that stage
    before the builder starts on it.
  - *Q-27.* After stage 2 merges, #389 is closed with a comment (items 1 to 7 delivered, item 8
    handed on), and one new issue is opened for item 8, for the review-economy EPIC (task 2.7).
    The lead's default; the owner did not object.
- <a id="d-62"></a>**D-62 The order, owner decision 2026-12-03 (replaces D-60's order and, for everything not yet
  delivered, D-34's waves; corrects the proposal's *Order*).** One line: the fix of issue #417
  (a direct pull request) → `activity-test-profiles` stage 2 (#143) → the rest of this EPIC's
  stage 1 (tasks 1.7, 1.12, 1.14, 1.16) → this EPIC's stage 2 (#389) → `activity-test-profiles`
  stage 1 (documentation) → this EPIC's stage 3 and the closing check (task 3.12). Stage 3 waits
  on `activity-test-profiles` only as far as this order says, not on its other stages. Stage 2
  still needs task 1.12 merged (D-52), which the order already gives.

Delivery of the rest of stage 1 (tasks 1.7, 1.12, 1.14, 1.16), from 2026-12-03:

- <a id="d-63"></a>**D-63 Authority and review set for the rest of stage 1 (owner, 2026-12-03).**
  - *Authority.* The developer granted commit, push and PR, the closing comment on #215, and
    merge with `gh pr merge --admin` without waiting for CI. That overrides `epic-delivery`'s
    "merge only on green CI" (open issue #415). The lead's local `make validate` on the head
    commit is the merge gate. The grant ends with this stage's PR.
  - *Review set.* RISK-12 (`cosmic-python` has no room) names this stage's files, which would
    call for five single lenses at VERY LARGE. The developer chose the two grouped runs instead
    (L1+L2, L3+L4+L5), with the budget and the equal cut as a named focus in both, as a MEDIUM
    stage with a risk would run.
  - *Tester.* No: the PLAN has no `## Invariants` row for this stage, and its only code is a test
    collector that TC-04 and TC-05 exercise.
- <a id="d-64"></a>**D-64 Task 1.16 was mostly met already (record).** `quality/README.md` names
  every file under `quality/`, and the root `README.md` has a current `quality/` row; neither is
  edited. #215 was closed on 2026-11-15 with a comment naming the Ruff codes and the Semgrep rule
  (PR #246), so no second comment is posted. Only the CHANGELOG entry is new.
- <a id="d-65"></a>**D-65 Findings of the rest of stage 1 (step 4).** L1+L2: 5 findings; L3+L4+L5:
  6; no Critical raised. Grouped by `file:line`; accepted, each re-labelled Critical:
  - **F-1** `software.md` `CHK-152` names `cosmic-python` as owner of ls-lint and checkmake;
    `quality/README.md` names `project-setup` (both lenses). One fact, two owners. Lead-fixed.
  - **F-2** `cosmic-python/SKILL.md` *Before you hand over* became a paragraph. The house skill
    standard (`docs/development/creating-skills.md`) requires the Question | If not | Action table,
    and D-61's cut may not drop a house rule. The table returns, paid by a cut elsewhere in the
    skill. A fixer.
  - **F-3** `cosmic-python/SKILL.md`: "context in semantic-convention attribute names" lost
    "context in", so it no longer says where log context goes. That changes a rule's meaning,
    which D-61 forbids. Same fixer, in the same budget.
  - The full gates ran on `a4042b4`, not the head. The T3 run after this fix pass covers it.

  Under the floor:
  - The PR body said the additions were paid by an equal cut. 1,419 bytes were cut and 1,954
    came from free room, leaving 25 bytes. Corrected in the PR body. Stage 2's task 2.5 needs its
    own cut (D-52 already says so).
  - The shortened `Related` line adds seven reciprocal-Related advisories. Restoring it costs
    about 100 bytes the skill does not have.
  - The `CHK-151` row lists rule shapes and names only `rules/`.
  - TC-05 strips any bare placeholder line where `render_placeholders` would strip only `UI_*`.
  - `catalogue_entries` derives the row label with its own split.
  - Every numbered item is labelled `testing-checklist#N`, whatever its file.
  - From the checker: the cut removed `testing-checklist.md`'s *The report* section, a pointer to
    `epic-delivery`'s brief template. It is a pointer, not a rule; `epic-delivery` keeps the
    template.

  Count: 11 raised, 10 distinct (the `CHK-152` owner came from both runs). Accepted: F-1, F-2,
  F-3 and the gates-on-head item. Under the floor: six from the reviewers and one from the
  checker.

Delivery of stage 2 (tasks 2.1 to 2.7), from 2026-12-04:

- <a id="d-66"></a>**D-66 Prepare of stage 2 (owner, 2026-12-04).**
  - *Authority.* As D-63: commit, push and PR, and merge with `gh pr merge --admin` without
    waiting for CI, overriding "merge only on green CI" (#415); the lead's local `make validate`
    on the head is the merge gate. The closing comment on #389 and the new issue for item 8
    (task 2.7) are in the grant. It ends with this stage's PR.
  - *Review set.* Two grouped runs (L1+L2, L3+L4+L5), RISK-12's budget cut a named focus in
    both, then the checker; not the five single lenses.
  - *Tester:* no. The PLAN has no `## Invariants` row for this stage, and its only code is
    textual tests (T-11, T-15, TC-15).
  - *Sign-off:* the re-shape's scenarios, all signed off (`evidence/acceptance.md`).
  - *Walk of D-50 on 88465e7 (RISK-16).* The brief (lines 128 to 140), the ledger row, the sort
    (line 95), `waste.md` line 27 and `bdd-gherkin` line 66 are as D-50 and D-53 to D-56 say.
    Differences: `CHK-5`, `CHK-17` and the `ROB` gap row are now `software.md` lines 45, 47
    and 48; `BP-COVERAGE-PER-LAYER` is line 24 and has a *Checked by* cell since stage 1, so
    D-54's sentence goes into its rule cell; checklist rule 9's *Checked by* reads "because it
    needs the rule table", a copy slip of stage 1 (rule 9 is about problem responses), fixed in
    task 2.5 as a light chore; the next free id is `CHK-153`. `cosmic-python` has 2 bytes free
    (24,574 of 24,576), so task 2.5 pays its whole addition with an equal cut (D-61).
- <a id="d-67"></a>**D-67 Findings of stage 2 (step 4).** L1+L2: 13 findings; L3+L4+L5: 10; no
  Critical raised; 19 distinct by `file:line`. Accepted, each re-labelled Critical:
  - **F-1** The cut changed four rules' meaning, which D-61 forbids: `PR-MODELS-OVER-DICTS`
    lost "function or file" before "boundary" (both runs); `BP-VALIDATE-AT-BOUNDARY` lost
    "explicit" (both); `BP-EXCEPTIONS-MODULE` lost the invariant, operational and business
    kinds (both); `AP-FREESTR-ANYLAYER` and `AP-DICT-AS-MODEL` lost the one example that shows
    the shape their checker flags (`PLR2004`'s comparison, the Semgrep fixture's
    `return {...}, 200`). Restored, paid by another cut inside the skill. A fixer.
  - **F-2** `schemathesis` is pinned `4.34.4` in the template and `4.33.4` in
    `dependencies.yaml`: one fact, two values. The registry follows the lock. Lead-fixed.
  - **F-3** The spec's "already proven by" reason is missing from step 4's sort (D-56 asks for
    it). Lead-fixed.
  - **F-4** Spec *A stage without Python code* needs the report to list the edge cases tried;
    the brief only says to try them. A fixer, the brief kept at or under 950 bytes.
  - **F-5** `CHK-153`'s owner is `epic-delivery` in `software.md` but `inventory.md` lists the
    `cosmic-python` file first (the stage 1 F-1 defect). Lead-fixed.
  - The gates ran on `4accedd`, not the head, and the PR's *Results* were empty. T3 covers it.
  - *Record, no fix:* the cut itself. Task 2.5 named only the `BP-COVERAGE-PER-LAYER` row in
    `principles-and-anti-patterns.md`; D-47 and D-66 allow an equal cut anywhere in the skill,
    so the cut also edited about 25 catalogue rows and `SKILL.md` line 96. They are examples
    and wording, listed in builder B's report, with F-1 put back.

  Under the floor:
  - Rule 10 does not say which tier runs Schemathesis; rule 3 already keeps the network out of
    the unit tier.
  - TC-15 does not assert "reports gaps against the scenarios", and the row gives no reading
    of uncovered code.
  - TC-15's helpers raise `AttributeError` or `StopIteration` on a missing rule instead of a
    named assert; they still fail.
  - TC-14 does not cover Hypothesis or Schemathesis; the registry's Hypothesis pin is a
    sentence.
  - `CHK-5` and `CHK-153` both name stateful tests and Schemathesis (task 2.6 asked for both);
    `CHK-5`'s name differs between `software.md` and `inventory.md`.
  - TC-15 parses the checklist a third way, beside `catalogue_entries` and `_rule_numbers`.
  - Other dropped examples and pointers (`graph_store` "as a repository", "not as free
    strings", "of this skill's body").
  - The PR body's "6 failed" names no test.
  - Three lines left unwrapped.

  Count: 23 raised, 19 distinct. Accepted: F-1 to F-5 and the gates-on-head item. Under the
  floor: nine.

Delivery of stage 3 (tasks 3.1 to 3.11), from 2026-12-05:

- <a id="d-68"></a>**D-68 Prepare of stage 3 (owner, 2026-12-05).**
  - *Authority.* As D-66: commit, push and PR, and merge with `gh pr merge --admin` without
    waiting for CI, overriding "merge only on green CI" (#415); the lead's local `make validate`
    on the head is the merge gate. The #391 comment (task 3.10) is in the grant. It ends with
    this stage's PR.
  - *Review set.* Two grouped runs (L1+L2, L3+L4+L5), `project-setup`'s budget (RISK-12's kind,
    10 bytes free) a named focus in both, then the checker; not the five single lenses.
  - *Tester: yes, D-68* (D-58, proof 2 of DEC-15). The PLAN has no `## Invariants`; the rows are
    the error-matrix rows on `check_contracts.py`, `lint-imports` and a missing `.importlinter`.
    Two runs on the same rows: the brief on `develop` (the stage's tester) and
    `evidence/tester-brief-before.md` (the comparison run). *Riskiest:* task 3.2, the only new
    code; both runs go right after its commit, on its diff.
  - *Sample project (Q-22):* `mapping-suite-sdk`, an existing project, not D-13's scratch
    repository. IT-06 runs there on a local throwaway branch; nothing is committed or pushed in
    that repository.
  - *Task 3.12* runs in a fresh session after this stage merges, with the archive; this PR
    carries tasks 3.1 to 3.11.
  - *Walk of D-12 (task 3.1), on 31faecd.* A-1 holds. A-2: the next free id is `CHK-158`. A-3:
    the two `gap → B` rows are `software.md` lines 36 (import contract) and 44 (mutation), not 34
    and 42. `project-setup` is 24,566 of 24,576 bytes (10 free, as D-57). The import-linter pin is
    `2.11`; 2.17 is the latest release.
- <a id="d-69"></a>**D-69 The import-linter pin is 2.16 (task 3.3; completes D-11 and D-57).**
  2.17 needs `click>=8.2`, which the template's `linkml==1.10.0` (`click<8.2`) refuses, so `uv`
  finds no solution. `exhaustive` works on 2.16, which is inside D-11's "2.16 or later". No
  workaround and no issue: the pin moves when `linkml` allows `click>=8.2`. The scaffold creates
  no top-level module beyond the six layers, so the template has no `exhaustive_ignores` entry.
- <a id="d-70"></a>**D-70 Findings of stage 3 (step 4).** L1+L2: 11 findings, one Critical;
  L3+L4+L5: 9, no Critical; the two testers: one finding each, the same one. 18 distinct by
  `file:line`. Accepted, each re-labelled Critical where it was not:
  - **F-1** `modernizing-existing-projects.md` step 8: "to the real contracts" became "until
    `make check-architecture` passes", so the step no longer asks for the project's real layering
    (L2 Critical; D-61's rule that a cut keeps a rule's meaning). The words return beside the target.
  - **F-2** *Adopting the shared checks* in `modernizing-existing-projects.md` has no
    import-contract step, though D-13 lists one (container form, a decision comment per ignored
    import, an ADR where none exists) and the CHANGELOG sends installers there, with the advice to
    fix contracts naming a missing module first (IT-06). Re-labelled: a D-13 Definition of Done
    item unmet, and the CHANGELOG points at text that is not there (both runs).
  - **F-3** `architecture-guardrails.md` says a `layers` tier contract never catches a same-tier
    peer import; the template now says, and the builder of 3.3 verified, that `|` siblings are
    independent. Re-labelled: a skill page states a false rule its own template contradicts.
  - **F-4** `project-setup/SKILL.md`: the cut of "otherwise no LinkML gates" leaves the product
    row's "codegen in sync" with no condition. Re-labelled: a cut changed a rule's meaning (D-61).
  - **F-5** The full gates ran red on `351bd25` (the testers' two BOM tests) and `mods` did not
    run. T3 after the fix pass covers it.
  - F-1 to F-4 are paid inside `project-setup` by equal cuts that keep every rule (D-47, D-57).
    One fixer, in one pass with the sort.

  Rejected:
  - *Changes outside stage 3* (`stage-loop.md`, the #415 CHANGELOG line, `activity-test-profiles`
    `handover.md`): they are #429, already on `develop`. The review brief named the old base
    `31faecd`. Not a defect.
  - *The BOM* (both testers, L4): import-linter fails on a BOM too (`lint-imports` read the scaffold's
    file with a BOM prepended and stopped on line 1), and it runs first in `check-architecture`.
    The script agrees with the tool it guards. Both tests are deleted in the sort.

  Under the floor:
  - The layer is named `domain` where `cosmic-python` says `models`; the scaffold has always
    created `domain`, and the exhaustive contract now makes the name bind.
  - The commented multi-component block keeps `domain-no-io` on `<<PACKAGE>>.domain`, a module that
    will not exist after the switch; import-linter 2.16 refuses it.
  - `commons/` holds its own three layers, which no contract checks inside it.
  - `check_contracts.py` misses a section header followed by a comment, and reads
    `root_package` only, not `root_packages`.
  - `DECISION` accepts any id, the placeholder `D-0` included; the script cannot tell whether an
    id resolves.
  - The template's `commons-isolation` and peer-isolation examples repeat what the `|` tier line
    enforces, and its header still says the target wraps `uv run lint-imports` only.
  - `software.md`'s accepted mutation row no longer names its criterion; it follows the shape
    of the other accepted rows.
  - Cut of "Confirm the plan before writing": step 2 ("wait for a yes") still holds it.
  - Tasks 3.1, 3.7 and 3.8 were not ticked: the lead ticks them.
- <a id="d-71"></a>**D-71 The close (owner, 2026-12-05).** The owner accepted the three proofs
  of DEC-15 (task 3.11) and read and accepted `evidence/programme-close.md` (task 3.12). For
  3.12 the owner chose to measure only, in a throwaway worktree of rdf-persistence with nothing
  committed there, and to re-time the tests; the busy machine makes the times upper bounds. The
  four skillery problems the trial found are filed as #431 to #434. No docs owed
  (`evidence/docs-owed.md`, the lead's decision). *Authority:* as D-68 for the close PR alone:
  commit, push, PR and `gh pr merge --admin` on the lead's green local `make validate`,
  overriding #415; it ends with that PR. Task 2.7 was done in stage 2 (#389 closed, #424 opened)
  and is ticked now.

## Open Questions

None blocking. Answered by the developer on 2026-11-14 (`inputs/qa.md`, round 8):

| Id | Question | Answer |
|---|---|---|
| Q-21 | `S113` misses `requests.Session` calls | Accept the gap (D-2, RISK-9) |
| Q-22 | Which repository is the sample project of DEC-15 | Decided at stage 3 (D-13, proof 3) |
| Q-23 | Do the scripts and the tool checksums live in `quality/` | No: in `project-setup`'s templates (D-1) |
| Q-24 | How far does the ls-lint check go | Banned names, plus required files as `test -f` lines in the make target (D-5) |

The type name was settled by the developer as **Quality check** (D-36).

Asked after the re-shape of 2026-12-03 and answered by the owner the same day (D-61):

| Id | Question | Answer |
|---|---|---|
| Q-25 | DEC-17 says this EPIC edits no file of `meaningfy-code-review`, but open task 1.7 named `AP-SPARQL-FROM-STRINGS` in the L1 lens | Drop it from task 1.7; hand it to the review-economy EPIC with #389 item 8 and the L3 contract judgement |
| Q-26 | `cosmic-python` has 1,979 bytes free; task 1.12 and stage 2 need about 4.1 KB | An equal cut inside the skill in each PR first (D-47); only if a house rule would go, the values move to a data file under `quality/`, the lead asking the owner at that PR |
| Q-27 | Close #389 when stage 2 merges, or keep it open for item 8 | Close it with a comment and open a new issue for item 8 (the lead's default; no objection) |
