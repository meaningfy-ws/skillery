# Round 1: own-code-repository-tools (not answered)

Secondary input, kept as evidence. Nothing here is a decision until the owner answers.
Appetite on the roadmap: LARGE, so at most four rounds. Starts after `own-code-architecture` is archived.

## The problem as I understand it

The 51 Python files in `tools/` (9,035 lines) guard and build every release, and they were written
before the house standard applied to them. Once `own-code-gate` lands they sit on its list of files
still to clean, and the tests sit there with them. The seed also asks for BDD, and no test executes a
feature file. This EPIC cleans `tools/` and the tests without changing what any tool does, and
counts the feature scenarios so that the BDD decision rests on a number.

## What I read

`openspec/changes/archive/2026-12-26-own-code-gate/` (proposal, inputs, decisions log; DEC-6, DEC-7), the roadmap row,
the audit of 2026-12-25, issues 690 and 691, rules P-0013, P-0017, P-0018, P-0019, P-0020, the
scaffold's `ruff.toml.tmpl` and `mypy.ini.tmpl`, and `tools/` itself.

## What I measured

On this branch at 28a7d687, 2026-12-25, after PR 1060 and PR 1061, with the scaffold's settings
(Ruff 0.17.5, mypy strict, Python 3.11, read-only).

| Fact | Figure |
|---|---|
| `tools/` | 51 files, 9,035 lines, 546 functions; 48 over 25 lines, 3 over 50; 453 fully annotated (83%) |
| Ruff findings in `tools/` | 286 in 35 files; 186 are magic values; 88 are in `repo_lint/lint.py` |
| Strict type errors in `tools/` | 413 in 33 files; three rules (`type-arg`, `no-untyped-call`, `no-untyped-def`) make 352 |
| Largest file | `tools/repo_lint/lint.py`, 2,234 lines, 110 functions; 41 commits touched it in 30 days |
| Scenario, trigger and Langfuse tools | 19 files, 1,988 lines, 103 of the 286 Ruff findings |
| Standard markers in `tools/` | 28 dataclasses, 0 Pydantic models, 9 exception classes in no `exceptions.py`, 24 `print` calls, about 855 string-key lookups, 0 ports |
| Tests | 190 Python files, 47,983 lines, 3,765 test functions; 57 of the 156 test modules name `tools/` |
| Ruff findings in the tests | about 1,150 in 134 files; 851 are composite assertions (`PT018`) |
| Feature files under `tests/` | 61 files, 607 scenarios: 18 agent files (166), 36 others (382), 7 manual (59); none executed |
| Who names a feature file | the lint requires one per agent (`tests/features/agents/`); 17 test modules name one |

Not measured: test coverage of `tools/` (the gate runs none), and strict types on the tests (the gate
EPIC found mypy stops on the fixture packages).

## Questions for the owner

### Q1 Where is the finish line for `tools/`?

The standard has parts a check can see (Ruff, strict types) and parts it cannot (models over dicts,
logging, layers).

- **A (recommended)** Every file of `tools/` leaves the gate's lists, plus three structural changes
  the figures point to: `lint.py` split into the `checks/` package that already exists, the nine
  exception classes moved to one module per package, and the existing dataclasses used where a file
  is read into a dictionary today. Reason: it removes the measured gap and extends what is there,
  without a new dependency in tools that CI runs with only `pyyaml` and `pytest`.
- **B** A, plus the standard as written: Pydantic models for the 855 lookups, logging in place of the
  24 `print` calls, four layers in every package. Cost: a new dependency, and the `print` calls are
  the tools' output.
- **C** Only leave the lists; `lint.py` stays one file of 2,234 lines.

### Q2 How much of the tests is in this EPIC?

The roadmap says "`tools/` and the tests". 134 test files have Ruff findings, and three quarters of
the findings are one rule, the composite assertion.

- **A (recommended)** All test files leave the Ruff list, the tests of `tools/` first. The change is
  mechanical: assertions are split, nothing is deleted, the number of collected tests does not fall.
  Reason: one method applied once, and the tests of the shipped scripts are clean before the last
  EPIC starts refactoring against them.
- **B** Only the 57 test modules of `tools/`; the others go with `own-code-shipped-scripts`.
- **C** A, plus the audit's test cuts (the 16 `*_text.py` files, the duplicates of standard tools).
  The gate EPIC excluded these as work in progress elsewhere.

### Q3 Is any part of `tools/` left out because it may be deleted or replaced?

The audit called the scenario, trigger and Langfuse tools "tooling around tooling" (its T3) and listed
lint checks that a standard tool could do. Refactoring code that is then deleted is waste.

- **A (recommended)** Nothing is left out and nothing is deleted or replaced here. Reason: the
  scenario and Langfuse tools are live: 27 commits touched them in the last 14 days, and
  `delivery-telemetry`, archived on 2026-12-24, builds on Langfuse; a replacement changes behaviour,
  which this EPIC forbids.
- **B** The scenario, trigger and Langfuse tools stay on the list untouched until you decide their
  fate. This removes 1,988 lines and a third of the Ruff findings from the work.
- **C** You name here what to delete first; the deletion is its own small change before this EPIC.

### Q4 What does sorting the feature files produce?

DEC-7 of the gate EPIC: sort the scenarios into code and agent scenarios here, then decide on BDD.

- **A (recommended)** A table in the EPIC's evidence: per feature file, how many scenarios are about
  code a test could run, about an agent's behaviour, or manual, with the rule used to tell them
  apart. No feature file is edited. Reason: the decision needs a count, the lint and 17 test modules
  name these files, and a tag is only useful once scenarios are executed.
- **B** A tag on every feature or scenario (`@code`, `@agent`, `@manual`) and a lint check that each
  has one. It stays true as scenarios are added; it edits 61 files.
- **C** Files moved into folders by kind. It breaks the paths that the lint and the tests name.

### Q5 Where is the BDD decision taken, and what may follow it here?

- **A (recommended)** The EPIC ends by putting the count and a recommendation to you. If you choose
  executable scenarios, that is a new EPIC on the roadmap. Reason: the EPIC is LARGE already, and its
  size should not depend on a number nobody has yet.
- **B** The decision is taken in the middle of this EPIC, and the code scenarios of `tools/` become
  executable here.

### Q6 What must the EPIC prove? (test scenarios)

My proposal; name what is wrong or missing.

1. Each tool gives the same result before and after: `make lint` on the repository and on every lint
   fixture has the same exit code and the same messages, and each generator (`bundles/`, the
   catalogue map, the artefact overview, the roadmap page, the setup manifest) writes the same bytes.
2. A lint check that fired on its negative fixture before still fires after `lint.py` is split.
3. The full suite collects at least as many tests after each area as before, with none newly skipped.
4. A file that left a list stays clean: a finding added to it fails `make validate` (the gate's own
   scenario, reused).
5. Before an area is refactored, the lines to be changed are run by a test; where they are not, a
   test that records the present behaviour is added first.
6. The sorting table adds up to the number of scenarios in the feature files.

### Q7 Which facts must stay true? (invariants)

My proposal, each checkable by a test.

1. Same input, same output, for every command of `tools/`. Holds: `lint.py` split, messages equal.
   Breaks: a reworded message or a changed exit code.
2. The names other code imports stay importable. Issue 690: an outside repository calls 13 functions
   of `tools.repo_lint` by name. Holds: a function moved and re-exported. Breaks: a renamed function.
   The two result shapes of the lint are not unified here; that is issue 690.
3. No test is removed, skipped or weakened. Holds: one composite assertion split into two. Breaks: an
   assertion dropped in the split.
4. `tools/` gains no runtime dependency (only under Q1 A or C).

Do you accept these four, and is there another?

### Q8 What could go wrong around this work? (risks)

| Risk | Likely | Harm | What I propose |
|---|---|---|---|
| A lint check silently stops firing after the split (it happened in issue 469) | possible | high: broken skills reach a release | prove it with Q6 items 1 and 2 before and after |
| `lint.py` is edited by most changes (41 commits in 30 days), so the split conflicts with open work | likely | medium | the split is one pull request, merged when no other is open, as the gate EPIC does for the reformatting |
| `tools/roadmap` is called by the unattended lead; a fault stops delivery | unlikely | high | it is the last area, with its outputs compared first |
| The work outgrows LARGE | possible | medium | areas are done in order, each in its own pull request; an area not reached stays on the list and the EPIC says so |
| Splitting 851 assertions by an automatic fix changes a test | unlikely | medium | the count of collected and passed tests is compared per pull request |

Which do you accept, and what is missing?

## Decided by recommendation (assumptions; say only what is wrong)

1. Kind: development, as the gate EPIC.
2. Behaviour unchanged is a no-go line: no new feature, no reworded output, no fix of a bug found on
   the way (it becomes an issue).
3. Areas, smallest first to prove the method: single-file tools, packaging and generators, the
   scenario tools, `repo_lint`, then `roadmap`. One pull request per area, not per script as issue
   691 says: 51 pull requests would cost more than they protect.
4. Each cleaned file leaves the gate's list in the pull request that cleans it (gate DEC-3).
5. Magic values (186) become named constants beside their use, not a shared constants module.
6. Reuse named for the work: skills `refactoring` and `working-effectively-with-legacy-code` (issue
   691), the `checks/` package and its `CheckResult`, the lint fixtures as the negative tests,
   `mutate_changed` on demand. No new tool or script is planned.
7. Issue 690 (a callable skill lint) stays its own issue after this EPIC.
8. No PLAN is derived until `own-code-architecture` is archived (rule P-0017).

## What cannot be answered well before the earlier EPICs are delivered

| Question | Waits for | What I assume until then |
|---|---|---|
| The baseline of the success measure: how many files of `tools/` and the tests are on the lists, for which rules | `own-code-gate` delivered (its reformatting and its lists change today's 286, 413 and 1,150) | the measure is "list entries for `tools/` and `tests/` at the archive of `own-code-gate`, to zero"; the figure is filled in when the PLAN is derived |
| Whether a cleaned file can leave the list without a decision line | `own-code-gate` DEC-8 delivered | yes, as DEC-8 says |
| The areas of `tools/`, their boundaries, and whether `tools/roadmap` counts as repository-only or as shipped | `own-code-architecture` delivered (its records name each tool and who runs it) | the audit's areas, and `tools/roadmap` in this EPIC as the last area (assumption 3) |
| The BDD decision itself | the sorting inside this EPIC | not asked now (Q5) |
