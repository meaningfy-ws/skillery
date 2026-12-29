# Decisions log: concept-classification

- 2026-12-29 · DEC-8 · Langfuse, optional and per project; no LangSmith · the owner's answer 1
- 2026-12-29 · DEC-3 · no public gold set; skillery ships the format, the method and the scoring, and publishes no accuracy figure · the owner's answer 2, against the two sets first recommended
- 2026-12-29 · DEC-11 · always a best category, with band, runner-up and assumption; no ending on "cannot tell" · the owner's answer 3, the opposite of the recommendation sent
- 2026-12-29 · DEC-12 · runs on the owner's subscription, one experiment at a time, each announced · the owner's answer 4
- 2026-12-29 · DEC-6 · five frameworks ship; the request to the BFO authors is drafted outside this repository and not sent · the owner's answer 5
- 2026-12-29 · No-gos · the line on figures of a private model reworded · it was untrue: the class count and five uncertain counts stand under *Why*
- 2026-12-29 · shape closed · the open points taken by the planner's recommendation, on the coordinator's instruction · the owner's handout arrived as a direction to test
- 2026-12-29 · DEC-4 · the handout's method taken as the base: one call for all questions, five shuffled runs, every path scored · it removes the stop, repeats, ranks every leaf, at the fewest calls
- 2026-12-29 · DEC-10 · four scale words, no "unclear"; the assumption stated · differs from the handout: the stops sat at the first questions, and offering "unknown" makes a model abstain
- 2026-12-29 · DEC-13 · a word per option on questions with several, ways out scored, OntoClean as four choices, premise as a derived field · one tree of five is binary; a copied text is not changed
- 2026-12-29 · DEC-14 · the product only orders the leaves; bands from three figures free of depth; all values are settings, uncalibrated until a project sets them · differs from the handout's fixed gap of 0.2
- 2026-12-29 · DEC-15 · the class description as an optional first step, first to be cut · the only measure for a definition that does not say
- 2026-12-29 · DEC-16 · sized for dozens to hundreds of classes; thousands are a new question for the owner · about 250,000 calls for 10,000 concepts over five frameworks
- 2026-12-29 · DEC-1, DEC-2, DEC-5, DEC-7, DEC-9 · taken as first proposed · no answer of the owner changed them
- 2026-12-29 · Appetite · LARGE, no longer provisional · the method is chosen
- 2026-12-29 · shape accepted · the owner accepted the shape and every decision taken by recommendation, DEC-10 included · the coordinator's message that opened the PLAN
- 2026-12-29 · DEC-16 · rewritten in place: the tool runs at any size, several calls at once; estimates as ranges (1,750 calls: half an hour to 2.5 hours; 50,000: 14 hours to 3 days); the line above on "dozens to hundreds" no longer holds · the first estimate assumed 10 seconds per call, one after another; the run of 19 December did 2,460 calls in about 41 minutes with six jobs at once
- 2026-12-29 · DEC-6 · no request to the BFO authors is made; BFO stays out and nothing waits for it · the owner: "Do not ask for now"
- 2026-12-29 · Capabilities · no modified capability; the use case gains the skill in `served_by` · the spec of the use case is generated from it
- 2026-12-29 · wording · "the owner" and "their" in the committed files · the coordinator's correction
- 2026-12-29 · D-1 · the package is a folder of modules behind one entry script with inline dependencies, run with `uv run`; no `pyproject.toml` in the skill; RISK-7 closed · a tracked `pyproject.toml` under `skills/` fails `tests/test_own_code_gate.py` on develop
- 2026-12-29 · D-8 · the five-word scale stays as a setting, `four` the default; the scale values are settings · the coordinator's task for the PLAN: keep it possible at no extra cost, since the owner's handout had "unclear" and a project's set may compare the two; DEC-14
- 2026-12-29 · D-13 · the upload uses HTTP with the standard library, no `langfuse` package · the repository already uploads that way; one dependency fewer
- 2026-12-29 · plan attack · `plan-attacker` on Opus: 15 counterexamples, all closed in the PLAN · the band rule became a lead ratio with limits 0.6, 0.5, 0.6, 0.9, 0.8 (D-7); a run resumes only by `--resume` and an existing folder is refused (D-9); answers are recorded in clear; the full `claude` argument list and no API key in its environment (D-11)
- 2026-12-29 · RISK-12 · the proposal, design and tasks pass the LARGE byte budget · the proposal holds 16 decisions with their reasons, the design the scoring and record rules a builder needs, and the tasks six stages
- 2026-12-29 · gate · run 1 at 8.0/10 with 21 gaps; the PLAN was revised; gap check: 21 of 21 closed · `evidence/clarity-gate.md`
- 2026-12-29 · closing round · answered · taken by the planner's recommendation on the coordinator's instruction: no gap left open; RISK-9 to RISK-13 accepted as written; merge policy as the repository's (a pull request per stage into develop, merged by the lead after review and green gates); libraries `pyyaml`, `pydantic`, `linkml-runtime`, lower bounds only
- 2026-12-29 · plan approved · the owner approved the PLAN for merge and delivery · the owner: "Yes, merge and build"

## Delivery decisions

Numbered `DD-n`, because `design.md` uses `D-n`.

- 2026-12-29 · DD-1 · stage 1 · three builders kept their context over consecutive tasks, one task per brief, in this worktree on disjoint files · rule P-0011 · undo: none needed
- 2026-12-29 · DD-2 · stage 1 · `risk=recorded`: RISK-8 and RISK-9 name this stage's files, so three review runs (correctness, design, security), with the private-content check in the brief of each · undo: none needed
- 2026-12-29 · DD-3 · 1.1 · the skill's frontmatter says `GPL-3.0` · it ships D3 under GPL-3.0, the licence in `LICENSE`; `README.md`, `THIRD_PARTY_NOTICES.md` and the other skills say Apache 2.0, which is older than this change and left for the owner · undo: one line
- 2026-12-29 · DD-4 · 1.3 · all five dependency entries are `optional: true`, and `Claude Code CLI` reads "planned" until stage 5 · only this skill needs them · undo: edit `dependencies.yaml`
- 2026-12-29 · DD-5 · 1.5 · `payload.py` is not merged into the reader; it comes with the `claude` answerer (5.1) · nothing in stage 1 builds a prompt · undo: import it earlier
- 2026-12-29 · DD-6 · 1.5 · a parent or slot defined in another file is read by its name, the slot with the default range · D-3 follows no import, and the source's reader needs them · undo: `linkml_reader.py`
- 2026-12-29 · DD-7 · 1.8 · the outcome "error" comes from `AnswererError` only, no longer from every exception · Ruff refuses a blind except (D-1); every other outcome is as imported (RISK-9) · undo: none; 5.1 raises `AnswererError` for a failure that costs one class
- 2026-12-29 · DD-8 · 1.9 · an answers file maps class, then question id, to `choice`, `confidence` and `reason`; a missing or wrong entry ends the run · an "error" outcome would hide a wrong set-up · undo: `scripted_answerer.py`
- 2026-12-29 · DD-9 · 1.10 · two modules may define one class name; the detail report names the module, `report.md` keeps the two columns of D-12 · undo: add a column
- 2026-12-29 · DD-10 · 1.11 · `--mode` and `--out` are required until their defaults arrive (stages 3 and 2); reaching `--max-calls` exits 2 with no report until stage 5 keeps answers to resume from · an option whose default changes later misleads · undo: `cli.py`
- 2026-12-29 · DD-11 · 1.9 · `SKILL.md` shows the layout of the answers file · it is the only answerer of stage 1 · undo: one section
- 2026-12-29 · DD-12 · stage 1 review · fixed: a report is written through a temporary file of an unpredictable name, never through a link (`report.py`; correctness 1, security 2) · raised from Warning to Critical: a run could overwrite the user's model, against INV-6 · undo: none
- 2026-12-29 · DD-13 · stage 1 review · fixed: `--out` is compared with the real place of every schema file read, not only with the paths given (`cli.py`, `linkml_reader.py`; correctness 2) · raised to Critical: a result could be written beside the schema, which INV-6 names as a break · undo: none
- 2026-12-29 · DD-14 · stage 1 review · fixed: the skill carries the GPL-3.0 text as `LICENSE.txt` (security 1) · raised to Critical: a release from develop would hand out D3 without its licence text · undo: remove the file with D3
- 2026-12-29 · DD-15 · stage 1 review · the other findings are under the floor, in the EPIC's follow-up issue https://github.com/meaningfy-ws/skillery/issues/1177; three are carried to a stage in `tasks.md`: the framework's id and version must reach the recorder's key (before 2.2), a repeated id or label in a framework file is refused before stage 4 imports four more, and names and reasons are escaped in the reports before stage 5
- 2026-12-29 · DD-16 · 1.3 · the source files that D-2 of `design.md` registers the skill in: `architecture/use-cases/conceptual-modeller-and-ontology-engineer/catalogue.yaml`, `architecture/modules/architecture/examples/components.csv`, and the generated `architecture/modules/architecture/pages/catalogue-map.adoc` · the integrity guard asks for a line that names them · undo: with the skill
- 2026-12-29 · DD-17 · stage 1 · merged under rule P-0009 (`merge-on: local-gates`, `ci-lanes: partial`): `--admin`, CI not waited for, in place of "merge only on green CI" (#415) · undo: none
- 2026-12-29 · DD-18 · stage 1 check · fixed: the two tests of the stage's scenario name it (`tests/test_cc_cli.py`, `tests/test_cc_run.py`), the one item the checker failed · by the lead and not a fixer, because it is two docstrings · undo: none
- 2026-12-29 · DD-19 · stage 2 · `risk=recorded` again (RISK-8, RISK-9), so three review runs with the private-content check in each brief; no tester: no invariant names one and the commands only read the user's own files · undo: none needed
- 2026-12-29 · DD-20 · stage 2 · eight of the ten findings of issue 1177 are fixed first, as one task before 2.1, because they stand in files this stage changes: the framework in an ask, escaping in the reports, the loader and the framework folder in an adapter, one base for the errors, the outcome constants, one schema given by two paths, reports written together, the imports note; two stay with the issue: repeated ids in the loader (before 4.1) and nested YAML aliases (no deadline) · undo: revert the one commit
- 2026-12-29 · DD-21 · 2.1 · `run.yaml` records the settings that act in this stage (`mode`, `runs`, `seed`, `answerer`, `answers`); each later stage adds its own · a recorded setting that does nothing misleads · undo: `settings.py`
- 2026-12-29 · DD-22 · 2.1 · the class in the key of D-9 is the whole class context, module included; a line of the mode `walk` keeps `choice`, `confidence` and `reason` per question · two modules may define one name, and the walk needs the confidence back · undo: `recorded_answerer.py`
- 2026-12-29 · DD-23 · 2.2 · a run that ends early leaves `run.yaml` and `answers.jsonl` (D-9) and exits 2 until stage 5 brings `--resume`; a refusal before the first call leaves nothing · undo: `cli.py`
- 2026-12-29 · DD-24 · 2.3 · a gold entry is refused, by name, for an unknown class or category, a class two modules define, or a class and framework given twice; an entry of a framework the run did not use is counted as not scored · a wrong entry must not lower a score unseen · undo: `gold.py`
- 2026-12-29 · DD-25 · 2.5 · `compare` takes `--gold <file>` and computes the figures itself; without it the columns that need gold are left out · D-10 gives it no source for them, and reading them back from `scores.md` could mix two gold files · undo: one option
- 2026-12-29 · DD-26 · 2.4, 2.5 · `worksheet` and `compare` refuse an `--out` that exists · a filled worksheet, or a schema, would be lost (INV-6) · undo: `cli.py`
- 2026-12-29 · DD-27 · 2.3 to 2.5 · the services compute, and the Markdown of the sheet, the scores and the comparison is written in `PKG/adapters/` · D-1: services import no adapter, and the escaping has one home · undo: none needed
- 2026-12-29 · DD-28 · licence · skillery itself becomes Apache 2.0, and this skill stays GPL-3.0 with its own `LICENSE.txt`, because it ships the D3 tree; each framework of stage 4 must be allowed under the GPL-3.0 of this skill, not under the licence of the repository · the owner's decision of 2026-12-29, passed on by the coordinator; it settles what DD-3 left for the owner
- 2026-12-29 · DD-29 · 2.3 · a gold entry for a class the run did not select is refused, and the message says that the gold file must fit the run's classes · the result lines cannot tell a class left out from a misspelt one · undo: `gold.py`
- 2026-12-29 · DD-30 · 2.4 · D3 has no category definitions, so its worksheet shows the names of the categories only; the guide of 6.1 says where the person reads their meaning · a text for a `copied` framework is not invented (D-4) · undo: none needed
