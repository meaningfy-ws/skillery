# Q&A record: own-code-shipped-scripts

need: no; parts exist (the gate's lists of `own-code-gate`, the contract suite shape of `check_port_contracts.py`, the scaffold's `tests/mutate_changed.py`) · needed by every project that runs a copy of these scripts, and by the owner whose unattended lead merges with them · extends those three · smallest: each script under `skills/` leaves the gate's lists with its behaviour unchanged, and each port of the two packages gets one contract suite; left out: Pydantic models, layers, icontract at run time, logging, executable feature files, shell scripts, mods, `tools/`

fit: 4 · development shape · consulted: ADR-0021, ADR-0022, `own-code-gate` DEC-1 to DEC-8

The round as sent, with the measurements, is `round1.md`.

## Round 1 (answered, 2026-12-25)

The owner, relayed by the coordinator, verbatim: "Accept all as recommended (Recommended)".

The coordinator's reading, which this record follows: every question is answered with the
recommended option; the proposed scenarios, invariants and risks are accepted as proposed; the listed
assumptions stand. The owner saw a combined round of three EPICs with `round1.md` attached; it said
that the recommendations stop short of Pydantic models, icontract at run time and executable feature
files, and the owner chose that lighter line.

Before the answer came, a notice of the run told the planner to decide the round itself. The planner
did not, and wrote nothing until the answer above.

## Q1: When is a shipped script "at the standard"?
- Asked because: the standard has rules a tool checks and rules only a review checks, and single-file
  scripts are exempt from the four layers
- Options: A off both lists of the gate, behaviour unchanged, functions over 50 lines split · B also
  dataclasses for records and one place for exceptions · C the full standard with Pydantic and layers
- Answer: A
- → DEC-1

## Q2: What does "contracts on the ports" mean here?
- Asked because: the house rule puts icontract on the port, and `platform_state` imports nothing
  outside the standard library
- Options: A one shared contract suite per port, no runtime dependency · B icontract on the 7 ports ·
  C no contracts
- Answer: A
- → DEC-2

## Q3: How do we know a script's behaviour is pinned before it is changed?
- Asked because: a type fix or a split function can change what an unattended script does
  (`own-code-gate` RISK-4, deferred to this EPIC)
- Options: A the mutation run on demand first, a characterising test for each surviving mutant in a
  line that will change · B trust the existing tests · C recorded runs for every script
- Answer: A
- → DEC-3

## Q4: What is one pull request?
- Asked because: issue 691 says one script per pull request, and there are about 50 scripts and
  packages
- Options: A one skill's scripts, and one script for those that run unattended · B one script
  everywhere · C one per stage
- Answer: A
- → DEC-4

## Q5: What must this EPIC prove?
- Asked because: the test-scenario interview
- Answer: as proposed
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

## Q6: Which facts must stay true?
- Asked because: the invariants interview
- Answer: as proposed
  - **INV-a** The same call gives the same exit code, output and written files before and after.
    Holds: a magic value gets a name. Breaks: a message is reworded.
  - **INV-b** A shipped script imports only what it imports today. Holds: a function gains
    annotations. Breaks: a fix adds `pydantic` to a scaffold check.
  - **INV-c** Each shipped file keeps its path, name and command line. Holds: a function inside it is
    renamed. Breaks: `check_records.py` is split in two while the scaffold copies one.

## Q7: What could go wrong around this work?
- Asked because: the risk interview
- Answer: as proposed; the estimates are the planner's

| Id | Risk | Likely | Harm | What we do |
|---|---|---|---|---|
| RISK-1 | A cleaned unattended script merges, claims or stops wrongly | unlikely | high | pinned first (DEC-3), changed last, alone in its pull request (DEC-4), with the manual run of Q5.6 |
| RISK-2 | Scaffolded projects see every changed check as different at upgrade | certain | low | the changelog names the files; `check-setup` gates nothing |
| RISK-3 | Another open EPIC edits the same script | likely | medium | a script with an open change is skipped until that change lands (issue 691) |
| RISK-4 | A type fix uses syntax a script's lowest Python version lacks | possible | medium | the PLAN records each script's lowest version and type-checks against it |
| RISK-5 | The method proven in `own-code-repository-tools` differs from what this shape assumes | possible | medium | the PLAN is derived only after that EPIC is archived; a change of the bet is logged as a re-shape |

## Assumptions the owner let stand

- Scope is tracked Python under `skills/`. Left out: the shell scripts, the mods, and `tools/roadmap`,
  which is packaged for users but lies in `tools/` and so falls to `own-code-repository-tools`. → DEC-5
- Kind development, appetite LARGE.
- Order: helpers with few users, then the two packages with ports, then the scaffold checks, last the
  rulebook, the git scripts and the lead scripts. → DEC-5
- No script is deleted; the audit's cut T5 is a separate decision.
- `print` stays where it is a command's output.
- `tests/test_portfolio_layers.py` stays, because `own-code-gate` DEC-2 keeps import contracts out of
  our gate.
- No change to any feature file, skill prose, hook or command line.

## Assumed after the round, not asked

- **The eighth port is left out of DEC-2.** `ConfigResolverABC` is in a template; its implementations
  are written in scaffolded projects, so a contract suite here would have nothing to inherit it.
  Round 1 said "8 ports" in the question and "7 ports of the two packages" in option B.
- **No port is renamed** to fit the naming that `check_port_contracts.py` matches (`<Thing>ABC` under
  `adapters`). The suites follow its shape; whether the check can run on them is for the PLAN.
- **The mutation run is the scaffold's `tests/mutate_changed.py`.** Skillery's own Makefile has no
  such target today; whether the script runs on this repository's layout was not tried.

## What waits on an earlier EPIC (→ DEC-6)

| Point | Waits on | Assumed until the PLAN is derived |
|---|---|---|
| BDD for these scripts | `own-code-repository-tools`, which sorts the feature files and then decides (`own-code-gate` DEC-7) | no feature file changes and no step definition is added |
| What counts as pinned, and the size of a pull request | `own-code-repository-tools`, which proves the method where a fault stays here | DEC-3 and DEC-4 |
| The baseline of the success measure | `own-code-gate`, which creates the lists and reformats the files | 60 of 70 files with a Ruff finding, measured 2026-12-25 |
| Which scripts are load-bearing | `own-code-architecture`, which records who runs each script | the audit's "Not safe" list |
