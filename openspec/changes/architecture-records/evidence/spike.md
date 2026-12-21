# Spike: the record form and the source folder

Run 2026-12-20 by the planner, during planning (DEC-2). The spike's code and fixtures sat in a
throwaway directory under `/tmp` (`/tmp/ar-spike-fcas`), outside the repository, and were deleted
after the run. Nothing of it is kept.

## Questions

1. Which record form is, at once, what the owner reads as written (on GitHub and in the site) and
   data one deterministic check validates, with the least hand-written code? Six cases must each
   fail with one line: a missing field, a wrong type, a dangling reference, a duplicate id, a
   planned record with no change, a reviewed Confirmation with no reason.
2. Does layout A' (`architecture/` at the repository root as a second Antora start path of the same
   component and version) show the records in the site as written with nothing more than its
   `antora.yml` and one playbook line? If not, layout C (`docs/modules/architecture/`).
3. Where can a folder of Markdown use cases (the sibling `use-case-requirements`'s
   `<capability>/spec.md`) sit in each layout without Antora treating it as pages?

## Verdicts

| Question | Verdict |
|---|---|
| 1 Form | **Form R:** each tabular kind is one CSV file; a prose record (an ADR, a use case) carries no data, and its typed fields are one row of a register CSV. `linkml-validate` decides five of the eight bad rows with no code; a 34-line script adds duplicate ids and dangling references |
| 2 Layout | **A' passes the rule.** A two-line `architecture/antora.yml` and `start_paths: [docs, architecture]` in place of `start_path: docs` build one site with no warning; the CSV renders as a table by a plain AsciiDoc include; no generator, no copy step. Antora requires its `modules/<name>/` layout below the start path, so the records sit at `architecture/modules/architecture/pages/` and `.../examples/` |
| 3 Use cases | Antora reads nothing outside `modules/<name>/<family>/`. A': `architecture/use-cases/<capability>/spec.md`; C: `docs/modules/architecture/use-cases/<capability>/spec.md`. Both were ignored with no warning. A `.md` file placed inside `pages/` is also skipped silently, so it would never be published |

## Environment

```
mktemp -d /tmp/ar-spike-XXXX                     # /tmp/ar-spike-fcas
uv venv -q .venv                                 # uv 0.13.5, Python 3.13
uv pip install -q --python .venv/bin/python "linkml==1.12.1"
# installed: linkml 1.12.1, linkml-runtime 1.12.2
npx -y -p @antora/cli@3.1 -p @antora/site-generator@3.1 antora --log-failure-level=warn playbook.yml
```

## Form R: tables validated by LinkML

Schema (spike copy): an abstract `Record` with `id` (identifier), `title`, `status` (enum draft,
planned, present), `realised_by`, `read_by`, `read_on` (date), `confirmation_strength` (enum
generated, checked, reviewed), `confirmation` (required: the command or test, or the reason when
reviewed), and one class rule: status `planned` makes `realised_by` required. Subclasses `Driver`,
`Component`, `Decision`, `Risk`, `Contract`, each with an id `pattern` (`^DR-[0-9]+$`, `^C-[0-9]+$`,
`^ADR-[0-9]{4}$`, `^RK-[0-9]+$`, `^CT-[0-9]+$`).

**A multivalued reference cannot be a list in CSV.** The validator's CSV loader
(`linkml/validator/loaders/delimited_file_loader.py`) passes each cell as a string; a slot with
`multivalued: true` failed both `ADR-0007|ADR-0008` and `[ADR-0007|ADR-0008]`:

```
[ERROR] [drivers.csv/1] '[ADR-0007|ADR-0008]' is not of type 'array', 'null' in /shapes
```

So a relation is a single-valued string of space-separated ids with a pattern
(`^ADR-[0-9]{4}( ADR-[0-9]{4})*$`): the pattern decides the kind of the target, the script splits
the cell and decides that each id exists.

*Superseded 2026-12-21 (owner ruling, `decisions-log.md`):* a relation is now a multivalued slot
ranging over its target class; the loader splits the cell before validation, and the target's kind
is checked by the script (`design.md` D-1, D-3, algorithm step 4), not by a pattern. The finding on
the CSV loader stands.

Observed on the valid fixture and on one row per bad case:

```
linkml-validate -s records.yaml -C Driver drivers.csv      → No issues found, exit 0
linkml-validate -s records.yaml -C Driver bad.csv          → exit 1
[ERROR] [bad.csv/0] 'title' is a required property in /                               missing field
[ERROR] [bad.csv/1] 'done' is not one of ['draft', 'planned', 'present'] in /status    wrong type
[ERROR] [bad.csv/2] 'realised_by' is a required property in /                          planned, no change
[ERROR] [bad.csv/3] 'confirmation' is a required property in /                         reviewed, no reason
[ERROR] [bad.csv/4] '20-12-2026' is not a 'date' in /read_on                           wrong type
[ERROR] [bad.csv/5] 'C-1' does not match '^ADR-[0-9]{4}( ADR-[0-9]{4})*$' in /shapes   wrong kind of target
```

The rows with a dangling `ADR-0099` and a duplicate `DR-4` passed LinkML: the validator has no
reference or uniqueness plugin (`linkml/validator/plugins/`: jsonschema, pydantic, shacl,
recommended slots, instantiates). The 34-line script (LinkML per table, then ids and references
with the standard `csv` module) printed:

```
python -I check_records.py good records.yaml     → nothing, exit 0
python -I check_records.py badset records.yaml   → exit 1, the six LinkML lines above, then
[ERROR] [drivers.csv] DR-8 cites C-1, which no record defines
[ERROR] [drivers.csv] DR-9 cites ADR-0099, which no record defines
[ERROR] [drivers.csv] DR-4 is defined twice (first in drivers.csv)
```

`linkml-validate records.yaml` (the schema against the metamodel): no issues. `linkml-lint`:
warnings only (missing descriptions on the spike schema).

## Form H: a typed header in the prose file

An ADR with its fields as AsciiDoc header attributes (`:status: planned`, ...). No LinkML loader
reads AsciiDoc (the loaders are CSV, TSV, JSON, YAML), so a parser had to extract the header into
JSON first: 26 lines, before any reference check. It failed the planned case correctly, but the
error named the temporary file, not the ADR, and attribute values cannot hold lists. Header
attributes are not shown on the rendered page unless the body repeats them, so the owner does not
read them in the site. The Markdown variant (YAML front matter) is not rendered by Antora at all.

## Form T: plain tables and a script

Not built: the script would hand-code what LinkML decided above for free (required fields, enums,
dates, patterns, the class rule), on top of the same 34 lines. It is the most hand-written code
of the three.

## Layouts

Two git repositories, one per layout, each built with Antora 3.1 at `--log-failure-level=warn`.

- **A':** `docs/antora.yml` (name, title, version `~`, start page) and `docs/modules/ROOT/`;
  `architecture/antora.yml` holding only `name: proj` and `version: '~'`;
  `architecture/modules/architecture/pages/index.adoc` and `pages/decisions/adr-0007.adoc`;
  `architecture/modules/architecture/examples/drivers.csv`; `architecture/use-cases/place-order/spec.md`;
  the playbook's source `start_paths: [docs, architecture]`.
- **C:** the same records under `docs/modules/architecture/`, the use case under
  `docs/modules/architecture/use-cases/place-order/spec.md`, the playbook's `start_path: docs`.
- In both, a copy of the Markdown use case was also placed in `pages/` as `probe.md`.

```
A': exit 0, no warning   build/site/proj/~/{index,architecture/index,architecture/decisions/adr-0007}.html
C:  exit 0, no warning   the same three pages
```

In both, `architecture/index.html` holds the driver row as an HTML table
(`DR-1|Peak load: 10000 concurrent users under 2 s|ADR-0007|planned|add-orders|Owner|2026-12-20|checked|...`)
from `[%header,format=csv]` and `include::example$drivers.csv[]`; the xref from the ROOT page to
`architecture:index.adoc` and from the index to the ADR resolve. No `.md` file reached the site.

What A' costs a scaffolded project beyond the rule, read in the templates and not built: the
local playbook (`antora-playbook.local.yml.tmpl`) needs the same one-line change as the production
one, and the docs workflow's path filter (`ci/docs.yaml.tmpl`, `docs/**`) needs `architecture/**`
for a records change to publish. Both are configuration, not a generator or a copy.

## Messages seen 2026-12-21

Run by the planner during the PLAN's revision, in a throwaway directory under `/tmp`, outside the
repository: `linkml.validator.Validator(schema, validation_plugins=[JsonschemaValidationPlugin(closed=True)])`
on dicts, at linkml 1.11.1 (this repository's `.venv`) and 1.12.1 (`uv run --with`); the same
messages at both. Schema: Driver (`id` pattern `^DR-[0-9]+$`, `shapes` multivalued, range Decision),
Decision (`id` pattern `^ADR-[0-9]{4}$`), UseCase (`id` pattern `^UC-(W[0-9]+|B[0-9]+\.[0-9]+)$`,
`refines` multivalued, range UseCase, pattern `^UC-W[0-9]+$`, and a rule: precondition `id` matches
`^UC-W[0-9]+$`, postcondition `refines` `value_presence: ABSENT`).

| Instance | Result |
|---|---|
| Driver with an unknown key `colour` | `Additional properties are not allowed ('colour' was unexpected) in /` |
| Driver with `colour` and `size` | `Additional properties are not allowed ('colour', 'size' were unexpected) in /` |
| Driver `shapes: [ADR-0001, C-1]` | no issue: the range's id pattern is not applied to a reference |
| UC-B1.1 `refines: [UC-W1]` | no issue |
| UC-B1.1 `refines: [UC-W1, UC-B2.1]` | `'UC-B2.1' does not match '^UC-W[0-9]+$' in /refines/1` |
| UC-W1 `refines: [UC-W2]` | `{'id': 'UC-W1', 'refines': ['UC-W2']} should not be valid under {'required': ['refines']} in /` |
| UC-B1.1 with no `refines` | no issue |

So a wrong-kind reference is the check's step 4 to find, and a list item's path ends in `/<n>`.

## Not established

- Antora versions other than 3.1; LinkML other than 1.12.1.
- TSV instead of CSV (GitHub and AsciiDoc both render TSV; not tried).
- How the check behaves on a project built with `--no-docs` beyond the folder existing: the check
  reads files, not the site.

## Records to Turtle (task 0.1, 2026-12-21)

Run in `/tmp/spike01`, linkml 1.12.1 (`uv run --with linkml==1.12.1`), kept nothing in the
repository. A schema of Driver (`shapes` multivalued, range Decision), Decision and a tree-root
`Records` (one inlined list per kind); two rows each; each row loaded as D-1 says (empty cells
dropped, `shapes` split on spaces) into a `Records` instance built with `PythonGenerator`'s module;
`linkml_runtime.dumpers.rdflib_dumper.dumps`, then rdflib parsed the Turtle.

- The dumper did not raise. The graph has one `shapes` triple, `<base>DR-2 shapes <base>ADR-0001`;
  one node per id; the query for a Driver with no `shapes` triple returned `<base>DR-1` alone.
- The dumper reads an `identifier` as a URI or CURIE, so a bare `DR-1` raises `Unknown CURIE
  prefix: @base`. The loader must therefore pass each id and each relation value as the full IRI
  `<base-iri><id>`; no `prefix_map` is needed (a `prefix_map` remapping the schema's default prefix
  moved the class and slot URIs under the base: do not pass one).
- Verdict: the dumper holds; D-13's rdflib fallback is not needed. Task 2.6 builds each instance
  with `<base-iri><id>` ids.

## What this decides

- DEC-1: layout A', by the main session's rule; the source folder is `architecture/`.
- DEC-2: form R.
