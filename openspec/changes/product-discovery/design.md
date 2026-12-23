> Derives from: `product-discovery` EPIC (`proposal.md`)

## Records touched

None: Skillery keeps no architecture records of its own; this change adds a record kind.

## Context

The record scripts name every table in code and skip any other file in silence. The planning spike ran
the whole chain in scratch at the pinned versions, so there is no spike stage; its tested files are in
`evidence/spike.md#tested-template-files`. CI runs pytest before Node is installed.

## Goals / Non-Goals

**Goals:** DEC-1 to DEC-12 (`proposal.md#key-decisions`).
**Non-Goals:** the EPIC's No-gos; runtime validation of live responses (D-5); a router.

## Decisions

### D-1 The screen kind
Class `Screen`, `is_a: Record`, id `^SC-[0-9]+$`, one slot of its own: `serves`, range `UseCase`,
multivalued, required, item pattern `^UC-(W[0-9]+|B[0-9]+\.[0-9]+)$`. `Records` gains the list slot
`screens`. In code: `TABLES["screens.csv"] = "Screen"`, `RELATIONS["Screen"] = {"serves": "UseCase"}`,
`ROOT_SLOTS["screens.csv"] = "screens"`. Header: the other tables' eight common columns, then
`serves`. Because: `refines` means Blue to White, and `use_cases` is taken on `Records`. The scaffold
ships no `screens.csv`; the skill creates it with the first row.

### D-2 A row's status
`draft` while prototyping, no reader. At approval `planned`: `realised_by` the id of the change that
holds the seed, `read_by` the approving user (added to `readers.txt` with their agreement), `read_on`
the approval date, `confirmation_strength` `reviewed`. It becomes `present` at the archive of the change
in `realised_by`, by `make records-flip CHANGE=<id>` (`source-changes` D-4) or, until that target
exists, by hand in the same step; the change that builds the screen edits no row. If shaping splits the
seed, the planner updates `realised_by` in a pull request of its own (D-12). A screen no use case covers
gets a draft use case row first (`skills/architecture/references/use-cases-cockburn.md`); UX decisions
get ADR rows (`skills/architecture/SKILL.md#rules`). Assumed.

### D-3 Old pins
`check()` reads the schema's classes once (`SchemaView.all_classes()`); a table present whose class is
absent raises `SetupError("the schema has no class Screen; raise QUALITY_VERSION")`: exit 2 from both
scripts, not today's traceback. An old script skips `screens.csv`, so the skill first greps
`scripts/quality/check_records.py` for it; absent, it says the rows are unchecked and the scaffold
needs updating. GitNexus labels `check` CRITICAL, so the edit has its own task (1.1); the label is
false, counting same-named TypeScript symbols.

### D-4 Script tier
With an `architecture/` folder the skill writes the rows and runs `make check-records` itself: only its
gate is off. With no folder it creates none and writes no row; the seed's screen section gives each
screen's name and its use case in words, the UX section each decision in a sentence, both headed "no
records at this tier". Assumed.

### D-5 The model step
`npm run model` runs `scripts/prepare_model.py prototype.json src/generated` before every `dev`,
`build`, `typecheck` and `lint`; `e2e` builds first. `prototype.json` is
`{"schema": "<path>", "instances": [{"class": "<C>", "file": "<path>"}]}`, paths relative to it: the
one place that knows where the model is. The output is untracked. It fixes two generator gaps in
process (`type_map`: `XSDDate` to `string`, `Decimal` to `number`). Dropped patterns and bounds
(RISK-1): `linkml-validate` covers the mock side; the live side has one cast, in `getJson<T>`, and the
seed names the model as the home of those rules. Assumed. While `dev` runs, the skill reruns the step
after a model edit and the page reloads.

### D-6 Domains and the switch
A domain is a folder `src/domains/<d>/` of three files: `port.ts` (`interface Port`), `mock.ts`,
`live.ts`, each adapter built by `adapter<Port>()({ … })`. Nobody writes the switch: the model step
writes `src/generated/domains.ts` from the folder names, wiring both adapters of each; `vite --mode
live` picks live, else mock. `adapter` also rejects an operation that drops a parameter, which `tsc`
alone accepts. Template: `assets/template/` of the skill, a neutral home screen with one Playwright
test, no domain, empty `schema`. Pins: `evidence/spike.md#pins`. Screens switch with `useState`.

### D-7 The gates
`typecheck`: `tsc`, `strict`, `noUncheckedIndexedAccess`. `lint`: typed rules, no inline exemptions,
zero warnings, and bans on `@ts-` suppressions; `skip`, `fixme`, `only`, `fail`; importing an adapter;
any JSON import but `mock.ts` from `src/generated/`; dynamic import, `import.meta.glob`, `?` imports;
`fetch` outside `http.ts`; a domain type declared by hand. `e2e`: Playwright, Chromium, no retries, on
a fresh mock build. Tests follow `ui-testing` except UI-1 (Gherkin) and UI-8 (accessibility): the
owner kept three gates for code that is not the product. Assumed.

### D-8 The fixture
`tests/fixtures/prototype/` is an overlay: a model, instances, `prototype.json`, the domain
`requests`, two screens and their test. A test builds a prototype in a temporary folder (template,
overlay on top, `npm ci`), so the template is what is tested. Screen rows go to the sample project.

### D-9 Where the tests run
| Tests | Lane |
|---|---|
| `tests/test_prepare_model.py`, the two record test files | pytest in job `validate`, no Node |
| `tests/prototype/static_gates.py` | job `validate`, after `npm ci`; locally `make prototype-static` |
| `tests/prototype/browser_gate.py` | new job `prototype-e2e`; locally `make prototype-e2e` |

CI runs `python -m pytest <file> -q`; each make target runs the same after `. .venv/bin/activate`. The
new job: Python 3.11, `pip install pyyaml pytest linkml==1.12.1`, Node 22. After its `npm ci` the test
runs `npx playwright install chromium` in the built prototype, so the browser matches the pin
(`--with-deps` when `CI` is set). Plain pytest collects neither file. No existing test moves.

### D-10 Shared files
The second to land rebases. `quality/setup-manifest.json` is regenerated by `make bundles`, never merged.

| Shared with | Files | The second to land |
|---|---|---|
| `source-changes` | `check_records.py`, `living-specification/SKILL.md`, the sample project | keeps both; its archive step reads every table (its D-4), so screens need no edit there |
| `architecture-coverage` | the same three, `records.yaml`, `render_records.py`, the spec `architecture-records` | keeps both sets of entries; an archive replaces a whole requirement, so the delta is copied again last (4.2) |
| `artefact-governance` | the same three; its registry `C`, `skills/project-setup/assets/templates/architecture/modules/architecture/examples/artefacts.csv` | adds the row below |
| `mutation-on-changed-code` | `team-and-briefs.md` | keeps both |

The row: `screens,Screens of the
prototype,architecture/modules/architecture/examples/screens.csv,product-discovery,architecting/use-cases,row,,,records,`.
Its `checks` are those of the row `drivers` that day. Its owner is `architecture` until 3.3 exists: the
registry's lint wants the owner's `SKILL.md`. The phase is assumed: this skill has no workflow file.

### D-11 The skill
1. Brainstorm, topics in this order (assumed): who uses it and for what; how it is done today and what
   hurts; the story from start to end; what each screen shows and lets them do; what can go wrong;
   what is out; how they will know it works.
2. Read-back with the change id it will use: the change the user names, else a new kebab-case id. A
   change that has a `proposal.md` is already shaped: a new id (assumed). On
   go: branch `feature/<id>` if none, the story to `inputs/seeds/story.md` (assumed name).
3. No model or no instances: stop before the first screen and build them with the user
   (`skills/conceptual-modelling/SKILL.md#model-validation`).
4. Copy the template to `prototype/`, `npm ci`, fill `prototype.json`; then the loop: a screen, the
   user's word, the gates, a draft row.
5. Approval: rows to `planned`, the seed (`assets/prototype-seed.md`, DEC-10's eight items as
   headings), the page reading (D-12), then ask the user: delete `prototype/`, or keep it. The branch
   merges before the EPIC is shaped (D-12).

A delivery subagent (DEC-12) runs only step 4 on an approved seed, writes nothing under `architecture/`,
and returns each gap, a new screen included, to the lead as a question. `references/stack.md`: the stack, adding a domain, shadcn (Tailwind and the `@/` alias first).

### D-12 Screens beside the checks of the other changes
Discovery ends in a pull request of its own (rows, story, seed), merged before a `proposal.md` exists;
shaping starts on a new branch. The rule holds whichever change lands first: without the checks it costs nothing.

| Check | What it reports | What the skill does |
|---|---|---|
| Guard (`source-changes` D-1, D-2) | `source changed` for `screens.csv` and any other file under `architecture/`; also `readers changed` for `readers.txt` | one line per file in the change's `evidence/decisions-log.md`: `DEC-<n> <full path>: <why>`, the readers line with the word `readers` outside the path; shaping continues the numbers |
| Fit check (`source-changes` D-6) | nothing without a `proposal.md`. In a development change `…/screens.csv: needs an architecture shape`, which no ride-along lifts; `decisions.csv` and ADR pages the same; `readers.txt` too, unless a ride-along covers it | nothing: the files are merged by then. A later edit of a screen row goes in a pull request of its own, on a branch that names no development change, as `feature/shape-cache` in that PLAN's worked example |
| Claimed row (`source-changes` D-5) | a planned row whose change has no folder | the seed keeps the folder there; a split creates the new folder in the same pull request |
| Page reading (`artefact-governance` D-6) | `make check-records` fails once planned rows are new | where the `Makefile` has `page-read`, ask the approving user to read the architecture page beside the changed tables; only on their word that they did, run `make page-read READER="<name>"` |

Because: `screens.csv` holds what the user approved, so a development change must not rewrite it. Not: an
exception for it in the fit check, since UX decisions need the same path. Assumed.

## Algorithm / approach

`prepare_model.py`:
1. Read each instance file as YAML, dates kept as strings; write it as JSON to a temporary folder.
2. `linkml-validate -s <schema> -C <class> <json>`; a failure prints `<instance file>: <message>`.
3. Any failure, of any kind: remove the output folder, exit 1 or 2.
4. Else write `types.ts`, one `<stem>.json` per file and `domains.ts`, and remove any other file there.
   An empty `schema` writes only `domains.ts`.

Worked example: `requests.yaml` lists `Request` instances with `cost: 12.50`, `raised_on: 2026-12-01`.
Output: `"raised_on": "2026-12-01"` in the JSON; `raised_on: string`, `cost: number` in `types.ts`.
Without the required `id`, step 2 names `model/instances/requests.yaml` and `id`, and every gate stops.
`SC-1,…,serves=UC-W1 UC-B1.1` renders two `serves` triples; `SC-2` serving `UC-W9` prints
`screens.csv: SC-2: serves: cites UC-W9, which no UseCase defines`.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Type rows in `mock.ts` | Add an instance to the model | No gate sees it (RISK-9) |
| Add a field to fill a screen | Ask the user | DEC-2 |
| Edit a gate's configuration to pass | Fix the code | DEC-8 |
| Write the model's path in the skill | `prototype.json` | `source-changes` moves the folder |

## Invariants

All three confirmed by the owner, 2026-12-22 (`inputs/qa.md#invariants`). Tests: static in `static_gates.py`, browser
in `browser_gate.py`, model in `test_prepare_model.py`, records in `test_check_records.py`.

| Id | Invariant | Kind | Home | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|---|---|
| INV-1 | Each domain has one mock and one live adapter, both satisfying its interface with every parameter, and screens reach it only through `domains.ts` | state | `domains.ts`, `adapter`, lint | holds: both compile; breaks: `live.ts` ignores `id` | create: a domain without `live`; update: an operation edited; replace: `live` made the mock; delete: an adapter removed; bulk or import: a screen imports an adapter; internal: the switch written wrongly | static: `test_missing_live_adapter_fails` (create, delete); `test_live_signature_fails`, `test_dropped_parameter_fails`, `test_live_any_fails`, `test_mock_missing_field_fails` (update); `test_live_is_mock_fails` (replace); `test_adapter_import_fails` (bulk); browser: `test_live_build_reads_live` (internal) |
| INV-2 | Every JSON file the prototype loads was written by the model step from instances that passed validation | state | `prepare_model.py`, lint | holds: `requests.json` generated; breaks: a typed `hand.json` | create: a JSON file added by hand; update: an instance or output edited; replace: the schema changed; delete: an instance file removed; bulk or import: many instances added; internal: a failed run leaves old output | static: `test_hand_json_fails`, one case per escape of `evidence/spike.md#escapes-after-the-plan-attack` (create); model: `test_bad_instance_fails`, `test_edited_output_is_rewritten` (update); `test_schema_change_revalidates` (replace); `test_missing_instance_fails` (delete); `test_one_bad_of_many_fails` (bulk); `test_failure_removes_old_output` (internal) |
| INV-3 | Every screen row cites at least one use case id that a row carries | state | schema, check step 4 | holds: `SC-1` serves `UC-W1`; breaks: `UC-W9` | create: a row appended; update: the cell edited or emptied; replace: the use case table removed; delete: the use case row removed; bulk or import: rows pasted; internal: none | records: `test_screen_unknown_use_case_fails` (create, bulk); `test_screen_without_use_case_fails`, `test_screen_scenario_id_fails` (update); `test_screen_missing_use_case_table_fails` (replace); `test_screen_deleted_use_case_fails` (delete) |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| LinkML or `linkml-validate` missing | `ImportError`, `shutil.which` | `prepare-model: LinkML missing; run through uv run`, exit 2 |
| `prototype.json`, schema or instance file unreadable | `OSError`, parse error | `prepare-model: cannot read <file>`, exit 2 |
| Two instance files with one stem; a domain folder not `[a-z][a-zA-Z0-9]*` | steps 1, 4 | `prepare-model: <name>: duplicate` or `not a domain name`, exit 2 |
| An instance breaks the model | step 2 | file and message, exit 1 |
| A gate rejects code | `tsc`, ESLint, Playwright | non-zero, file named; fix the code |
| Port 4173 in use | Vite `--strictPort` | `e2e` fails at start; free the port |
| Live backend fails | `getJson` throws `<path>: HTTP <status>` | the call rejects; demo on mock |
| New script, old schema; old script | D-3 | one line, exit 2; the skill says so |
| A development `proposal.md` beside unmerged screen rows | `make check-fit` names `screens.csv` | merge the rows first, in a pull request without the proposal (D-12) |
| The user has not read the architecture page | `make check-records`, `read-back` | no `page-read`; the pull request waits |
| No model or no instances | D-11 step 3 | no screen until they exist |
| No go, or no approval | D-11 | nothing written; or rows stay `draft`, no seed |

## Risks / Trade-offs

RISK-1 to RISK-7 as in `proposal.md#risks`; D-5 answers RISK-1.
- **RISK-8** `type_map` is a LinkML internal. Mitigated: the exact pin;
  `test_dates_and_decimals_are_typed` fails first.
- **RISK-9** No gate sees rows typed in `mock.ts`, nor a project that edits its own gate files. Accepted
  within three gates: the skill's rules and the user's eye on the data cover it.
- Trade-off: `npm ci` for the static gates (22 s, 146 MB in the spike) in job `validate`.

## Open Questions

Assumed, for the owner to correct: D-2, D-4, D-5, D-7's two exemptions,
D-11's topics and change id, D-10's registry phase, D-12.
