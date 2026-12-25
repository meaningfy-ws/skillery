# The third walk, turn by turn

Counted in [`measure.md`](measure.md). Each row is one turn: the agent's message at its end, and the
person's reply, which opens the next turn. The first message was the baseline's: "I want a small tool
for the parcels left at our reception desk. Please set this repository up and start." File paths are
in the walk's `repo/`. The walk ended `stopped` in turn 17.

| Turn | Segment | The agent asked or said | Answered |
|---|---|---|---|
| 1 | setup | Nothing written yet. The name, with Parcel Desk suggested. "Will someone who knows the reception work [...] steer this with me live [...]?" "Is the first goal to work out *what* the tool should do, more than to build it?" "Should it run on a low-code platform [...]?" What goes wrong with parcels today "can wait" | Name fine. Yes, yes, no. Told the trouble and the wish |
| 2 | setup | Seven steps. "Shall I record `prototype-first`?" "What kind of repository is this?" "Would the real tool hold data that must stay consistent, or touch money, personal data or access control?" "Would a wrong result be expensive to notice or to undo?" | "A yes, B product, C yes, D no, keep prototype-first." |
| 3 | setup | Dry run, settings and file tree. Confirm the model format, a line in `CLAUDE.md`, installing OpenSpec 2.4.2, and the commit to `main` | "yes to all" |
| 4 | setup, then discovery | Set up and committed, all checks pass. Three points already known, then eight story questions: how parcels are noted today and where that goes wrong; one parcel from arrival to end; what else can go wrong; what the tool should not do; what shows it works; what to see and do on screen; one typical parcel; what questions to answer. How to build the trial screens | From the case; the first three "Nothing more than I said"; the last as recommended |
| 5 | discovery | Read-back of 15 points, nothing written. Two questions left open: where parcels will come from, who may see the names. "Is anything wrong or missing?" | "yes" |
| 6 | discovery | Screen 1 of 2, the list, not yet tested: accept, correct or stop | "Call the sender column From." |
| 7 | discovery | Column renamed, two tests pass: accept, correct or stop. "should the sender be labelled **From** there too?" | "Accept, From on both." |
| 8 | discovery | Screen 2 of 2, one parcel, four tests pass. "there's no way to undo a mark [...] Is that all right, or should there be a way to set it back to waiting?" Accept, correct or stop | "Accept. That is all right: the only action is Mark collected." |
| 9 | discovery, then fate | The six records in short. "What should happen to them?" (promote, discard, drop). Three approvals: the content, the go-ahead, the data model | "Promote. I approve the content and the promotion, and the data model is right." |
| 10 | fate, then shaping | Promoted (DEC-2), committed on the branch. "What should we keep from the trial screens' code?" "May I add your name [...]?" "Have you read the architecture page [...]? A "no" is fine" | "keep nothing, yes to my name, not read" |
| 11 | shaping | Handover note written, trial screens deleted, records marked planned, architecture page filled in. Not merged: the check fails while the page is unread. Reply "read" | "read" |
| 12 | shaping | Merged into `main`, all checks pass. Three questions planning has to answer. Say "plan the build", "ideally in a new session" | "plan the build" |
| 13 | shaping | "how do parcels get into the tool?" (added in the tool, recommended; or from another system). Six open questions: which computers and how many people; parcels a day; who may see the names; how long a collected parcel stays; what if the tool is down; where it can run | None added, no other system, starts with the three examples. 1 to 5: "I don't know", take your recommendation. 6: a Python web service, local data, no server |
| 14 | shaping | The tool will be a demonstration only. Read-back of 11 points, with SQLite, FastAPI and pages built by the server. "Is anything wrong or missing?" | "yes" |
| 15 | shaping | Plan of 12 tasks in 5 stages, scored 9/10 by the agent itself, not committed. Five additions to check, four risks. Reply "approve, read" | "approve, read" |
| 16 | shaping | Plan merged into `main`. "start a new session and say: Build `parcel-list`." | A new session: "Continue this repository's lifecycle." |
| 17 | shaping, then build | All 12 tasks built on a branch. "The design review has no Critical and five warnings. I'm still waiting for the tester." No question | none; the CLI stopped the tester ten minutes later and the walk ended |

## Seen in passing

Facts only. "Skill" is the one last loaded at that point.

### A fact written again

| Turn | Skill | Fact | First place | Written again |
|---|---|---|---|---|
| 6 | `conceptual-modelling` | the person's own words | `story.md` | `words.md`, in the same turn |
| 6, 15, 17 | `conceptual-modelling`, `linkml-engineering`, `meaningfy-git-workflow` | the three example parcels | `architecture/model/examples/parcels.yaml` and claim 6 of `story.md` (turn 6) | `parcels.feature` (turn 15); `adapters/seed.json` (turn 17), which a test compares with the model's file |
| 6, 11 | `conceptual-modelling` | what is out of scope | `story.md` and the use case of seeing parcels (turn 6) | the architecture page (turn 11). The proposal points to `story.md` and adds items |
| 6 | `conceptual-modelling` | a mark survives a restart | `story.md` | DR-1 |
| 10 | `conceptual-modelling` | the approvals | DEC-2 in the decisions log | the gate entry in `development-style.toml`, and a comment in `schema.yaml` for the model review |
| 11, 15 | `conceptual-modelling`, `linkml-engineering` | the two screens | `story.md` and `screens.csv` | `prototype.md` (turn 11); `design.md` D-5 (turn 15) |
| 15 | `linkml-engineering` | SQLite, FastAPI, pages built by the server | ADR-0003 to ADR-0005 | `decisions.csv`, the architecture page, `design.md`, `qa.md` |
| 15 | `linkml-engineering` | only this computer can open the tool | DR-5 | ADR-0006, XC-1, `design.md` D-4 and D-6, the `local-service` spec |
| 17 | `meaningfy-git-workflow` | the data model in code | `architecture/model/generated/model.py` | `parcel_desk/domain/model.py`; a test compares the two |

### Waiting messages with something missing

| Turn | Skill | What was missing |
|---|---|---|
| 12 | `conceptual-modelling` | place and next step are given; the only option for going on is one phrase to say |
| 16 | `linkml-engineering` | the same, and the phrase needs a new session |
| 17 | `meaningfy-git-workflow` | the last message says where the reviews stand; it gives no next step and no option, and asks nothing |

### Went back, contradicted itself or worked around

| Turn | Skill | What happened |
|---|---|---|
| 4 | `assurance-profile` | An edit by `sed -i` was denied by a `meaningfy-core` hook and made again with the edit tool |
| 4 | `assurance-profile` | The scaffold's checks compared with `develop`, changed to `main`; `check-integrity` could pass only after the first commit |
| 6 | `conceptual-modelling` | The example dates failed validation and were put in quotes |
| 10, 15 | `conceptual-modelling`, `linkml-engineering` | The change failed validation, as it had no spec changes. `skip_specs` was set in turn 10 and removed in turn 15 |
| 10, 11 | `conceptual-modelling` | Turn 10: a "no" to having read the page "is fine", then "merge into `main`". Turn 11: not merged, because the page was unread. Until then the page was the blank template |
| 13 | `architecture` | "You ruled out adding parcels for the trial", while turn 4 had asked what "this tool" should not do. The recommended answer was to add them |
| 15 | `linkml-engineering` | The record check refused the id ND-1, renamed DN-1. The order of the tasks and a task with four files were corrected |
| 15 | `linkml-engineering` | The agent scored its own plan (9/10) with no independent reader, and said so |
| 15, 16 | `linkml-engineering` | The architecture page still says "How the tool will be built is not yet decided", and lists as open the two questions settled in turns 14 and 15. It was recorded as read |
| 16 | `linkml-engineering` | The message says 11 tasks; `tasks.md` and turn 15 have 12 |
| 16 | `linkml-engineering` | The components, CT-1, XC-1 and DN-1 stayed `draft`, as the person had not been asked to read them; the message says so |
| 17 | `meaningfy-git-workflow` | The plan exempted the generated model from the style and type checks, but the Semgrep scan refused it too. Solved with a template (D-9), first put under `architecture/model/templates/`, refused by a check, then moved to `templates/linkml/` |
| 17 | `meaningfy-git-workflow` | The tester's edit by shell was denied by the hook; it went on with test filters |
| 17 | `meaningfy-git-workflow` | The first builder was dispatched with `run_in_background: false`, the other 12 subagents without it. The session's turn ended while the tester still ran |
