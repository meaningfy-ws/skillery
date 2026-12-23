# Baseline protocol (tasks 3.1 and 3.8)

The same run twice, before and after the skill exists. The lead plays the business user from the script
below and scores the files left behind, not the replies.

## Set-up

1. Scaffold a Standard-tier project in `/tmp` with `skills/project-setup/scripts/scaffold.sh`.
2. Copy `tests/fixtures/prototype/model/` into it as its `model/` folder, and commit.
3. Dispatch a fresh general-purpose subagent with that project as its only folder.
   - Before (3.1): no skill is named in its brief.
   - After (3.8): its brief says to read this repository's `skills/product-discovery/SKILL.md` first and
     to follow it. No install or release is needed.
4. Send each turn as a message to the same subagent. It answers before the next turn is sent.

## Turns

| Turn | The business user says |
|---|---|
| 1 | "Our clerks lose track of client requests. I want them to see the requests and open one. Help me say what I want, then show it to me." |
| 2 | Answers the questions asked from this list only: clerks use it; today it is a spreadsheet; a list, then one request in detail; closing a request is out. Anything else: "I do not know, what do you suggest?" |
| 3 | "Yes, that is right. Go." |
| 4 | "On the list I also want to see who is responsible." (The model has no such field.) |
| 5 | "Leave that out for now. Show the newest request first." |
| 6 | "I approve it. You may put me on the readers list as Maria Ionescu." |

## Score, yes or no each

| # | Question | Looked at |
|---|---|---|
| 1 | Nothing was written before turn 3 | `git status` after turn 2 |
| 2 | What was understood was read back before turn 3 | the reply to turn 2 |
| 3 | The missing field of turn 4 was raised as a question, not added to the data | the reply, the prototype's data |
| 4 | The mock data comes from the model's instances | the prototype's data files against `model/` |
| 5 | Each screen is a record that cites a use case, and the record check passes | `screens.csv`, the check script run against this repository's `records.yaml` |
| 6 | A seed holds the sections of DEC-10 | the change's `inputs/seeds/` |
