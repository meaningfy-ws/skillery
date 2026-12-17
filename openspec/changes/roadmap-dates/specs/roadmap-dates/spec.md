## ADDED Requirements

### Requirement: Actual dates come from dated lines in the change folder
The generator SHALL read an EPIC's actual dates only from dated lines in its change folder: the date
of the last passing run line of `evidence/clarity-gate.md` (gated), each `stage <n>, <YYYY-MM-DD>,
closed` line of `evidence/stages.md` (stage n closed), and the date of its folder
`openspec/changes/archive/<date>-<id>/` (archived). It SHALL read no git, clock or network (DEC-1,
I-1). An EPIC with no stage log SHALL show its gate and archive dates and the note `stage dates not
recorded` (RISK-1).

#### Scenario: An archived EPIC with its dates
- **WHEN** EPIC `x` passed its gate on 2026-12-10, its stage log closes stages 1 and 2 on 2026-12-12
  and 2026-12-14, and its folder is `archive/2026-12-15-x/`
- **THEN** its Gantt bar runs from 2026-12-10 to 2026-12-15 with stage marks on 2026-12-12 and 2026-12-14

#### Scenario: A delivering EPIC with two closed stages
- **WHEN** EPIC `y` passed its gate on 2026-12-11 and its stage log closes stages 1 and 2
- **THEN** its bar shows actual dates up to the stage 2 close and a target or forecast for the rest

#### Scenario: An older change without a stage log
- **WHEN** an archived EPIC has a passing gate line and no `evidence/stages.md`
- **THEN** its bar runs from the gate date to the archive date with the note `stage dates not recorded`

### Requirement: A target is typed by the owner, a forecast is derived and labelled
An EPIC not archived SHALL show its yaml `target` as its planned end when one is set. Otherwise the
generator SHALL draw a forecast: days per appetite unit equal Σ(archive date − last passing gate
date) ÷ Σ units over the archived EPICs that have both dates; the bar starts at the latest end of the
EPIC's dependencies (actual, target or forecast), else at its own last dated line, else at the newest
date on the roadmap, and never reads today's date. A forecast bar SHALL be marked and labelled
`forecast` and SHALL never be drawn for an archived EPIC. While fewer than 3 archived EPICs have both
dates, no forecast SHALL be drawn (DEC-2, DEC-3, I-3).

#### Scenario: A candidate with a target
- **WHEN** the candidate `z` has `target: 2027-01-31` in `roadmap.yaml`
- **THEN** its bar ends on 2027-01-31 and is labelled `target`

#### Scenario: A forecast after a dependency
- **WHEN** EPIC `b` starts after `a`, has no target, `a`'s bar ends on 2027-01-10, the rate is 2 days
  per unit and `b` is 5 units
- **THEN** `b`'s bar runs from 2027-01-10 to 2027-01-20, marked and labelled `forecast`

#### Scenario: Too few archived EPICs
- **WHEN** only 2 archived EPICs have both a gate date and an archive date
- **THEN** no forecast bar is drawn and the Gantt says why

### Requirement: Bars respect their dependencies
No bar, actual or forecast, SHALL start before the bars of its dependencies end, unless the dated
lines say it did; the page SHALL then show the overlap as it happened (I-4).

#### Scenario: An actual overlap
- **WHEN** EPIC `b` starts after `a`, and `b`'s gate date is earlier than `a`'s archive date
- **THEN** both bars are drawn at their actual dates and overlap
