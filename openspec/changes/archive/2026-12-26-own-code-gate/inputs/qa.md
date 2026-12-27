# Q&A record: own-code-gate

need: no, and a living spec forbids it (`openspec/specs/quality-checks/spec.md`, "skillery SHALL NOT run the checks on its own code") · needed by the owner and every builder at `make validate` · extends `skills/project-setup/references/modernizing-existing-projects.md` (*Adopting the shared checks*), `ruff.toml.tmpl`, `mypy-ratchet.ini` and `check_test_integrity.py` · smallest: the scaffold's Ruff, formatter and mypy settings run on `tools/`, `skills/` and `tests/`, with a list of files still to clean; left out: any refactoring, contracts, feature files, architecture records

fit: 4 · development shape · consulted: the drivers, ADR-0012, ADR-0021, ADR-0022

## Round 1 (answered, 2026-12-25)

The owner, relayed by the coordinator, verbatim: "I accet all youre recommendations, with these
addiitonal coment: q1, align to skillery own checks, are there any decisisons that makes it more
effecticve and efficient, or redundnant and inefficient? q7, optin C".

The planner had first written its recommendations in as assumptions, because the round had no answer
yet; this section replaces them.

## Q1: May skillery's own Python be held to the checks its scaffold gives other projects?
- Asked because: `harden-checks-and-tests` DEC-12 and the living spec forbid it
- Options: A yes, in `make validate`, advisory in CI · B no, only refactor
- Answer: A, "align to skillery own checks", and review the decisions for waste. The coordinator reads
  the comment as: the same tools and the same settings source as the scaffold ships, not a second set.
  The review is below
- → DEC-1

## Q2: Which checks block in the first EPIC?
- Asked because: the size of the first EPIC depends on it
- Options: A Ruff, the formatter and strict types · B also Semgrep, import contracts and coverage
- Answer: A
- → DEC-2

## Q3: What does the ratchet hold?
- Asked because: the success measure depends on it
- Options: A a list of failing files per rule · B a stored count per file and rule
- Answer: A
- → DEC-3

## Q4: What stops somebody adding a file to the list?
- Asked because: the integrity guard, run whole, would have stopped 9 of the last 14 commits
- Options: A its settings-file part only · B the whole guard · C review
- Answer: A
- → DEC-4

## Q5: Is all the Python reformatted once, or area by area?
- Asked because: 276 of 313 files change, shipped scripts included
- Options: A once, alone in its pull request · B with each area's refactoring
- Answer: A
- → DEC-5

## Q6: Which EPICs follow, and in which order?
- Asked because: the seed is more than one appetite
- Options: A the four of DEC-6 · B also an EPIC for contracts, with icontract in the platform tool ·
  C only the first now
- Answer: A
- → DEC-6

## Q7: Do the feature files stay documents?
- Asked because: the seed asks for BDD, and no test runs a feature file
- Options: A yes · B make the scenarios about code executable, as a further EPIC · C sort them first,
  in `own-code-repository-tools`, then decide
- Answer: C
- → DEC-7

## Q8: What else must the first EPIC prove or keep true?
- Asked because: the test-scenario and invariant interviews
- Answer: as proposed. Scenarios:
  - a new finding in a clean file fails `make validate`;
  - a file taken off the list must be clean;
  - an entry added without a decision id fails;
  - the reformatted code has the same syntax tree;
  - the full suite passes with the same number of tests before and after the reformatting;
  - files that a scaffold copies are still what the scaffold tests expect, byte for byte, or the change
    to them is named;
  - the time the new checks add to the gate is measured and reported.
- Facts that stay true:
  - Every Python file is clean or listed. Holds: a listed file with a finding. Breaks: an unlisted file
    with a finding, and a green gate.
  - A script copied into other repositories imports only what it imports today. Holds: a layout change.
    Breaks: a settings fix that adds an import from outside the standard library.

## Q9: What outside this work could go wrong, how likely and how bad?
- Asked because: the risk interview
- Answer: as proposed

| Id | Risk | Likely | Harm | What we do |
|---|---|---|---|---|
| RISK-1 | The reformatting conflicts with every open pull request | likely | medium | merge it when none is open, and after the release |
| RISK-2 | `git blame` shows the reformatting commit | certain | low | list the commit in `.git-blame-ignore-revs` |
| RISK-3 | Reformatted template files change what new projects receive | possible | low | name it in the changelog |
| RISK-4 | A type fix changes the behaviour of an unattended script | unlikely | high | those scripts stay on the list until `own-code-shipped-scripts` |
| RISK-5 | A scaffolded project that upgrades fails `make lint` on unformatted code, or fails the guard on an entry added under a line naming only the settings file (added with the answer of round 3; the planner's estimate, not asked) | likely for the format, unlikely for the guard | medium: a red gate until one command or one edited line, nothing lost | mitigate: the failure message names `make format`; the changelog marks both as breaking with the remedy; a test scaffolds a project, leaves a file unformatted and expects that message. The rest is accepted by the owner |

## Review of the decisions (the owner's comment on Q1)

Asked of each decision: does it make the gate more effective and efficient, or is it redundant or
inefficient? The trials ran on `develop` at e03fd896, 2026-12-25.

| Decision | Verdict | Evidence | Change |
|---|---|---|---|
| DEC-1 same checks here | effective | as first written, nothing stopped our settings from drifting from the scaffold's | tools, pins and settings come from the templates, and a test compares them |
| DEC-1 in CI too | repeats the local gate, cheap | takes seconds; CI also covers a merge made without the local gate | none |
| DEC-2 Ruff | effective, efficient | 0.2 s for 313 files | none |
| DEC-2 strict types | effective, efficient | 4 s cold, under 1 s warm, on product code; 90 of 122 files fail, and three rules (`no-untyped-call`, `no-untyped-def`, `type-arg`) make 82% of the 1,682 errors, so the other rules can hold in most listed files at once | none |
| DEC-2 formatter | effective, but **not in the shipped gate** | the shipped `make lint` runs `ruff check` only; the format is left to an optional commit hook | open question |
| DEC-2 Semgrep and the rest left out | right to leave out | 9 s for one kind of finding | none |
| DEC-3 list of files | efficient | no new script; every rule a file is not listed for still holds | none |
| DEC-4 guard on the settings files | **inefficient and weak as shipped** | trial: an entry removed after cleaning also needs a decision id; one general line in an open change then lets an added entry pass | open question |
| DEC-5 reformat once | efficient | trial: 276 files changed, 0 of 313 syntax trees differ, docstrings included | the tree comparison runs once, in that pull request; no kept check |
| DEC-6 four EPICs | no effect on the gate | | none |
| DEC-7 sort first | no gate time | | none |

One duplicate outside this EPIC: `tests/test_portfolio_layers.py` checks by hand the layer imports that the
shipped import contracts check. It belongs to `own-code-shipped-scripts`.

Not measured: strict types on the tests. mypy stopped on fixture packages with the same name, so the PLAN
must leave the fixtures out.

## Round 3 (answered, 2026-12-25): may this EPIC also change two parts of the checks we ship?

The last round the appetite allows (MEDIUM: three). Gaps left after it are assumptions in the EPIC.

- Asked because: the review found the formatter missing from the shipped gate and the guard slow and weak on
  lists; both corrections reach every scaffolded project, which the EPIC had excluded
- Options:
  - A (recommended) yes, both: the format check joins the shipped `make lint`, and the guard passes a
    removed entry and asks for the file's name when one is added. A project that upgrades with
    unformatted code fails until it runs `make format`
  - B no: skillery alone runs the format check, each cleaning change needs a decision line, and the
    guard's gap stays
- Answer: A. The owner, relayed by the coordinator, verbatim: "Yes to both (Recommended)"
- → DEC-8, and the last part of DEC-2 and of DEC-4; RISK-5
- Assumed after the round, not asked: the failure message names `make format`; the upgrade reformats no
  project code; "asks for the file's name" means the decision line must name the added file, where today
  it need only name the settings file (`test-integrity-guard`, "A decision line lifts a finding on its
  path only"); the corrected guard rule covers the per-file lists of the Ruff and mypy settings only
