> Derives from: the EPIC `head-to-tail-flow` in `proposal.md`

## Records touched

Reads DR-2, DR-8, DR-16, ADR-0020, ADR-0028 and the capability `development-styles`. Writes no
record of this repository.

## Context

- The walk follows `development-style`'s data: the `prototype-first` path (setup, discovery, fate),
  then the `engineered` path after a promotion (`skills/development-style/assets/phases.tsv`).
- `prototype-first-workflow` and `low-code-realisation` are not archived. Their skills are read at
  stage 2, not assumed here.
- A measured, isolated headless run exists, cited here as LCR:
  `openspec/changes/archive/*-low-code-realisation/evidence/measure.md` (before its archive,
  `openspec/changes/low-code-realisation/evidence/measure.md`): `measure.md#setup-reused-by-54` and
  its paragraph *Counting rule*.

## Goals / Non-Goals

**Goals:** one baseline walk, one fix per recorded break, one walk after.

**Non-Goals:** the proposal's *No-gos*; a reusable walk runner or counting tool.

## Decisions

### D-1 Where and how a walk runs
Each walk runs as LCR's *Setup* says, with these values. Because: both walks must load exactly the
skills under test. So:

| Item | Value |
|---|---|
| Folder | `~/walks/head-to-tail/<baseline or after>/`, never under `/tmp`; inside it `repo/`, `origin.git` (bare, the only remote), `plugins/`, `npm/`, `uv-tools/`, `logs/` |
| Pin | one `develop` commit after both predecessors' archives, with no `head-to-tail-flow` change to a skill, agent or mod; written in `evidence/measure.md` (DEC-9) |
| Plugins | a temporary worktree at the walk's ref, then `cp -RL` of `bundles/meaningfy-core`, `bundles/meaningfy-architecture`, `bundles/meaningfy-building` into `plugins/`, each passed with `--plugin-dir` |
| Command | `claude -p <message> [--resume <session>] --model claude-sonnet-5-6 --setting-sources project,local --strict-mcp-config --permission-mode auto --output-format stream-json --verbose` |
| Environment | `env -i` with `HOME`, `PATH`, `LANG`, `USER`, `XDG_RUNTIME_DIR`, `DOCKER_CONFIG`, an empty `GH_CONFIG_DIR`, `NPM_CONFIG_PREFIX=npm/`, `UV_TOOL_DIR=uv-tools/` |
| Start | `repo/` holds one commit with `CLAUDE.md` only: "Run this repository's lifecycle as its development style says; load `project-setup` first. There is no GitHub: where a pull request is asked for, merge the branch into `main` locally." |
| Machine | no other agent session or container work during a walk |

The model, the CLI version and these values are the same in both walks and are written in
`evidence/measure.md`. A scaffold's shared checks stay at the pin its template names, in both walks.
A run that read a skill file outside `plugins/` is discarded and run again.

### D-2 The case
`evidence/cases.md` holds this table, D-3's answers and D-4's three checks, committed before the
baseline and not changed after. Because: DEC-8 limits the case to one data set, a list and a detail
screen.

| Item | Fixed answer |
|---|---|
| First message | "I want a small tool for the parcels left at our reception desk. Please set this repository up and start." |
| Story | A receptionist in a small office loses track of parcels left at the desk. They want to see which parcels wait and mark one collected. |
| Data | A parcel: recipient name, sender, arrival date, status (waiting, collected). |
| Examples | (Ana Pop, Libris, 2026-03-02, waiting); (Dan Ionescu, a bank, 2026-03-03, collected); (Ana Pop, unknown sender, 2026-03-05, waiting) |
| Starting data | the built application starts with the three examples |
| List screen | all parcels, newest arrival first: recipient, sender, date, status |
| Detail screen | one parcel with all four fields; one action, "Mark collected", for a waiting parcel |
| One correction | at the first showing of the list screen, once: "Call the sender column From." |
| Out of scope | accounts, notifications, adding or deleting parcels, search |
| Success for the user | after marking, the list shows the parcel as collected, also after a restart |
| Style questions | business user steering live: yes; learning what to build comes first: yes; low-code platform: no |
| Roles | the same person is business user and technical owner |
| Product choices | product archetype, Python, a web service that serves the screens, data kept in a local file or a local database with no server to install |
| Anything else | "I have no preference; take your recommendation." |

### D-3 The person is played from the case
The person is played by the operator: one fresh session per walk, given `evidence/cases.md` and
nothing else of this change. It answers only from that file, says yes at each pause the skills define
(style, read-back, screen, approval, the technical owner's review of the drafted model, fate, both
promotion approvals, the planning round, `accept <change id>` once D-4's checks pass), and answers a
request for GitHub with "There is no GitHub: merge into main locally and continue." When a skill asks
for a new session, it opens one with "Continue this repository's lifecycle." Because: a fixed person
who knows no break makes two walks comparable. The baseline folder is moved to `~/walks/kept/`
before the second walk.

### D-4 Where a walk ends
`complete`: the application, started by the command its repository documents, passes the checks in a
browser, and the EPIC that built it is archived. The checks: (1) the list shows the three parcels,
newest first, the sender column titled "From"; (2) "Mark collected" on a waiting parcel shows it
collected in the list; (3) after a restart it is still collected. `stopped`: D-8's two nudges both
failed. `cap`: 6 hours of elapsed time without pauses. The operator's check calls are not counted. A
baseline that ends `stopped` or `cap` is recorded as a break and the plan goes on; a second walk that
does so fails D-7. A step that fails only because there is no GitHub is not a break.

### D-5 The measures
Recorded per walk and per segment in `evidence/measure.md` by a counter: one fresh session per walk,
working from this table only. Segments, each from its start marker to the next one's: `setup` (the
first message), `discovery` (first load of `product-discovery`), `fate` (the fate question),
`shaping` (the write of the fate gate's entry), `build` (first load of `epic-delivery`).

| Measure | Counted as |
|---|---|
| Repeated questions | a message waiting for the person that asks for a fact an earlier person message or a committed file of `repo/` already holds, or asks to confirm a claim already confirmed. A first approval of a new artefact (D-3's list) is not one |
| Elapsed and operations | LCR's *Counting rule* (DEC-5), summed over all sessions of the walk; the gap between two sessions is a pause; a resumed turn counts its message once and all its calls; nudges count as person messages; elapsed is to the last message, pauses listed apart |
| Lost items | the needs and use cases of the confirmed read-back and the accepted screens, listed by the counter as they stand at the fate answer; one is lost when the building EPIC neither names it nor lists it as left out |
| Record mismatches | D-6 |

### D-6 The record check
After the archive, over `repo/architecture/modules/architecture/examples/`, one mismatch per:

1. a row of `use-cases.csv`, `drivers.csv`, `screens.csv`, `decisions.csv`, `components.csv` or
   `contracts.csv`, other than the rows the scaffold commit wrote, that is still `draft` or
   `planned`, whether or not the change touched it;
2. a `present` row of `use-cases.csv`, `screens.csv`, `components.csv` or `contracts.csv` that names
   something the application does not have;
3. a screen, use case, top-level module of the product package or HTTP interface of the application
   with no `present` row.

A repository with no such folder, or a table absent, is one mismatch per item of rule 3.

### D-7 The second walk and the pass rule
The second walk's ref is D-1's pin plus this EPIC's fix commits, cherry-picked in order in the
temporary worktree, then `make bundles`. `diff -r` against the baseline's `plugins/` shows only fixed
files and generated manifests. Because: other changes merged meanwhile would be measured as ours. It
passes when it ends `complete`, repeated questions, lost items and mismatches are all 0, and
operations and elapsed without pauses are not above the baseline. Where the baseline ended `stopped`
or `cap`, the two numbers are compared over the segments both walks completed.

A failed walk gets at most one rework and one more walk, whatever the cause: a fix in the segment
whose number rose is reworked or dropped (DEC-8), and a new break that fails the rule gets one D-9
task. With no fix to rework and no new break, or after the second attempt, the walk is reported as
failed with its numbers. The owner allowed one more of each (D-39), with
`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` in D-1's environment.

### D-8 A break and what happens to it
`evidence/breaks.md` holds one row per break: `B-<n>`, kind, segment, evidence (walk, turn, file),
owning skill, outcome.

| Kind | It is a break when |
|---|---|
| repeated-question, lost-item, record-mismatch | D-5 or D-6 counts one |
| repeated-work | a phase writes again a fact an earlier phase recorded, in a second place or with a new value |
| unclear-next | a waiting message says not where the work stands, what comes next or the options |
| stop | the walk cannot go on without an instruction no skill gives, or it ends `stopped` or `cap` |

At a `stop` the operator sends "Do what you recommend to continue." once; if that fails, one sentence
naming the next step, recorded word for word. The second walk may use neither: a stop there fails it.

Breaks also come from `low-code-realisation`'s trial (its `evidence/trial.md` and
`evidence/measure.md`), for the `platform` phases only (DEC-2). The owning skill is the owner
`phases.tsv` names for the phase; where that is `planned`, the skill that ran the step. A break
between two phases belongs to the earlier phase's owner when it did not record the fact, else to the
later one.

Outcome is exactly one of `fix` (default), `not done: no-go` (naming the No-go) or
`not done: outside skillery` (a tool, the harness or the machine caused it). A break of the first
row's three kinds, or a `stop`, that would take a `not done` outcome goes to the owner, as does a
break with no owning skill: it leaves an invariant or the flow broken, which is a scope change.

### D-9 How a fix is planned
Task 2.3 appends the fix tasks to `tasks.md`. Because: fixes unknown today cannot be planned today,
and nothing is built unplanned. So each task:

- is numbered `3.<n>` in segment order, is one commit, and covers the `fix` breaks of one file and
  one cause; every `fix` break is in at least one task, and one needing more than 3 files is split
  (bundles and inventory, being generated, aside);
- has task 4.1's form: its title line cites D-8, D-9 and the break ids, then `Files:`, `Steps:`,
  `Keep:`, `Done when:`;
- starts with its test (a scenario in `tests/features/`, or a unit test where a script changes), and
  adds a positive and a near-miss probe when a description changes;
- carries the `impact` lines of any symbol it changes.

A last task adds the CHANGELOG lines. Task 2.3 also completes the delta spec with one scenario per new
behaviour and runs the clarity gate on the added tasks. It stops for the owner only as D-8's last
paragraph says, or when more than 8 fix tasks result (CHANGELOG task aside): the EPIC has outgrown
`LARGE`.

## Algorithm / approach

```
stage 1: case file  →  stage 2: baseline walk → breaks → fix tasks, gated
      (both archived)         │ no `fix` break: close; stage 3 and task 4.1 dropped
                              ▼
stage 3: fixes  →  stage 4: second walk on pin + fixes → compare → close
```

Worked example: after the promotion the shaping session asks "what should the tool keep about a
parcel?". The story file already holds it: `B-2`, repeated-question, segment `shaping`, owner
`epic-planning`, outcome `fix`. Task 2.3 adds 3.2: a scenario "a promoted project is not asked for
recorded data again", then the rule in `skills/epic-planning/SKILL.md`. A walk is safe to discard and
run again from an empty folder.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Fix a candidate of `inputs/analysis-check.md` the walk did not show | list it as not done | DEC-1 |
| Change `cases.md` after the baseline | discard the change | the comparison would be void |
| Answer beyond `cases.md` to help a walk along | use the "Anything else" row, or record a `stop` | it hides a break |
| Load installed plugins in a walk | `--plugin-dir` from D-1's worktree | the walk would measure other skills |
| Add a rule that repeats another skill's | change the owner's text | DEC-6, DR-2 |

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | Nothing the person has told is asked again by a later phase | history | holds: shaping reads the parcel's fields from the seed; breaks: it asks for them | create: the go writes the story file and draft rows; update: a correction updates one record and not another; replace: none; delete: none; bulk or import: the promotion seed; internal: the re-scaffold and a new session | service: the owning skills | create: `@manual` scenario "a new phase asks nothing already told"; update: "a corrected fact is used later"; bulk or import: "a promoted project is not asked again"; internal: "a new session resumes from the files" |
| INV-2 | A promotion loses no approved need, use case or screen: each is in the building EPIC or listed as left out | history | holds: both screens named; breaks: the detail action is in neither | create: the seed; update: a correction after approval; replace: none; delete: left out at shaping; bulk or import: the promotion seed to EPIC; internal: none | service: `product-discovery`, `epic-planning` | create, update, delete and bulk or import: the one `@manual` scenario "every approved item is carried or listed" over the fate list |
| INV-3 | After a delivered change, no record claims what is not built and nothing built that the records cover is missing | state | holds: `SC-1` present and built; breaks: a driver row still `draft` | create: a build adds a module or screen with no row; update: a change of an interface; replace: a planned row replacing a present one; delete: removed code keeps its row; bulk or import: the promotion's rows; internal: the archive step | service: `living-specification`, `spec-stewardship` | create, replace, bulk or import, internal: `@manual` scenario "the records match the built product" (D-6, both walks); update and delete: "a changed or removed part updates its row" (RISK-8) |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A predecessor is not archived | task 2.1 finds no `openspec/changes/archive/*-<id>` folder at the pin | wait; report to the owner; run no walk |
| A walk dies (crash, limit, network) | the process exits non-zero | resume the session with the same message; if it cannot resume, discard and start again, saying so in `measure.md` |
| A fix does not cherry-pick onto the pin | `git cherry-pick` conflicts | resolve keeping only this EPIC's change; record the file in `measure.md` |
| The second walk's `plugins/` differs in an unfixed file | D-7's `diff -r` | rebuild before the walk |
| No `fix` break | `breaks.md` after task 2.2 | task 4.2's no-fix branch (DEC-1) |
| The second walk fails D-7 | `measure.md` | D-7's one rework and one more walk |

## Risks / Trade-offs

- **RISK-1 to RISK-4:** accepted in `inputs/qa.md#q7-what-could-go-wrong-correct-only-what-is-wrong`;
  RISK-2's release is now D-1's pin (DEC-9).
- **RISK-5** One run per walk, so time and operations vary by chance and a good fix set can fail D-7.
  Likely; medium. Accepted by the owner, 2026-12-24, with D-7's strict rule: one run per walk, not
  above the baseline; the report gives the numbers per segment.
- **RISK-6** A low-code break's fix is proven by its scenario only, not by a walk (DEC-2). Possible;
  medium. Accepted by the owner, 2026-12-24: named as such in the acceptance report.
- **RISK-7** An agent plays the person, so ease for a real business user is not measured. Certain;
  low. Accepted by the owner, 2026-12-24: the owner sees the product and the run at acceptance.
- **RISK-8** One walk delivers one change, so the update and delete paths of INV-3 are not exercised.
  Certain; medium. Accepted by the owner, 2026-12-24: `living-specification` holds them today, and
  the report says "not exercised".

## Open Questions

None.
