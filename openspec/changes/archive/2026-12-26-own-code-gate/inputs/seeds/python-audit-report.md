# Python code and test audit of skillery

Measured at commit `c2d456e5` (develop, 25 Dec 2026). Read-only: no repository file was changed.

## The problem, in four sentences

The gate is slow because of about 300 tests, not because of 6,200. Those 300 tests (5% of the count)
take 73% of the test time, and 297 tests that each run `scaffold.sh` from scratch take 52% of it.
Most tests do **not** pin prose: about 10% do, and they cost 2% of the time. You cannot remove 80% of
the code, because two thirds of it is run by users in other repositories; you can remove about 80% of
the gate's test time without deleting a single test.

## Summary table

| Question | Measured answer |
|---|---|
| Python in the repository | 72,655 lines: 23,109 product (122 files), about 47,900 tests, 1,600 fixtures and archived inputs |
| Test to product ratio | 2.1 lines of test per line of Python; 1.9 for the mods (TypeScript) |
| Python tests | 6,215 cases from 3,700 test functions in 161 files; 6,153 passed, 62 skipped |
| Mod tests | 3,392 Node tests, 34 seconds in total (gate log). Not a problem |
| Test time | pytest is about 12 of the gate's 16 minutes (gate logs: 6.6 to 16 minutes per run) |
| Where the time goes | 98% in the 40% of tests that start a process; 52% in 297 scaffold runs |
| Tests that pin prose | 603 cases (9.7%), 1.9% of the time |
| Temp files | 1.8 GB in my run; two mutation tests write 625 MB of it |
| Code only this repository needs | 7,900 of 23,100 Python lines (34%); the rest ships to users |
| Growth | 97 test functions on 1 Oct, 1,037 on 1 Dec, 3,456 this morning, 3,770 now |
| Can 80% of the code go? | No. At most 34% is repository-only, and it is the cheap third |
| Can 80% of the tests go? | By count: no, about 2% is free and about 38% is a trade (estimate). By time: yes, about 80% |

How I measured: one full `pytest` run in a scratch clone (10 workers, machine load 45 to 60), with a
plugin that recorded, per test, its duration, the repository files it opened and the commands it
started. Shares of time are shares of summed test seconds (5,539). Minutes are share times 12 minutes
and are **estimates**.

## 1. What the Python code is

Lines are product code without tests. "Used elsewhere" counts Claude Code sessions on this machine, in
projects other than skillery, whose commands call the script (from the local transcripts).

| Area | Lines | What it does | Who runs it | If deleted |
|---|---|---|---|---|
| Scaffold checks and templates (`project-setup`) | 3,867 py, 821 sh, 2,457 template | Creates a repository and copies 15 check scripts into it (test integrity, records, port contracts, style, specs) | Every scaffolded project, in its own gate; skillery's `check-records` too | New repositories get no gate; existing ones keep their copies but get no fixes |
| Repo lint (`tools/repo_lint`) | 3,547 | About 70 checks of skill frontmatter, bundles, links, budgets, workflows, plans | Only this repository's gate | Nothing for a user; broken skills and links reach a release |
| Navigator mod | 6,319 TypeScript | Hooks that hold a Claude Code session to its workflow | Every user who installs the bundle; 1,770 sessions elsewhere show its hook | The guard and progress line stop |
| Other mods (6) | 1,033 JS | Deny shell edits, poll loops, noisy reads; load rules; tag traces | Every user of `meaningfy-core`; up to 5,304 sessions elsewhere | The denials stop |
| Lead and stage scripts (`epic-delivery`) | 1,311 | Precheck, hand-over check, stop and feed hooks, merge command | The roadmap lead and every delivery session; 102 to 143 sessions elsewhere | Unattended delivery stops |
| Git scripts (`meaningfy-git-workflow`) | 1,155 | Worktree claim, branch census, close-out | Lead and delivery sessions; claim: 243 sessions elsewhere | Two sessions can write one worktree |
| Roadmap (`tools/roadmap`) | 1,297 | Reads `roadmap.yaml`, derives positions, the queue and the page | Packaged as `skillery-roadmap`; the lead's precheck calls it | The lead has no queue |
| Rulebook (`rules.py`) | 1,218 | Reads and writes the owner's rule notes | Every session with `rules-first`; 751 sessions elsewhere | Rules cannot be loaded or learned |
| Platform tool (`platform_state`) | 2,458 | Captures, compares and loads NocoDB, n8n and Appsmith state, with a secret gate | A low-code project; 2 projects elsewhere so far | Low-code state is no longer versioned |
| Scenario runner, triggers, Langfuse | 1,988 | Runs paid model scenarios and uploads scores | This repository; one other project (39 sessions) | No measured skill behaviour |
| Catalogue map, artefact overview | 1,423 | Generates two documentation pages | Only this repository | Two pages go stale |
| Retrospective scripts | 1,157 | Digest transcripts into cost tables | A user of the skill; 12 sessions elsewhere | No delivery cost report |
| Packaging (`bundle_gen`, docs site, manifest) | 790 | Renders `bundles/`, the marketplace file, the docs release | Only this repository's gate and release | No release |
| Portfolio facts | 676 | Facts report over open EPICs | A user of the skill; 3 sessions elsewhere | Review falls back to reading |
| Test mapper (`test-suite-care`) | 332 | Phase times, overlap, map refresh | A user of the skill; 96 sessions elsewhere | No evidence for test cuts |
| Small skill scripts (LinkML Neo4j, formal reasoning, prototype, devops, style) | 2,099 | One helper each | A user of that skill; 0 to 5 sessions elsewhere | That one helper is gone |
| `migration_facts`, `pr_trace`, `spine_ids` | 225 | One migration check, one PR check | Only this repository | Nothing for a user |

`bundles/` holds another 7,352 lines, all generated copies. Archived changes hold 1,449 lines of old
trial scripts; I did not verify that no test reads them, so they are not on the list of cuts.

## 2. Where the tests come from

By kind of test file (each of the 161 files put in one kind):

| Kind | Cases | Share | Time share |
|---|---|---|---|
| Behaviour of code users run (scaffold, checks, lead, rulebook, platform, roadmap, skill scripts) | 3,796 | 61.1% | 90.2% |
| The repository's own lint | 923 | 14.9% | 1.6% |
| The repository's own tools (scenario runner, packaging, inventory, docs site) | 892 | 14.4% | 6.4% |
| Text and data files of skills, agents, specs, docs (prose pinned by a test) | 603 | 9.7% | 1.9% |
| Generated from feature scenarios | 0 | 0% | 0% |

- **No test is generated from a feature file.** The 5,966 lines of `.feature` files are documents; no
  `pytest-bdd` step runs them here.
- **Parametrised blow-up is real but free.** 3,700 functions give 6,215 cases; 491 functions have more
  than one case. The 21 largest give 735 cases and take 127 seconds together. One function,
  `test_action_gets_its_tier`, is 112 cases in 0 seconds. The count looks alarming; the cost is nil.

By what a test actually touches (from the trace):

| What the test does | Cases | Share | Time share |
|---|---|---|---|
| Pure unit test, opens no repository file | 2,874 | 46.2% | 0.9% |
| Starts a process (a script, git, make, node) | 2,503 | 40.3% | 97.9% |
| Reads skill, agent, doc or spec text in-process | 504 | 8.1% | 0.7% |
| Reads other repository data or templates | 334 | 5.4% | 0.6% |

The slow part, by file:

| Test file | Cases | Time share |
|---|---|---|
| `test_project_setup_templates.py` | 354 | 38.1% |
| `test_check_records.py` | 100 | 9.1% |
| `test_mutate_changed.py` | 40 | 6.2% |
| `test_prepare_model.py` | 47 | 4.1% |
| `test_lead_precheck.py` and its adversarial file | 155 | 5.6% |
| `test_setup_manifest.py` (one test, 157 seconds) | 2 | 2.8% |
| The other 155 files | 5,517 | 34.1% |

## 3. What could go, ranked by minutes saved

### Safe now

| # | Cut | Code lines | Tests removed | Minutes saved (estimate) | Risk |
|---|---|---|---|---|---|
| S1 | Build each scaffold once per flag set and give each test a copy | 0 | 0 | 4 to 5 of 12 | None to coverage. 297 tests run `scaffold.sh`; 308 of 334 runs use the same two project names |
| S2 | Stop the two mutation tests from writing a full environment into temp | 0 | 0 | 0; temp falls by 625 MB of 1.8 GB | None |
| S3 | Replace `test_setup_manifest`'s 157-second freshness test by "regenerate, then `git diff --exit-code`" in the gate, as `bundles/` already does in CI | 0 | 1 | 0.3 | None: same check, run once |
| S4 | Delete the 16 `*_text.py` files | 0 | 121 (1,393 lines) | 0 | Low, see below |
| S5 | Delete `migration_facts.py` and its test | 133 | 11 (64 lines) | 0 | None: a one-time migration check of 16 Dec, called by nothing |

On S4, bluntly: these tests copy a paragraph of a skill into a test and assert that it is there
(`test_head_to_tail_text.py` holds 19 such paragraphs). All 16 commits that touched that file changed
the prose in the same commit: the test is edited each time the text is, so it tells you only that
somebody edited both. The history has two cases where a text test forced a rewording (`f890c7aa`,
`79ff7248`); that is the whole catch. A forbidden phrase is a job for a Vale rule, which the scaffold
already ships and this repository does not run on itself.

### A trade-off you must weigh

| # | Cut | Code lines | Tests | Minutes saved (estimate) | Fault no longer caught |
|---|---|---|---|---|---|
| T1 | Run the slowest 300 tests only in CI and nightly, not in the local gate | 0 | 0 removed, 300 moved | 6 to 9 after S1 | A scaffold fault shows after the push, not before. Issue #315 records this exact loss: a moved test took the only guard of a security refusal with it |
| T2 | Delete the 13 adversarial test files | 0 | 866 (4,457 lines) | 0.6 | Input attacks on the guards. Example: #1017 closed bypasses of the test-integrity guard (an emptied parametrize list passed) |
| T3 | Delete the scenario runner, trigger and Langfuse tools | 1,988 | 568 (4,499 lines) | 0.2 | Nothing for a user. You lose paid scenario runs; a kept folder holding the login token was one of its fixed faults (`375fd5ea`) |
| T4 | Keep the lint, delete its tests | 0 | 923 (5,120 lines) | 0.2 | A lint check that stops firing. Example: #469, the parser read "Not VERY LARGE" as VERY LARGE |
| T5 | Delete the least-used helpers (LinkML Neo4j, formal reasoning, devops check, prototype model step) | 1,500 | 208 | 0.5 | Those helpers; each was called in 0 to 5 sessions outside this repository |

### Not safe

| Area | Why it is load-bearing |
|---|---|
| Scaffold checks | Copied into every new repository as its gate. `eb9a216b` (#801): the port contract check passed an untested implementation. A fault here is silent in every project |
| Lead, hand-over and claim scripts | They run unattended and merge code. #741: a claim read as dead, so a second session started the same item. #283 and #407: the merge command merged before CI was green |
| Platform secret gate and `load` | It writes to live systems and keeps secrets out of git. `54cf968e` (#973): `load --destroy` now refuses to remove a table |
| Rulebook | 5,127 commands in other projects; it writes your rule notes |
| Navigator and the deny mods | They decide what a session may do. Their 3,392 tests cost 34 seconds |

## 4. Could we get rid of 80%?

**Of the code: no.** 15,200 of 23,100 Python lines (66%) and all 7,352 lines of mods run in other
repositories. The repository-only third (lint, packaging, inventory, scenario runner) is what makes a
release safe, and its tests cost 8% of the time. Defensible deletions: S5 and, if you accept the
trade, T3 and T5: about 3,600 lines, or 16% of product Python (estimate).

**Of the tests by count: partly.** Free: 133 cases (2%). With every trade-off above, about 2,350 cases
(38%, estimate, overlaps removed) and about 21,000 of 47,900 test lines. That buys about 1.5 minutes,
because the tests you could drop are the fast ones.

**Of the test time: yes, about 80%.** The smallest set that gets most of it:

1. S1, share the scaffolds: 12 minutes to about 7 (estimate).
2. T1, move what is still slow to CI and nightly: to about 3 minutes locally (estimate).
3. S2, the two mutation tests: temp from 1.8 GB to about 1.2 GB.

None of the three deletes a test. Deleting tests is the wrong lever for the 16 minutes.

## 5. The senior-developer questions

**What duplicates a standard tool?**

| Own code | Standard tool that does it |
|---|---|
| Text tests on forbidden or required phrases | Vale rules (already shipped to scaffolds) |
| Lint checks of frontmatter keys, types and lengths | JSON Schema with `check-jsonschema`; only the cross-file checks need code |
| `broken_links` in the lint | The strict Antora build already fails on a broken xref; `lychee` covers Markdown |
| Five "is the generated file fresh" tests | One "regenerate and `git diff --exit-code`" step |
| `test_commit_style.py`, `pr_trace.py` | commitlint, a GitHub ruleset and a PR template |
| `phase_times.py` | `pytest --durations` and the JUnit report |
| `tests/changed.py` in the scaffold | `pytest-testmon` or `pytest-picked` |
| Branch census and close-out, in part | GitHub's "delete head branch on merge" and `git branch --merged` |
| `docs/stage_use_cases.py` | A byte-identical copy of the scaffold template; one of the two is surplus |

Not duplicates: the scaffold checks, the claim and lead scripts, the platform tool and the rulebook.
OpenSpec's own validation covers file structure only; the plan budget and shape checks go beyond it.

**What exists only to guard this repository's own process?** Repo lint, bundle generator, docs site
publisher, catalogue map, artefact overview, setup manifest, scenario runner, trigger tools, Langfuse
uploads, `migration_facts`, `pr_trace`: 7,900 lines of code and about 1,800 tests. The lint and the
bundle generator earn their place; the rest is tooling around tooling.

## 6. Quality of the code against the Meaningfy standard

Asked during the audit. Measured on the 122 product files with the scaffold's own `ruff.toml` and the
countable rules of `cosmic-python`.

| Standard | Measured | Verdict |
|---|---|---|
| Small functions (under 25 lines) | 8% of 1,431 functions are longer, 1% over 50 lines | Good |
| House Ruff rules | About 860 findings, 576 of them magic values | Fails |
| House formatter | 111 of 432 files would be reformatted | Fails |
| Strict typing | 67% of functions fully annotated; `session-retrospective` 0 of 58 | Partly |
| Models over dicts | 0 Pydantic models, 56 dataclasses, about 1,600 string-key lookups | Fails as written |
| Four layers | Two packages are layered; the rest are single-file scripts, which the standard exempts | Mostly exempt |
| Exceptions in `exceptions.py` | 39 exception classes, no such file | Fails |
| Logging, not `print` | 218 `print` calls, 7 logging calls | Fails as written |
| Tests: one assertion per `assert` | 850 composite assertions | Fails |

The code is short, readable and heavily tested. The gap is enforcement: `make validate` runs no Ruff,
formatter, type checker, Semgrep, import contract or coverage on skillery's own code, so scaffolded
projects are held to rules this repository is not. Part of the gap is deliberate: the scaffold checks
are standard-library only because they are copied into other repositories.

## What I did not check

- Wall time of the other gate steps (docs build, mod type check); only lint (11 s), records (2 s) and
  the Node tests (34 s, from a gate log) are timed.
- Coverage and mutation score: I do not know which tests are redundant with each other.
- Whether S1 is as simple as it looks: scaffold flags beyond the project name were not traced.
- Use outside this machine: the "used elsewhere" figures are this machine's transcripts only.
- mypy (not installed), the house Semgrep rules, and the review-only principles of `cosmic-python`.
- CI run time on GitHub; all timings are local, on a machine under heavy load.
- Each test's worth one by one: kinds are assigned per file, so a mixed file counts as one kind.

Raw data: `/var/tmp/python-audit/` (`junit.xml`, `rows.json`, `trace/`, `analyse.py`, `analyse2.py`).
