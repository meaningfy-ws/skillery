# Q&A record: one-config-file

need: no, nothing gives it today: two files are written in every scaffolded repository and six programs read them, each by itself · needed by the owner, who reads the repository root, and by every author of a later setting · extends the readers of `skills/project-setup/assets/templates/quality/`

fit: 4 · development shape · consulted: `openspec/specs/development-styles/spec.md`, `openspec/specs/assurance-profile/spec.md`, `openspec/specs/test-integrity-guard/spec.md`, D-1 of the archived `development-styles` design

No question round was sent: the coordinator's task says "Ask the owner nothing: decide by
recommendation and log it" (rule P-0010). Each question below is one the planner would have asked;
its answer is the planner's recommendation, taken as the decision.

## What was read

- The seed (`seeds/2026-12-30-owner-seed.md`) and the failure case (`failure-case.md`).
- The readers: `check_style.py`, `check_profile.py`, `check_setup.py`, `check_test_integrity.py`
  (templates of `project-setup`), `skills/development-style/scripts/progress.py`,
  `skills/project-setup/scripts/scaffold.sh`; the two templates `development-style.toml.tmpl` and
  `quality-profile.toml.tmpl`; `skills/development-style/assets/styles.tsv` and `gate.tsv`.
- The skills `development-style`, `assurance-profile`, `epic-planning`, `epic-delivery` and
  `project-setup` (`references/modernizing-existing-projects.md`).
- The three living specs named above and D-1 of
  `openspec/changes/archive/2026-12-24-development-styles/design.md`.
- Four scaffolded repositories on the owner's computer, keys only, nothing changed: one `low-code`
  with two gate entries and no `pyproject.toml`; three `engineered` with one `setup` entry, of which
  one Critical library; two with one override.

## Q: `pyproject.toml` or `skillery-conf.toml`?
- Asked because: the owner left it open and the coordinator chose `skillery-conf.toml`
- Options: A `skillery-conf.toml` in every repository · B a `[tool.skillery]` table of
  `pyproject.toml`, and `skillery-conf.toml` where there is none · C `pyproject.toml` everywhere
- Answer: A. The attack on it is in `design.md`, D-1; it holds
- → DEC-1

## Q: What does "default" mean for the tier?
- Asked because: the style gives a default tier, and a repository can have overrides beside it
- Options: A the default tier of the repository's style, read from the style table · B always
  Standard
- Answer: A. It is what the living spec says ("A style gives the default assurance tier"), and a
  promotion then raises the tier with no second edit. An override is kept whatever the tier is
- → DEC-2, DEC-3

## Q: What does a reader do with `archetype` when nothing is written?
- Asked because: `check_setup.py` builds its manifest key from `archetype` and `tier`
- Options: A `product` is the default, `library` is written, doc-only stays the Makefile's line · B
  always written
- Answer: A
- → DEC-2

## Q: What happens to the gate history when a style returns to the default?
- Asked because: a promotion ends at `engineered`, and its entry holds two approvals
- Options: A the entries stay and the `style` line goes · B the file goes when the style is default
- Answer: A. Entries and overrides are never removed by a program
- → DEC-3

## Q: How do existing repositories keep working?
- Asked because: an update must need no action
- Options: A the old files are read when the new one is absent · B the update moves them
- Answer: A, through every 5.x release. The new file together with an old one stops every reader.
  From 6.0.0 an old file without the new one stops the reader too; it is never read as defaults
- → DEC-5

## Q: Whether and how are the old files moved?
- Asked because: reading two generations for ever is the state the owner asked to leave
- Options: A one explicit command, which proves the new file before it deletes the old ones · B the
  scaffold moves them in every re-run · C by hand
- Answer: A. B would delete files in a run that today deletes nothing, and a re-run that keeps the
  repository's older check scripts would leave them unable to read the result
- → DEC-6

## Q: What stops a mistyped or unreadable file from passing as "defaults"?
- Asked because: a missing file is valid, so a missing file cannot be an error
- Options: A the style and tier lines of `AGENTS.md` must agree with what is read, and must exist
  when the value is not the default · B a marker file · C a search for similar file names
- Answer: A, with three cheaper guards beside it: a file that exists and cannot be read stops the
  reader, an unknown key stops it, and the integrity guard reads a deleted or renamed file as the
  defaults and reports each level that falls
- → DEC-7

## Q: Does `development-progress.toml` move too?
- Asked because: it is the third skillery file at the root of a low-code repository
- Options: A it stays: it is state the status script writes, not a setting · B it moves
- Answer: A
- → DEC-8

## Test-scenario interview (taken, not asked)

What the EPIC must prove, each a scenario of the spec deltas:

- a default scaffold writes no settings file and its gate passes;
- a lighter style, a non-default tier and a library each write only their own line;
- an old pair of files reads the same as before;
- old and new together stop every reader;
- the move keeps every gate entry and override and leaves the style and the tier as they were;
- a move that cannot prove itself changes nothing;
- a low-code repository whose file is misnamed fails the style check;
- a Critical repository whose file is deleted fails the profile check and the integrity guard;
- a file with an unknown key stops the reader.

## Invariants (stated by the task, worded by the planner)

No question was sent (rule P-0010). Each row is a requirement of the coordinator's task of
2026-12-30, which gave this work and speaks for the owner in it; the owner has not confirmed the
wording separately. 1
from "no approval in `[[gate]]` history ever lost, also when a style returns to default after
promotion" and "overrides never lost"; 2 from "existing repositories keep working with no action";
3 from "a missing file must not hide a mistake", "must not pass silently as defaults".

1. No program removes a gate entry or an override. Holds: the move carries both tables. Breaks: a
   move that drops the history of a promoted repository.
2. The move changes no effective value. Holds: Critical before, Critical after. Breaks: the `tier`
   line is dropped because the style line was read first as the default.
3. A reader never answers "defaults" for a file it could not read. Holds: a malformed file exits 2.
   Breaks: a directory named `skillery-conf.toml` read as absent.

## Risks (the general questions, answered from this change's context)

- What outside the work could change: repositories upgrade their check scripts at their own time, so
  old readers meet new files and new readers meet old files → RISK-1.
- Who is hurt and how badly: a Critical repository that silently reads Standard loses blocking
  checks → RISK-2; a repository whose `AGENTS.md` lacks the tier line gets a new finding → RISK-3.
- What we accept: a person can still delete the file and its history by hand; git keeps it → RISK-4.
