# Round 1: own-code-shipped-scripts (as sent; the answer is in `qa.md`)

Sent 2026-12-25 by the planner through the coordinator. Appetite LARGE allows four rounds. The
recommendations are the planner's; what the owner decided is in `qa.md`.

## What was read

- The owner's seed and `openspec/changes/own-code-gate/` (proposal, `inputs/`, decisions log); its
  DEC-6 (four slices) and DEC-7 (option C).
- `openspec/roadmap.yaml`, initiative `own-code-standard`: this EPIC is LARGE and starts after
  `own-code-repository-tools` is archived.
- The Python audit of 2026-12-25 and issues 691 and 690.
- `design-by-contract`, `cosmic-python` (*When not to layer*), the scaffold's `ruff.toml.tmpl`,
  `check_port_contracts.py` and `mutate_changed.py`.

## The problem

Two thirds of skillery's product Python runs in other repositories, and some of it runs unattended
and merges code. It does not meet the standard we ask of every scaffolded project. After
`own-code-gate`, these files sit on the gate's lists of files still to clean; this EPIC is where they
leave the lists. A fault made while cleaning them is silent in every project that has a copy.

## Measured on this branch (28a7d687), 2026-12-25

Scope measured: tracked Python under `skills/`, 70 files, 13,976 lines, in 14 skills.

| Measure | Figure |
|---|---|
| Ruff 0.17.5 findings, scaffold settings | 600 in 60 of 70 files; 395 are magic values (`PLR2004`) |
| Largest areas | `project-setup` 143, `session-retrospective` 112, `rulebook` 84, `meaningfy-git-workflow` 67, `platform-realisation` 56, `epic-delivery` 40 |
| Functions fully annotated | 501 of 876 (57%); five skills have none (`session-retrospective`, `formal-reasoning`, `test-suite-care`, `stack-operations`, `service-reliability`) |
| Functions over 50 lines | 10 |
| Ports | 8, in three places: `platform_state` 4, `portfolio` 3, the `config_resolver.py` template 1 |
| Use of icontract | none |
| Imports outside the standard library | none in `platform_state`, `rulebook`, `meaningfy-git-workflow`, `development-style`; `yaml`, `linkml`, `clingo`, `click`, `jinja2` in others |
| Exception classes; `print` calls | 31; 192 |
| Tests | every script is named by at least one test file, except `config_resolver.py`; coverage and mutation score not measured |

Not measured: strict mypy per file (the gate EPIC measured about 1,700 errors for all product code),
and anything the reformatting of `own-code-gate` will change.

## Senior-developer questions (rule P-0020)

- **Already implemented?** No. Parts exist: the gate's lists (after `own-code-gate`), a shared
  contract suite per port as the scaffold's `check_port_contracts.py` requires it, and
  `make mutate-changed` in the scaffold.
- **Really needed?** For the scripts that gate, merge or write (scaffold checks, lead and claim
  scripts, rulebook, platform tool): yes, a fault there reaches every project. For helpers used in 0
  to 5 sessions elsewhere: only as far as leaving the lists.
- **An abstraction to extend?** Yes, the three above. Nothing new is needed to start.

## Questions for the owner

### Q1. When is a shipped script "at the standard"?

The standard has rules a tool checks and rules only a review checks, and single-file scripts are
exempt from the four layers.

- **A (recommended)** The script is off both lists of the gate: clean for Ruff and strict types
  under the scaffold's settings, behaviour unchanged. Functions over 50 lines are split.
- **B** A, and the review-only rules where they fit one file with no dependency: records passed
  between functions become dataclasses, each script's exceptions sit in one place.
- **C** The full standard: Pydantic models, four layers, logging in place of `print`.

Why A: it is the finish line the gate already measures; two thirds of the findings are magic values,
so A already names the constants; B and C have no recorded failure, and C adds dependencies to
scripts that are copied into other repositories.

### Q2. What does "contracts on the ports" mean here?

There are 8 ports and no contract on any. The house rule puts icontract on the port, and
`platform_state` imports nothing outside the standard library.

- **A (recommended)** One shared contract suite per port, inherited by the test of every adapter and
  fake, as `check_port_contracts.py` asks of scaffolded projects. No runtime dependency.
- **B** icontract pre- and postconditions on the 7 ports of the two packages; the packages gain a
  dependency that every user must install.
- **C** No contracts; the existing tests stay.

Why A: it extends a check we already ship, it catches the fake that drifts from the adapter, and it
keeps the invariant of `own-code-gate` that a shipped script imports only what it imports today.

### Q3. How do we know a script's behaviour is pinned before it is changed?

A type fix or a split function can change what an unattended script does (RISK-4 of
`own-code-gate`, deferred to this EPIC).

- **A (recommended)** Before a script is changed, the mutation run on demand is run on it; a
  surviving mutant in a line that will change gets a characterising test first. The existing tests
  are otherwise trusted.
- **B** The existing tests are trusted as they are.
- **C** Every script gets recorded runs (arguments in; exit code, output and written files out),
  compared before and after.

Why A: it uses a tool we have, it adds tests only where the evidence says one is missing, and it
does not grow the suite the audit already calls slow.

### Q4. What is one pull request?

Issue 691 says one script per pull request; there are about 50 scripts and packages in 14 skills
(26 single scripts, 3 packages, 23 files of the scaffold).

- **A (recommended)** One skill's scripts per pull request, and one script per pull request for the
  scripts that run unattended (lead, hand-over, claim, merge command, the integrity guard).
- **B** One script per pull request everywhere, as the issue says.
- **C** One pull request per stage of the PLAN.

Why A: a fault is traced to one skill, the risky scripts stay alone, and it is about 20 pull
requests in place of 50 (estimate).

### Q5. Test-scenario interview: what must this EPIC prove?

Proposed; confirm, strike or add:

1. A script taken off the lists has no Ruff or strict type finding, and `make validate` fails when
   one is added to it.
2. For each cleaned script, the same arguments give the same exit code and the same output as
   before.
3. Each adapter and each fake of a port passes that port's contract suite; a fake that returns the
   wrong kind of object fails it.
4. A scaffolded project still receives each check under the same file name, and its `make validate`
   passes on a fresh scaffold.
5. No shipped script gains an import from outside the standard library.
6. `@manual`: after the lead and claim scripts are changed, one unattended delivery run on a test
   item starts, claims, and stops at its merge step as before.

### Q6. Which facts must stay true?

Proposed; confirm, strike or add:

- **INV-a** The same call gives the same exit code, output and written files before and after. Holds:
  a magic value gets a name. Breaks: a message is reworded.
- **INV-b** A shipped script imports only what it imports today. Holds: a function gains
  annotations. Breaks: a fix adds `pydantic` to a scaffold check.
- **INV-c** Each shipped file keeps its path, name and command line. Holds: a function inside it is
  renamed. Breaks: `check_records.py` is split in two while the scaffold copies one.

### Q7. What could go wrong around this work?

Proposed, the planner's estimates; say which to accept, and what is missing:

| Id | Risk | Likely | Harm | What we do |
|---|---|---|---|---|
| RISK-1 | A cleaned unattended script merges, claims or stops wrongly | unlikely | high | pinned first (Q3), changed last, alone in its pull request, with the manual run of Q5.6 |
| RISK-2 | Scaffolded projects see every changed check as different at upgrade | certain | low | the changelog names the files; `check-setup` gates nothing |
| RISK-3 | Another open EPIC edits the same script | likely | medium | a script with an open change is skipped until that change lands (issue 691) |
| RISK-4 | A type fix uses syntax a script's lowest Python version lacks | possible | medium | the PLAN records each script's lowest version and type-checks against it |
| RISK-5 | The method proven in `own-code-repository-tools` differs from what this shape assumes | possible | medium | the PLAN is derived only after that EPIC is archived; a change of the bet is logged as a re-shape |

## Decided by recommendation (assumptions; say so if one is wrong)

- **Scope is tracked Python under `skills/`**, 70 files. Left out: the shell scripts (1,152 lines),
  the mods (TypeScript, 3,392 tests of their own), and `tools/roadmap`, which is packaged for users
  but lies in `tools/` and so belongs to `own-code-repository-tools` (DEC-6).
- **Kind:** development. **Appetite:** LARGE, as the roadmap says.
- **Order:** helpers with few users first; then the two packages with ports (`portfolio`,
  `platform_state`); then the scaffold checks; last the rulebook, the git scripts and the lead
  scripts.
- **No script is deleted.** The audit's cut T5 (the least-used helpers) is a separate decision.
- **`print` stays** where it is a command's output.
- **`tests/test_portfolio_layers.py` stays**, though it repeats by hand what an import contract would
  check, because `own-code-gate` DEC-2 keeps import contracts out of our gate.
- **Success measure:** files under `skills/` on the gate's lists, from the count at the start to 0;
  tests passed, same or more; no new import.
- **No change to any feature file, skill prose, hook or command line.**

## What cannot be answered well before `own-code-repository-tools` is delivered

- **BDD for these scripts.** DEC-7 sorts the feature files in that EPIC and decides afterwards
  whether code scenarios become executable. Assumed until then: this EPIC changes no feature file and
  adds no step definition.
- **Q3 and Q4.** That EPIC proves the method on code where a fault stays here. Its answer to "what
  counted as pinned" and "how large a pull request reviewed well" may correct ours. Assumed: the
  recommendations above.
- **The baseline of the success measure.** The lists do not exist until `own-code-gate` is
  delivered, and the reformatting changes the files. Assumed: today's 60 of 70 files with a Ruff
  finding, re-measured when the PLAN is derived.
- **The order.** `own-code-architecture` records who runs each script. Assumed: the audit's "not
  safe" list names the load-bearing ones.
