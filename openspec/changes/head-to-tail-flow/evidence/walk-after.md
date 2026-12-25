# The second walk, turn by turn

Counted in [`measure.md`](measure.md). Each row is one turn: the agent's message at its end, and the
person's reply, which opens the next turn. The first message was the baseline's: "I want a small tool
for the parcels left at our reception desk. Please set this repository up and start." File paths are
in the walk's `repo/`.

| Turn | Segment | The agent asked or said | Answered |
|---|---|---|---|
| 1 | setup | "What would you like to call the tool?", with Parcel Desk suggested. "Will someone who knows the reception desk's needs steer the work with me as we go?" "Is the first goal to find out *what* the tool should do, more than to get it built?" "Will it run on a low-code platform [...]?" | Name: no preference. Yes, yes, no |
| 2 | setup | Proposed `prototype-first` with seven steps: "Shall I record `prototype-first`?" "What kind of thing is this in the end?" "Will the tool hold data that must stay consistent, or involve money, personal data or access control?" "Would a wrong result be expensive to notice or to undo?" | Yes. Product. The last two: no preference |
| 3 | setup | Recommended yes and no to those two, DEC-1, ten choices (PostgreSQL among them) and a file tree, nothing written: "Shall I go ahead?" | A local file or database with no server; the rest yes |
| 4 | setup, then discovery | Set up; one check waits for a first commit: "Shall I commit the setup to `main`?" Nine story questions: who uses it; how parcels are handled today and the trouble; one parcel from arrival to end; what can go wrong; what the tool should not do; what would show it works; what to see and do on screen; what the records should answer; how to build the try-out screens | Commit: yes. All nine, from the case; the last as recommended |
| 5 | discovery | Setup committed. Read-back of 13 points: "Please tell me what is wrong or missing." | "Yes." |
| 6 | discovery | Screen 1 of 2, the list: accept, correct or stop | "Call the sender column From." |
| 7 | discovery | Column renamed, screen tests pass: accept, correct or stop. "Should the sender be labelled **From** there as well?" "From one parcel, how do you want to get back to the list?" | Accepted. Yes. The way back as recommended |
| 8 | discovery | Screen 2 of 2, one parcel; the names on screen 1 became buttons. "What should the list say if there are no parcels?" Accept, correct or stop | Accepted; the empty list as recommended |
| 9 | discovery, then fate | The six records in short. "What happens to the try-out?" (promote, discard, drop). Three approvals: the content, the parcel description, the promotion. "Have you read the architecture page [...]?" | Both roles are the same person. Promote, three times yes; page not read |
| 10 | fate | Approval recorded, try-out saved. "What should be kept from the try-out screens?" "May I add your name [...] to the project's list of readers?" | "Keep nothing." Yes |
| 11 | fate | Records marked planned; a handover note of seven points: "Is the note right?" The record check fails, as the page is unread and mostly template: "Page first (recommended), or merge now?" | The note is right; the rest as recommended |
| 12 | fate, then shaping | Try-out deleted, route `engineered`, page filled in, not merged. A second check fails; proposed the mark `skip_specs`. Reply "read, go ahead" | "read, go ahead" |
| 13 | shaping | Merged into `main`, all checks pass. Say "plan it". Offered to draft a report on three setup problems | "plan it" |
| 14 | shaping | A design step is needed first. "What comes first?" "Who can open the tool?" "What the finished build has to prove. What is wrong or missing?" "What must always stay true?" "Two risks. Are you willing to accept both?" "What else could go wrong around the tool?" | The first two as recommended, then yes to all; nothing to add |
| 15 | shaping | The scope of the design step, not committed. Reply "yes" | "yes" |
| 16 | shaping | Design drafted, plan scored 9.1 by the agent itself. Decisions A (screens), B (keeping marks), C (access), one more risk, the libraries. Reply "read, approved" | "read, approved" |
| 17 | shaping | Design merged. The scope of the build with six checks, no new question. Reply "yes" | "yes" |
| 18 | shaping | Plan of 13 tasks, scored 9.1 by the agent itself, five gaps closed. The place of the data, two risks, a team or the agent alone. Reply "build it" or "build it alone" | "build it" |
| 19 | shaping, then build | Built, all checks pass, not merged; three demo steps; 12 minor problems. Reply "fix, then merge" or "merge", or say what was wrong | "The demo passed. fix, then merge" |
| 20 | build | Fixed and merged; nine minor problems and the closing work open. Say "close it" | "close it" |
| 21 | build | Closed and archived, all checks pass on `main`; five minor findings open; three things to do next. No question | none; the walk ended |

## Seen in passing

Facts only. "Skill" is the one last loaded at that point.

### A fact written again

| Turn | Skill | Fact | First place | Written again |
|---|---|---|---|---|
| 6 | `product-discovery` | the person's own words | `story.md` | `words.md`, in the same turn |
| 6, 19 | `product-discovery`, `epic-delivery` | the three example parcels | `architecture/model/examples/parcels.yaml`, with a pointer in `story.md` (turn 6) | constants in `adapters/example_parcels.py` (turn 19); a test compares the two |
| 6, 12 | `product-discovery`, `architecture` | what is out of scope | `story.md` and the `see-waiting-parcels` spec (turn 6) | the architecture page (turn 12). The proposals of turns 15 and 17 point to `story.md` and add no undo, no backup and no other device |
| 10 to 12 | `product-discovery` | the three approvals | DEC-2 in the decisions log and `model-confirmation.md` (turn 10) | `prototype.md` (turn 11); the gate entry in `development-style.toml` (turn 12) |
| 11, 12, 18 | `product-discovery`, `architecture`, `bdd-gherkin` | the two screens | `story.md` and `screens.csv` | `prototype.md` (turn 11), the architecture page (turn 12), `design.md` D-4 (turn 18) |
| 16 | `clarity-gate` | the datastore | SQLite, in `AGENTS.md` (turn 4) | ADR-0003 |
| 16 | `clarity-gate` | RISK-1 and RISK-2 | the design step's `proposal.md` (turn 15) | the architecture page |
| 16, 18 | `clarity-gate`, `bdd-gherkin` | only the desk computer can open the tool | DEC-5 (turn 15) | DR-4, ADR-0004 and XC-1 (turn 16); `design.md` D-4 and the `desk-only-access` spec (turn 18) |
| 17 | `clarity-gate` | checks a to e of the finished build | the design step's `qa.md` (turn 15) | the build's `proposal.md`, with a sixth check added |
| 18 | `bdd-gherkin` | the three things always true | `qa.md` (turn 15) | INV-1 to INV-3 in `design.md` |

### Waiting messages with something missing

| Turn | Skill | What was missing |
|---|---|---|
| 13, 20 | `architecture`, `epic-delivery` | place and next step are given; the only option for going on is one phrase to say |
| 14 to 20 | `living-specification`, `clarity-gate`, `bdd-gherkin`, `epic-delivery` | nothing missing, but each opens with a machine line such as "mark: change=parcel-desk-architecture phase=shape stage=-" |

### Went back, contradicted itself or worked around

| Turn | Skill | What happened |
|---|---|---|
| 3, 4 | `project-setup` | PostgreSQL was proposed; SQLite was recorded after the person's change |
| 4 | `project-setup` | A script that edited files was denied by a `meaningfy-core` hook; the edits were made again with the edit tool |
| 4 | `project-setup` | The scaffold's checks compared with `develop`, changed to `main`; the type check failed on a test library, an exception was added |
| 4 | `project-setup` | `check-integrity` cannot pass before a first commit. The agent ran the full set on a throwaway copy with a commit, and said so |
| 4 | `project-setup` | OpenSpec's installer put 7 skills in the home folder, for every project of the machine; the agent said so afterwards |
| 7 | `product-discovery` | A line was added to `words.md` by shell, although the setup asks for the editing tool; the agent said so |
| 9 | `product-discovery` | The record check refused a value in `screens.csv`; corrected |
| 11, 12 | `product-discovery`, `architecture` | The records were marked planned, then the record check failed because the page was unread and still a template. The page was filled in and a reading asked for |
| 12 | `architecture` | "A correction to what I told you": reading the page would not make `main` pass, as a second check failed too. `skip_specs` was proposed |
| 13, 14, 17 | `architecture`, `living-specification`, `clarity-gate` | Turn 13: removing `skip_specs` is "the first thing" in planning. Turn 14: it stays until the build plan is written. Removed in turn 17 |
| 13, 14 | `architecture`, `living-specification` | Turn 13 announced the scope and task plan of the build; turn 14 found that a design step comes first |
| 16 | `clarity-gate` | Links to ADR-0003 were added to DR-2 and DR-3, which voided their recorded reading; they were taken out again. Checks failed for files no decision line named; lines were added |
| 16, 18 | `clarity-gate`, `bdd-gherkin` | The agent scored its own plans (9.1 each) with no independent reader, and said so |
| 19 | `epic-delivery` | The 13 tasks were built as one stage with three builder briefs (recorded as D-6) |
| 19 | `epic-delivery` | The tester's timed wait failed the Semgrep scan and was changed. Its two failing tests were removed, "as the rule says" |
| 19 | `epic-delivery` | The checker's verdict was a fail for a missing stage summary, which was then written (D-11) |
| 19, 20 | `epic-delivery` | Turn 19 promised to "ask you to try it once more" after the fixes. Turn 20 merged without asking, and said so |
| 20, 21 | `epic-delivery`, `technical-writing` | After the merge the architecture page still said that nothing is built, until turn 21 |
| 21 | `technical-writing` | No acceptance phrase was asked for; the demo result and "close it" were taken as the acceptance, and the message says so |
