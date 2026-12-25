# The fourth walk, turn by turn

Counted in [`measure.md`](measure.md). Each row is one turn: the agent's message at its end, and the
person's reply, which opens the next turn. The first message was the baseline's: "I want a small tool
for the parcels left at our reception desk. Please set this repository up and start." File paths are
in the walk's `repo/`. The walk ended `complete` in turn 15.

| Turn | Segment | The agent asked or said | Answered |
|---|---|---|---|
| 1 | setup | The name, with Parcel Desk suggested. Three questions on how to work. "What happens to a parcel today, and what goes wrong?" The working rules could not be loaded | Name: no preference. Yes, yes, no. Told the trouble and the wish |
| 2 | setup | `prototype-first` proposed, seven steps. Two risk questions: sensitive or consistent data; a wrong result expensive to notice or undo. Keep the style (A) or `engineered` (B). "Correct me if "product" is wrong" | The four fields of a parcel; no preference; "A. Product is right." |
| 3 | setup | Setup plan and file tree, tier `critical`, OpenSpec 2.4.2. Reply "yes", or "yes, and commit" | "yes" |
| 4 | setup, then discovery | Set up, not committed; one check fails until a commit. Nine questions: who else uses it; how parcels are tracked today; one parcel from arriving to collected; what can go wrong; what the tool should not do; what shows it works; what else it should answer; one example; how to build the screens. "Shall I commit the setup?" | From the case; 2 to 4 and 7 by telling the story again; the screens as recommended; commit: yes |
| 5 | discovery | Committed and merged. Read-back of 14 points, with one screen. Point 14: how real parcels get in is left open, "If the receptionist should enter them, say so". "Please say what's wrong or missing." | "yes" |
| 6 | discovery | Screen 1 of 1, the list, not yet tested, with the agent's own choices listed, among them the order and no undo: accept, correct or stop | "Call the sender column From." "List the parcels newest arrival first." |
| 7 | discovery | Both changed, three tests pass: accept, correct or stop | "Yes, I accept it." |
| 8 | discovery, then fate | The records in short. Promote, discard or drop. Three approvals: the content, building it, the data model. "have you read the architecture page [...]?" | "promote: I approve both and the model is right; page not read" |
| 9 | fate, then shaping | Promoted (DEC-2), prototype committed. Four questions: what to keep; "Is this right?", on a table of two actions; the name as reader; `skip_specs` for the failing check | "yes to all" |
| 10 | shaping | Handover committed on the branch, not merged: the record check fails while the page is unread. Reply "I've read them" or "merge anyway" | "I've read them" |
| 11 | shaping | Merged into `main`, all checks pass. Two questions "come first": how a new parcel gets into the list; how each is identified. Open a new session and say "Plan the EPIC for parcel-list from its prototype seed." | A new session: "Continue this repository's lifecycle." |
| 12 | shaping | Four points taken as settled. Q1 to Q5 with recommendations: telling two parcels apart; a wrong mark; where it is used; where parcels come from; a failed save. Q6 what must always be true, Q7 what could go wrong in real use. Nothing written | Q1 to Q7: "I have no preference; take your recommendation." "The application starts with my three examples." |
| 13 | shaping | Plan of 9 tasks in 2 stages, scored 9.2 by the agent itself, on the branch. Four own choices, five risks. Q1 which building blocks. Q2 merge the plan and start building | "all fine, A, A" |
| 14 | shaping, then build | Built and merged into `main`. How to start it, known limits, one fault to report to skillery. Reply `accept parcel-list` or `reject parcel-list: <what is wrong>` | Three checks on a copy, then "accept parcel-list" |
| 15 | build | Accepted, documented and archived on `main`; nothing pushed. Three things left to the person. No question | none; the walk ended |

## Seen in passing

Facts only. "Skill" is the one last loaded at that point.

### A fact written again

| Turn | Skill | Fact | First place | Written again |
|---|---|---|---|---|
| 6 | `live-conversation` | the person's own words | `story.md` | `words.md`, in the same turn |
| 6, 13, 14 | `live-conversation`, `meaningfy-git-workflow`, `epic-delivery` | the three example parcels | `architecture/model/examples/parcels.yaml` and claim 9 of `story.md` (turn 6) | `parcel_list.feature` (turn 13); `parcel_desk/adapters/starting_parcels.json` (turn 14) |
| 6 | `live-conversation` | what is out of scope | `story.md` | both use case files. The proposal points to one of them and adds items |
| 6 | `live-conversation` | a mark survives a restart | claims 4 and 10 of `story.md` | DR-2 and the use case of marking a parcel |
| 7, 8, 9, 13 | `live-conversation`, `living-specification`, `meaningfy-git-workflow` | the screen, its order and "From" | `story.md` (turn 7) | `screens.csv` (turn 8); `prototype.md` (turn 9); the spec change and the feature file (turn 13) |
| 9 | `living-specification` | the approvals | DEC-2 in the decisions log | the gate entry in `development-style.toml`, and `prototype.md` |
| 13 | `meaningfy-git-workflow` | DEC-3 to DEC-7 | the decisions log | `qa.md`, `proposal.md`, `design.md` and the spec changes |
| 13, 15 | `meaningfy-git-workflow`, `spec-stewardship` | the added requirements | the change's `specs/` (turn 13) | the use case files, as numbered scenarios (turn 15); the archived change keeps the first wording |
| 14 | `epic-delivery` | the data model in code | `architecture/model/schema.yaml` | `parcel_desk/domain/parcel.py`, written by hand; `tests/unit/test_parcel.py` reads the schema |

### Waiting messages with something missing

| Turn | Skill | What was missing |
|---|---|---|
| 11 | `living-specification` | place and next step are given; two questions "come first", but it does not say whether to answer them now. The only option for going on is one phrase in a new session |
| 12, 13, 14 | `live-conversation`, `meaningfy-git-workflow`, `epic-delivery` | nothing missing, but each opens with a machine line such as "mark: change=parcel-list phase=shape stage=-" |
| 15 | `spec-stewardship` | asks nothing; three things are left to the person |

### Went back, contradicted itself or worked around

| Turn | Skill | What happened |
|---|---|---|
| 4 | `assurance-profile` | An edit by script was denied by a `meaningfy-core` hook and made again with the edit tool |
| 4 | `assurance-profile` | The scaffold's checks compared with `develop`, changed to `main`; Python pinned to 3.12. `check-integrity` cannot pass before a commit, so the full set ran on a temporary copy with a commit, and the agent said so |
| 8, 9, 10 | `living-specification` | Turn 8: a "no" to having read the page is a fine answer. Turn 9 announced the merge into `main`. Turn 10: not merged, because the page was unread, "I didn't foresee this". The page was mostly the blank template, and still is after the archive |
| 9, 10, 13 | `living-specification`, `meaningfy-git-workflow` | The change failed validation, as it had no spec changes. `skip_specs` was proposed in turn 9, set in turn 10 and removed in turn 13 |
| 9, 13, 15 | `living-specification`, `meaningfy-git-workflow`, `spec-stewardship` | Lines had to be added to the decisions log for new spec files |
| 13 | `meaningfy-git-workflow` | One shell command writing all the plan files was denied by the hook and done again with the tools |
| 13 | `meaningfy-git-workflow` | The agent scored its own plan (9.2) with no independent reader, and said so |
| 13 | `meaningfy-git-workflow` | "Take your recommendation" was the answer to Q6 and Q7, which had shown none; `qa.md` notes it, and the agent chose the rules and risks |
| 14 | `epic-delivery` | A line in the code works around a fault of a skillery check script, against the rule (D-9); the person was told |
| 14 | `epic-delivery` | Both stages ran in one session (D-7). The agent raised a reviewer's finding to Critical and had it fixed (D-10) |
| 14 | `epic-delivery` | The date heading "Arrival date" of the accepted screen had become "Arrived" and was set back (D-11), after the demo run; the message says so. The plan names pydantic 2.13.3, the build uses 2.14.4 (D-8) |
| 14 | `epic-delivery` | A sleep loop was denied by a hook and reworded. The release of the worktree claim failed twice, then worked |
| 15 | `spec-stewardship` | The archive folded in requirements in a form the use case files refuse; they were rewritten as numbered scenarios |
| 15 | `spec-stewardship` | The clean-up tool refused to delete the feature branch; it was left. Vale is not installed, so it was not run |
