## ADDED Requirements

### Requirement: Actual dates come from dated lines in the change folder
The generator SHALL read an EPIC's actual dates only from dated lines in its change folder: the date
of the last passing run line of `evidence/clarity-gate.md` that is not later than its first stage line
(gated), each `stage <n>, <YYYY-MM-DD>, closed` line of `evidence/stages.md` (stage n closed), and the
date of its folder `openspec/changes/archive/<date>-<id>/` (archived). It SHALL read no git, clock or
network (DEC-1, INV-1). Every EPIC with one of these dates SHALL have a bar at its actual dates. An
EPIC that is archived, or has a stage with every task checked, SHALL carry the note `stage dates not
recorded` when it has no stage line, and `gate date not recorded` when it has no gate date (RISK-1).

#### Scenario: An archived EPIC with its dates
- **WHEN** EPIC `x` passed its gate on 2026-12-10, its stage log closes stages 1 and 2 on 2026-12-12
  and 2026-12-14, and its folder is `archive/2026-12-15-x/`
- **THEN** its Gantt bar runs from 2026-12-10 to 2026-12-15 with stage marks on 2026-12-12 and 2026-12-14

#### Scenario: A delivering EPIC with two closed stages
- **WHEN** EPIC `y` passed its gate on 2026-12-11 and its stage log closes stages 1 and 2
- **THEN** its bar shows actual dates up to the stage 2 close, and a target bar follows when one is set

#### Scenario: A new gate during delivery
- **WHEN** EPIC `y` passed its gate on 2026-12-05, closed stage 1 on 2026-12-10 and passed a new gate on
  2026-12-22
- **THEN** its actual bar runs from 2026-12-05 to 2026-12-10

#### Scenario: A failed run after a passing one
- **WHEN** run 1 of a change with no stage line passed on 2026-12-16 and run 2 failed on 2026-12-22
- **THEN** its gate date is 2026-12-16

#### Scenario: A gated EPIC that has not started
- **WHEN** EPIC `g` passed its gate on 2026-12-16 and has no stage line and no target
- **THEN** it has a one-day bar on 2026-12-16

#### Scenario: An older change without a stage log
- **WHEN** an archived EPIC has a passing gate line and no `evidence/stages.md`
- **THEN** its bar runs from the gate date to the archive date with the note `stage dates not recorded`

### Requirement: A target is typed by the owner and ends the planned bar
An EPIC not archived SHALL show its yaml `target` as its planned end when one is set, on a bar labelled
`target` and not marked as active work; without one it SHALL have no planned bar. The planned bar SHALL
start at the later of the latest end of the EPIC's dependencies (archive date, else target) and its own
last dated line, with neither at the newest dated line of the change folders, archived ones included,
and SHALL never read today's date. When there is no dated line, the page SHALL say so, and a target that
nothing else gives a start SHALL be a one-day bar that ends on it. An EPIC with no bar SHALL be listed
as not drawn (DEC-2).

#### Scenario: A candidate with a target
- **WHEN** the candidate `z` has `target: 2027-01-31` in `roadmap.yaml`
- **THEN** its bar ends on 2027-01-31 and is labelled `target`

#### Scenario: A target on a roadmap without dated lines
- **WHEN** no change folder holds a dated line and the candidate `z` has `target: 2027-01-31`
- **THEN** its bar runs from 2027-01-30 to 2027-01-31 and the page says that no date is recorded yet

#### Scenario: A target not after the planned start
- **WHEN** EPIC `b` starts after `a`, `a` ends on 2027-01-10 and `b` has `target: 2027-01-05`, or
  `target: 2027-01-10`
- **THEN** `b`'s bar ends on its target with the note `target not after its planned start`, and the
  roadmap check reports no error

#### Scenario: A deferred EPIC and the one that waits for it
- **WHEN** `d` is in the group `deferred-epics` and passed its gate on 2026-12-05, the candidate `e`
  starts after `d`, and neither has a target
- **THEN** `d`'s bar on 2026-12-05 is not marked active and `e` is listed as not drawn

### Requirement: Bars respect their dependencies
No bar SHALL start before its dependencies end, or while one of them has no end, with these exceptions
only (INV-4): the dated lines say it did, when the page SHALL show the overlap as it happened; the
owner's target is not after the planned start, when the bar SHALL carry the note `target not after its
planned start`; or a dependency of an EPIC with a target has no archive date and no target, when
the bar SHALL start from the other dates and carry the note `target set while <id> has no end`.

#### Scenario: A target behind an EPIC with no end
- **WHEN** `e` starts after the deferred `d`, which has no target, `e` has `target: 2027-01-31` and no
  dated line, and the newest dated line on the roadmap is 2026-12-22
- **THEN** `e`'s bar runs from 2026-12-22 to 2027-01-31 with the note `target set while d has no end`

#### Scenario: An actual overlap
- **WHEN** EPIC `b` starts after `a`, and `b`'s gate date is earlier than `a`'s archive date
- **THEN** both bars are drawn at their actual dates and overlap
