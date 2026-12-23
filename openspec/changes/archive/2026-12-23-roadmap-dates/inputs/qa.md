# Q&A record: roadmap-dates

Shaping session, 2026-12-16, owner present. Two rounds out of a MEDIUM cap of three.

## Round 1

## Q: Where does the Gantt read when an EPIC was shaped, gated, delivered stage by stage and archived?
- Asked because: the generator reads no git, clock or network (living spec, "kept fresh"), and a page
  cannot know the date of its own commit.
- Answer: dated lines in the change folder only. The page stays a pure function of the tree.
- → DEC-1 (the carrier is settled in round 2)

## Q: Where does a target date live, and what does the Gantt show ahead of today?
- Asked because: INV-1 forbids any date key in `roadmap.yaml`, and proposals freeze once shaped.
- Answer: an optional `target` per EPIC in `roadmap.yaml`, typed by the owner only. EPICs without a
  target get a derived forecast from the observed days per appetite unit, labelled as a forecast.
- → DEC-2, DEC-3

## Q: Initiatives are lanes, each with priority groups: which model?
- Answer: today's model, made explicit.
  - Each initiative is a lane, on the page and as a Gantt section.
  - Within a lane, EPICs sit in the priority groups. The groups are defined once and shared by every
    lane.
  - An EPIC may override its lane's default group.
  - The file does not change.
- → DEC-4

## Q: Which other pieces are in scope?
- Answer:
  - In: the derived branch column, with the typed `branch` keys dropped.
  - In: the summary taken from the proposal title once the EPIC is shaped.
  - Out: tickets moved to GitHub issues, since that needs the network at generation.
- → DEC-5, DEC-6

## Round 2 (it corrected two options from round 1)

- Correction 1: an open PR cannot be read from the tree. The page shows the derived branch and a link
  to GitHub's search for its PRs.
- Correction 2: a fixed first line in the hand-over note would edit `epic-delivery`'s template and the
  bot's `check-handover.py`.

## Q: Where is a stage's closing date written?
- Answer: a stage log, `evidence/stages.md`, with one line per stage, `stage <n>, <date>, closed`.
  - It follows the pattern of `evidence/clarity-gate.md`.
  - The lead adds the line in the stage's last commit before the merge.
  - The hand-over note and its parser are untouched.
- → DEC-1

## Q: Are the forecast rules right?
- Answer: a pure forecast that never uses today.
  - Days per unit: the sum of (archive date − last passing gate date) over the archived EPICs that
    have both dates, divided by the sum of their units.
  - Where a forecast bar starts: at the latest end of its dependencies; otherwise at its own last
    dated line; otherwise at the newest date on the whole roadmap.
  - It is drawn and labelled as a forecast.
  - No forecast is drawn when fewer than 3 archived EPICs have both dates.
- → DEC-3

## Invariants asked (all accepted)
- **I-1 Pure page.** The pages are a function of the tree alone: no clock, no network, no git
  metadata.
  - Holds: two runs a day apart on the same commit are byte-equal.
  - Breaks: a bar moves overnight.
- **I-2 Typed only by the owner.** The only date typed in `roadmap.yaml` is an EPIC's `target`. Every
  other date comes from a dated line in a change folder.
  - Breaks: a `started:` key.
- **I-3 A forecast never poses as fact.** A forecast bar is always marked and labelled. None is drawn
  for an archived EPIC.
  - Breaks: a projected end drawn like an actual one.
- **I-4 Dependencies respected.** No bar, actual or forecast, starts before its dependencies end,
  unless the actual dates say it did; the page then shows the overlap.

## Risks and scenarios (accepted)
- **RISK-1** Older changes have no stage log. Their bars show only the gate and archive dates,
  labelled "stage dates not recorded".
- **RISK-2** A forecast built from few EPICs misleads. Mitigated by the minimum of 3 and the label.
- **RISK-3** Dropping the typed `branch` keys breaks the files that use them. Those files are
  migrated in the same commit.
- Scenarios signed off:
  - an archived EPIC with dates;
  - a delivering EPIC with two closed stages;
  - a candidate with a target;
  - a forecast after a dependency;
  - fewer than 3 archived EPICs, so no forecast;
  - a page byte-equal a day later.

## By recommendation, to validate (taken while writing the EPIC)
- **DEC-7** The initiative's typed `branch` key is dropped too, and the page shows no initiative
  branch.
  - Why: an initiative's shaping branch exists only between shaping and the plan PR's merge
    (`initiative-flow` DEC-1), and the EPICs' positions already show that phase.
  - Deriving the branch would mean guessing when it exists.
