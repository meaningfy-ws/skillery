<!-- STATUS 2026-12-16: SHAPED in a session with the owner (2 rounds), re-shaping the candidate
     `roadmap-dates` (roadmap-spine OQ-1). PLAN not derived yet: derive it in a fresh planning
     session. Q&A: inputs/qa.md. Seeds: inputs/seeds/. -->

# EPIC: roadmap-dates — a Gantt in real time, read from the change folders

**Starts after:** none

`roadmap-spine` is archived (2026-12-15), so that dependency is met. `branch-discipline`, which
this EPIC once waited for, was merged into `roadmap-lead` on 2026-12-16. The owner then set this
EPIC to start after none (`roadmap-lead` DEC-15). It only shares files with `roadmap-lead`
(`epic-delivery` and the roadmap tool), and the second to land rebases. Its DEC-5 derives a live
EPIC's branch as `feature/<id>`, the name already in use.

This EPIC adds one line to `epic-delivery`'s stage close (DEC-1). `orca-binding` also edits
`skills/epic-delivery/`; both start, and the second to land rebases.

Golden-thread parents: `roadmap-spine` (archived 2026-12-15) OQ-1, DEC-2, DEC-5 and DEC-9; the living
spec `roadmap`; `branch-discipline` DEC-12 (a live EPIC's branch is derived).

## Appetite

**MEDIUM.** One new capability, dated bars and a forecast on the roadmap's Gantt, with its tests.
Neighbours are touched lightly:

- the roadmap schema gains `target` and loses `branch`;
- the page reads the proposal title;
- `epic-delivery` gains one line at stage close.

## Why

The roadmap's Gantt says of itself "Bars show order and relative appetite, not time". `roadmap-spine`
left real dates for later because nothing recorded them and the page must stay a pure function of the
tree (DEC-5). The owner now wants the Gantt to say when things happened and when they will land.

Most of the dates are already written down: in the gate log's run lines and in the archive folder's
name. The rest can be written the same way at each stage close.

## Solution outline

Outcomes:

- Each EPIC's bar shows real dates where the files hold them: gated, each stage closed, archived.
- An EPIC that has not landed shows the owner's target, or else a forecast labelled as one.
- The page still changes only when the tree changes.
- The yaml keeps only what spans EPICs.

1. **Dated lines are the source** (DEC-1):
   - the gate log's passing run line;
   - a new stage log, `evidence/stages.md` (`stage <n>, <date>, closed`), written by the lead at
     each stage close;
   - the archive folder's date.

   No git, clock or network is read (I-1).
2. **Targets and the forecast:**
   - An EPIC may carry `target: <date>` in `roadmap.yaml`, typed only by the owner. It is the one
     date the file may hold (DEC-2, I-2).
   - Without a target, the forecast comes from the observed days per appetite unit. It never uses
     today, and it is drawn and labelled as a forecast (DEC-3, I-3).
3. **Lanes:** each initiative is a lane and a Gantt section. Within a lane, the shared priority
   groups order its EPICs (DEC-4).
4. **A thinner yaml:**
   - The summary comes from the proposal title once the EPIC is shaped (DEC-6).
   - The branch is derived and the typed `branch` keys are dropped (DEC-5, DEC-7).

## Key decisions

All are the owner's, 2026-12-16, unless marked otherwise; the reasons are in `inputs/qa.md`.

- **DEC-1** Actual dates come only from dated lines in the change folder:
  - the date of the last passing run line in `evidence/clarity-gate.md` (delivery may start);
  - each `stage <n>, <date>, closed` line of a new `evidence/stages.md`, added by the lead in the
    stage's last commit before the merge (one line in `epic-delivery`'s stage close);
  - the date of the archive folder.

  Rejected:

  - git commit dates, since the page cannot know its own commit;
  - GitHub PR merge dates, which need the network;
  - a fixed first line in the hand-over note, which would edit the template and the bot's
    `check-handover.py`.
- **DEC-2** An optional `target: <YYYY-MM-DD>` per EPIC in `roadmap.yaml`, typed by the owner only.
  This amends INV-1 for this one planned date. Rejected: a target in the proposal, which is frozen
  once shaped.
- **DEC-3** A forecast is drawn for an EPIC that has no target and is not archived.
  - **Rate.** Days per unit = Σ(archive date − last passing gate date) ÷ Σ units, over the archived
    EPICs that have both dates.
  - **Start.** At the latest end of the EPIC's dependencies, actual or forecast. Otherwise at its
    own last dated line. Otherwise at the newest date on the whole roadmap.
  - **Never today.** The forecast never reads today's date.
  - **Labelled.** It is marked and labelled as a forecast.
  - **Minimum.** None is drawn while fewer than 3 archived EPICs have both dates.

  Rejected: bars starting at today, which would make the page stale every day.
- **DEC-4** Lanes are today's model, made explicit:
  - each initiative is a lane on the page and a section of the Gantt;
  - the priority groups are defined once, shared by all lanes, and order the EPICs inside each lane;
  - an EPIC may override its lane's default group.

  The file's structure does not change. Rejected: groups per initiative; renaming initiatives to
  lanes.
- **DEC-5** The page shows each EPIC's derived branch, `feature/<id>` while the EPIC is not
  archived, together with a link to GitHub's PR search for that branch.
  - The typed EPIC `branch` key is dropped, and any entries that use it are migrated in the same
    commit.
  - Rejected: listing the open PRs, which the tree cannot know.
- **DEC-6** Once an EPIC is shaped, the page shows its proposal's `# EPIC:` title, and the yaml
  `summary` is needed only for a candidate. Rejected: keeping two texts in step.
- **DEC-7** (by recommendation, to validate) The initiative's typed `branch` key is dropped too, and
  no initiative branch is shown. Rejected: deriving one, which would mean guessing when it exists.

## Rabbit-holes

- **Back-filling stage dates from git history** for the changes already in flight or archived. They
  show "stage dates not recorded" (RISK-1). A one-off back-fill is a later issue, if the owner wants
  one.
- **A clever forecast**: velocity per appetite, confidence bands, weekends. One rate and one label
  are enough.
- **Mermaid's Gantt limits.** If dated and relative bars cannot share one chart cleanly, the planner
  decides between two charts and one, with a fallback like `roadmap-spine` RISK-1.

## No-gos

- No reading of git, a clock or the network by the generator (I-1).
- No status, position or actual date typed in `roadmap.yaml`; only `target` (I-2).
- No move of tickets to GitHub issues (the owner's scope answer).
- No change to the hand-over note, its template or `check-handover.py`.
- No change to the priority groups' structure (DEC-4).
- No back-fill of past stage dates.

---

## What Changes

- `tools/roadmap/`:
  - dated lines read from the gate log, the stage log and the archive folder;
  - targets and the forecast;
  - a dated Gantt with lanes;
  - the title read from the proposal;
  - the derived branch and its PR search link.
- `openspec/schemas/roadmap-schema.yaml` (and `skills/spec-stewardship/assets/roadmap.schema.yaml`
  if it still mirrors it): gains `target`, loses both `branch` keys. **BREAKING** for a file that
  types `branch`, migrated in the same commit.
- `openspec/roadmap.yaml`: migrated (no `branch` keys today).
- `skills/epic-delivery/`: one line in the stage close, which adds `stage <n>, <date>, closed` to
  `evidence/stages.md`.
- `docs/development/roadmap.{md,html}` regenerated; tests under `tests/test_roadmap*.py`;
  `CHANGELOG.md`.

## Capabilities

### New Capabilities

- `roadmap-dates`: the dated lines, the target, the forecast and the dated Gantt.

### Modified Capabilities

- `roadmap`: the schema allows `target` and drops `branch`; the page shows the derived branch, the
  proposal title and real dates.
- `epic-delivery`: the stage close records its date in `evidence/stages.md`.

## Impact

`tools/roadmap/`, the roadmap schema, its tests and the generated pages; one line in
`epic-delivery`. No new dependency; Mermaid's Gantt already renders on GitHub.
