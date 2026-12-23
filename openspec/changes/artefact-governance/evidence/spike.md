# Baseline and spikes: artefact-governance

Run on 2026-12-22 in a scratch folder outside the repository, whose files were not changed. The
scaffold is `scaffold.sh -p shop -n "Shop" --no-infra --assurance standard`. Its `.quality/` was filled
from this repository's `quality/`: the pinned v4.6.0 holds no `records.yaml` (`git cat-file -e
v4.6.0:quality/architecture-records/records.yaml` fails). The spike scripts are throw-away.

## Baseline

| Question | Command | Output |
|---|---|---|
| What does the scaffolded CI run? | read of `.github/workflows/ci.yaml` | `make install-lint`, `make validate-spine`, `make lint`, `make check-bindings`: 0 of the 4 architecture checks |
| Is `generate-models` a target? | `make generate-models` | `make: *** No rule to make target 'generate-models'.  Stop.`, exit 2 |
| What of a row whose file is missing? | `check_records.py` on a copy of the sample project, where CT-1's contract and ADR-0001's page are absent | nothing, exit 0 |
| What does a Standard scaffold enforce? | read of its `Makefile` | `CHECKS` holds `check-architecture`, `check-records`, `check-specs`, `check-integrity` |

The other invalid states of the success measure have no check today, by reading: no script looks at
them. They were not run one by one.

## Models

`gen-pydantic --meta None`, `gen-json-schema`, `gen-owl` and `gen-shacl` at LinkML 1.12.1. The seed
schema was generated twice and a schema with an enum, relations and `any_of` three times: `diff -r`
found no difference. One set takes about 5 seconds the first time. `gen-owl` prints deprecation
warnings on stderr.

| Case | Result |
|---|---|
| no `model/generated/` | `check-models` prints one line, exit 0 |
| after `generate-models` | exit 0 |
| a class added to the schema | four `Files ... differ` lines, then `run make generate-models`, fails |
| a line added to `model.py` by hand | one `differ` line, fails |
| a schema that does not parse | `generate-models` fails; the four earlier files are still there |

## Lint

A draft of the lint on the rows of `evidence/registry-rows.md`, against this worktree:

| Case | Output |
|---|---|
| the draft rows, with the tier id `model` supplied | `model-files: command: generate-models is no Makefile target` |
| the row `risks` removed | `risks.csv: no registry row`; `records-graph: derived_from: risks is no row` |
| `drivers` citing `record` | `drivers: checks: record is no make row of tiers.tsv` |

The recipes that hold the word `architecture` are those of `layers`, `records` and `specs`. The draft
also matched the word `openspec`, and so named `spine` as uncited; the PLAN matches `architecture` only,
since the lint job of CI already runs `validate-spine`.

## Lane

`make check-artefacts` with the draft script, `CHECKS` holding nine targets, five of them guards:

| Case | Output |
|---|---|
| fresh scaffold | `runs: check-architecture check-records check-specs check-models check-integrity`, exit 0, 3.5 seconds |
| driver id `DR-x` | `drivers.csv: DR-x: id: 'DR-x' does not match '^DR-[0-9]+$' in /id`, exit 2 |
| a registry row citing `layerz` | `no tier row for layerz`, exit 2 |
| no registry file | a traceback, exit 2 (the PLAN asks for one line) |
| `CHECKS` of the Script tier | `no artefact check in CHECKS`, exit 0 |

`uv sync --only-group lint --only-group dev --locked` into an empty environment with an empty cache:
1.0 second on the planner's machine and network. No GitHub runner was used.

## Page

The draft of `check_page.py` on a copy of the scaffold's `architecture/`, with `readers.txt` holding Ana:

| Step | Result |
|---|---|
| only the draft rows of the scaffold, no line | silent, exit 0 |
| DR-1 "Fast" present, no line | one line, exit 1 |
| record by `Bot` | `Bot is not on readers.txt`, exit 1 |
| record by Ana, then check | line 1 written, exit 0 |
| title becomes "Faster" | `the records changed after the page was read`, exit 1 |
| title back, a draft DR-2 added | exit 0 |
| a planned DR-1 "Faster" beside the present one | exit 1; Ana records again |
| the planned row becomes present, the old one goes | exit 0 |
| an empty column added | exit 0 |
| a line of prose added to the page | exit 0: the check does not see it |
| Ana removed from `readers.txt` | exit 1 |
| no row left | exit 0 |

`asciidoctor` renders the page with the comment as line 1: the title is kept and the line is not in
the HTML.

## Changed after the spikes, not run

After gate run 1 the PLAN changed forms that these drafts tried: the read-back record is a file of its
own with one state per table (the drafts wrote line 1 of the page, one state for all); the lint classes
every `make` row instead of matching a word, and resolves paths; the model macro takes a project's own
generators; the file rule has the cases of D-4. The rules for what voids a reading are unchanged.
