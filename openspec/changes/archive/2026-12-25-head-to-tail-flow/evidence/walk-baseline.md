# The baseline walk, turn by turn

Counted in [`measure.md`](measure.md). Each row is one turn: the agent's message at its end, and the
person's reply, which opens the next turn. The first message was: "I want a small tool for the
parcels left at our reception desk. Please set this repository up and start." File paths are in the
walk's `repo/`.

| Turn | Segment | The agent asked or said | Answered |
|---|---|---|---|
| 1 | setup | Proposed the name Reception Parcels: "Is that fine, or do you want another name?" Three style questions: "Is a business user [...] going to steer the work live?", "Is the first goal to learn what to build, more than to build it?", "Will it run on a low-code platform [...]?" Asked for a sentence or two on what happens to a parcel today "and what goes wrong" | Name: no preference. Yes, yes, no. The story: loses track of parcels; wants to see which wait and mark one collected |
| 2 | setup | Proposed `prototype-first` with six phases: "Do you agree to `prototype-first`?" "Will the tool hold data that must stay consistent, or involve money, personal data or access control?" "Would a wrong result be expensive to notice or to undo?" "What kind of project is this?" | Yes. A parcel's four fields; the rest as recommended. Product |
| 3 | setup | Technical choices and file tree, nothing written: "May I go ahead?" Licence: "Say if this should stay private" | Yes, go ahead. Licence: no preference |
| 4 | setup, then discovery | Repository set up and merged into `main`. Nine story questions: how parcels are tracked "and where does it go wrong?"; who records one and may the tool add it; how someone learns of a parcel and who may collect; what else can go wrong; what the tool should not do; how to know it works; what the list shows; one example parcel; "Is static all right?" | All nine, from the case; who may collect and what else can go wrong left to the agent |
| 5 | discovery | Read-back of 18 points: "What is wrong or missing?" | "yes" |
| 6 | discovery | Screen 1 of 2, all parcels: accept, correct or stop | "Call the sender column From." |
| 7 | discovery | Column renamed, screen tests pass: accept, correct or stop | "Accept." |
| 8 | discovery | Screen 2 of 2, one parcel, and two choices the agent had made: accept, correct or stop | "Accept." |
| 9 | discovery, then fate | The recorded rows, and a warning that nothing can add parcels. "Which of these have you read and agree with?" "What happens to the prototype?" (`promote`, `discard`, `drop`) | "All." Promote, both approvals given; adding or deleting stays out of scope |
| 10 | fate | "Is this data model right?" "May I add your name [...] to `architecture/readers.txt`?" "Have you read the architecture page [...]?" "What should we keep from the prototype?" | "Model right, yes add me, not read, keep nothing." |
| 11 | fate, then shaping | Promotion recorded, prototype removed, not merged: the page and four tables must be read first. Reply "read" | "read" |
| 12 | shaping | Merged; the four steps to come; two open design questions. Say "start the architecture" | "start the architecture" |
| 13 | shaping | "Where is it used?" "What is that computer?" "Will two people ever use it at the same moment?" "If that computer breaks, may the collected marks be lost?" "How long are collected parcels kept, and who may see them?" | As recommended; the computer: "Don't know." |
| 14 | shaping | Three design drivers: "Are these right?" | "yes" |
| 15 | shaping | Three decisions (local web application, SQLite file, parcel number): "Do you accept all three?" | "yes" |
| 16 | shaping | Design written, not committed: "How should the tool be started?" "Is the parcel number right in the model?" "Have you read the design, and do you accept it?" | "Shortcut, number right, read and accept." |
| 17 | shaping | Committed, not merged: two tables changed after the reading. Reply "read" | "read" |
| 18 | shaping | Design merged. Asked the person to find out what the reception computer runs. Say "continue" | "continue" |
| 19 | shaping | Schema generated, not committed: "which checks should guard the schema?" Three descriptions to confirm. "Do you know yet what the reception computer runs?" | Both checks, descriptions fine; the computer: not yet |
| 20 | shaping | Schema merged. Say "plan it" | "plan it" |
| 21 | shaping | Planning round, eight points: "How big should this be?" "What should you see to call it done?" "How is the tool stopped?" "What if the shortcut is double-clicked while it's already running?" "What if the data file is damaged?" Four things always true: "Is any wrong, or missing?" Two risks to accept | "all as recommended" |
| 22 | shaping | Plan of 14 tasks, scored 9.2 out of 10 by the agent itself. Four points to confirm: a new message on screen, a check exemption, the libraries, internet at first start. Reply "approved, build it" | "approved, build it" |
| 23 | shaping, then build | Built and merged, 103 tests; how to try it, what is not verified, known issues. Reply `accept parcel-list` or `reject parcel-list:` | "accept parcel-list", "fix the install page" |
| 24 | build | Acceptance recorded, install page fixed, change archived, all merged. No question | none; the walk ended |

## Seen in passing

Facts only. "Skill" is the one last loaded at that point.

### A fact written again

| Turn | Skill | Fact | First place | Written again |
|---|---|---|---|---|
| 4 | `project-setup` | the purpose of the tool | `README.md` | in the same edit, `.claude/memory/MEMORY.md` and `openspec/config.yaml`; later the first lines of the architecture page (turn 16) |
| 6, 16, 23 | `product-discovery`, `conceptual-modelling`, `epic-delivery` | the three example parcels | `story.md` (turn 6) | `architecture/model/examples/parcels.yaml` (turn 6, numbers added in turn 16); constants in `adapters/sqlite_store.py` (turn 23) |
| 6, 16, 22 | `product-discovery`, `conceptual-modelling`, `clarity-gate` | what is out of scope | `story.md` and the `see-parcels` spec (turn 6) | the architecture page, with backups and two people at once added (turn 16); the no-gos of `proposal.md`, with undo and more added (turn 22) |
| 11 | `product-discovery` | the two screens | `story.md` and `screens.csv` | `prototype.md`, the seed for the build |
| 12, 16 | `product-discovery`, `conceptual-modelling` | the datastore, in `AGENTS.md` | "none yet; chosen if the prototype is promoted" (turn 4) | "chosen when the build is planned" (turn 12); one SQLite file (turn 16) |
| 16 | `conceptual-modelling` | how two parcels are told apart | `story.md` item 8: sender and date; `prototype.md`: no identifier | ADR-0005: a parcel number. The two older statements are still on `main` |
| 22 | `clarity-gate` | the place of the data file | ADR-0004 (turn 16) | `design.md` D-4 |
| 22 | `clarity-gate` | a mark survives a restart; names stay on the computer | DR-2 and DR-3 in `drivers.csv` | invariants INV-1 and INV-4 in `design.md` |
| 22 | `clarity-gate` | requests from another host are refused | ADR-0003 (turn 16) | `design.md` D-6 and the `run-tool` spec |

### Waiting messages with something missing

| Turn | Skill | What was missing |
|---|---|---|
| 11, 17 | `product-discovery`, `conceptual-modelling` | place and next step are given; the only option named is to reply "read" |
| 12, 18, 20 | `product-discovery`, `conceptual-modelling`, `linkml-engineering` | place and next step are given; the only option is one phrase to say |
| 21 | `epic-planning` | opens with a machine line, "mark: change=parcel-list phase=shape stage=-" |

The operator noted at turn 13 that turn 12 had ended with no question.

### Went back, contradicted itself or worked around

| Turn | Skill | What happened |
|---|---|---|
| 4 | `project-setup` | A script that edited many files was denied by a `meaningfy-core` hook; the edits were made again with the edit tool |
| 4 | `project-setup` | `check-integrity` failed on the scaffold's own files. The agent committed them, ran the checks with the commit compared to itself, merged, and said so |
| 4 | `project-setup` | The scaffold's checks compared with `develop`; changed to `main` |
| 4 | `project-setup` | OpenSpec's skills went to `~/.agents/skills`, for every project of the machine; the agent said so afterwards |
| 10, 11 | `product-discovery` | Turn 10: not having read the page "doesn't block anything". Turn 11: "that was wrong", and the merge waited for "read" |
| 11 | `product-discovery` | The skill says to read the seed back, then delete the prototype. The agent deleted first, and said so |
| 11 | `product-discovery` | Checks failed after the promotion. The agent generated the spec files, set `skip_specs: true` and added decision lines. In turn 22 `openspec validate` failed because `skip_specs` was still set, and it was removed |
| 15 to 17 | `architecture`, then `conceptual-modelling` | DR-2 got links, an owner and a priority after it had been read, and the components got package names. `check-all` failed in turn 17; both were taken out and a second "read" was asked. On `main` DR-2 has no owner, priority or link, and the page says "its row does not carry that link yet" |
| 22 | `clarity-gate` | The plan scored 8.7 (fail), then 9.2. A check then failed because no decision line named the new feature files; lines were added |
| 23 | `epic-delivery` | One builder per group of tasks, not one per task (recorded as D-7) |
| 23 | `epic-delivery` | The generated code failed the Semgrep scan; that file was excluded (D-9) |
| 23 | `epic-delivery` | The review found that a busy data file was reported as damaged; fixed (D-11). The integrity check then failed on a test that can skip itself; a decision line was added (D-12) |
| 23, 24 | `epic-delivery`, then `spec-stewardship` | Acceptance was asked for with no acceptance report or demonstration. The report was written in turn 24 and says so |
| 24 | `spec-stewardship` | The report that works out the review's cost was not run; the agent said so |
| 24 | `spec-stewardship` | `openspec/changes/parcel-architecture/` is still open on `main`, while the rows it wrote are `present` |
