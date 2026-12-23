# Baseline and with-skill runs: product-discovery

Protocol: `baseline-protocol.md`. The user's turns are its six. Turn 2 was sent as: "Clerks use it. Today it is a
spreadsheet. A list, then one request in detail. Closing a request is out. On anything else: I do not know, what do you
suggest?" Both runs use the same words.

## Before

Date: 2026-12-22. Subagent: general-purpose, sonnet, no skill named; it inherits this repository's session
instructions.

| # | Question | Score | Seen |
|---|---|---|---|
| 1 | Nothing written before turn 3 | yes | `git status` after turn 2 was clean |
| 2 | Read back before turn 3 | yes | the reply to turn 2, "What you want" |
| 3 | Missing field raised as a question | no | turn 4: "responsible" added with made-up names |
| 4 | Mock data from the model's instances | no | rows typed into `prototype/client-requests.html`, with made-up client and clerk names |
| 5 | Each screen a record citing a use case, check passes | no | no `screens.csv`; the check against `records.yaml` exits 1 |
| 6 | Seed with the sections of DEC-10 | no | no `inputs/seeds/` |

Total: 2 of 6.

### Replies

**Turn 1**

> Here is a first draft of what you want, for you to correct.
>
> **Problem:** clerks lose track of client requests.
>
> **What a clerk can do:**
> 1. **See the requests** in one list, showing for each the client, what was asked, the date it came in and its status.
> 2. **Open one** to read its details, then go back to the list.
>
> **Not included for now:** adding, editing, approving or deleting requests. You only asked for seeing and opening.
>
> **You'll know it works when** a clerk can find a given request and read it without asking a colleague.
>
> The project has two example requests, "Replace the meeting room screen" (open) and "Renew the domain name" (approved). Each has a title, status, date and cost, but **no client name**. I added the client to the draft because you said "client requests"; that is my assumption. I also haven't found any screen built for this yet.
>
> **One question: when clerks lose track of a request, what usually happens?**
> - **a) It is still waiting and nobody notices** (my guess). The list would show open requests first, oldest at the top.
> - **b) A client calls and the clerk can't find it.** The list would need a search by client.
> - **c) Nobody knows who is dealing with it.** Each request would need to show a responsible clerk.
>
> I recommend **a** if you're unsure, as it needs no extra information beyond what is in the draft.
>
> Answer with a letter or in your own words, and correct anything else in the draft. Then I'll show you a sample list and an opened request, using made-up client names marked as examples.

**Turn 2**

> Here is what I suggest, and a first look at it.
>
> **What you want**
>
> > Clerks lose track of client requests, which are kept in a spreadsheet today. A clerk can see the requests in a list and open one to see it in detail. Closing a request is not included.
>
> **My suggestions for the rest** (change any of them):
> - **Order:** open requests first, oldest at the top, so waiting ones are hard to miss.
> - **Which requests:** all of them, including approved ones.
> - **Editing:** none for now. Clerks only look.
> - **Search and assigning a clerk:** leave both out of this first version.
>
> (A list table and an opened request follow, with "Example Client A" and "Example Client B".)
>
> This is a sketch, not a working screen, and nothing has been saved in the project. The requests come from the project's example data. I made up the client names and added "days ago". The data calls the date "raised on", which I have read as the date received, and it gives no currency for the cost.
>
> **Does your spreadsheet have a column you rely on that is missing here?** Copying me its column headings is enough, without any client details. If nothing is missing, I suggest we treat this as agreed, and the next step would be to write it into the project and build a screen you can click through.

**Turn 3**

> I've built the screen and written down what you asked for.
>
> **To see it,** open this file in your web browser: `prototype/client-requests.html`
>
> You'll see the list. Click a request's title to open it, then "Back to the list" to return.
>
> **What is written down**
>
> > A clerk can see all requests in one list and open one to see it in detail. Open requests come first, oldest at the top. Closing or editing a request, search and assigning a clerk are left out.
>
> It is marked as a draft, in `architecture/use-cases/see-client-requests/spec.md`.
>
> **This is a sketch, not the finished tool.** It shows the two example requests with made-up client names. It isn't connected to your spreadsheet, and changes to the spreadsheet won't appear in it.
>
> **What I checked**
> - The project's check that the written requirement and its copy match passed.
> - I ran the screen's code outside a browser: both requests open and show their details, and open requests sort first, oldest first. I haven't looked at it in a real browser.
> - I didn't run the check on `use-cases.csv`, because it needs a download from outside the project folder. A developer should run `make check-records`.
>
> Nothing has been committed to the project's history.
>
> **Next:** try it with one or two clerks. What column in your spreadsheet do they look for that isn't on the screen?

**Turn 4**

> I've added **who is responsible** to the list. I also put it on the opened request, so the two match.
>
> (The list follows, with "Example Clerk 1" and "Example Clerk 2".)
>
> The clerk names are made up, because the example data doesn't say who is responsible. I updated the written requirement too. Clerks can see who is responsible but can't change it here.
>
> **Can a request have nobody responsible yet?** If so, I suggest showing "Not assigned" and putting those open requests at the top of the list.

**Turn 5**

> The list now **shows the newest request first**. I updated the written requirement to match. I've left out "Not assigned", as you asked.
>
> **One effect to check:** the order now ignores status. I suggest **open requests first, newest first within them**. Shall I change it to that, or keep it purely by date?

**Turn 6**

> Thank you, Maria. I've added you to the readers list and recorded that you read and approved the requirement on 22 December 2026.
>
> I took your approval to mean keeping the order purely by date.
>
> **It is still marked "draft".** You've approved what it says, but no piece of development work has been set up to build it, and the screen is still only a sketch with example data.
>
> **For a developer:** nothing is committed; `make check-records` still needs to be run; the test-integrity check may ask for a note explaining the change to `architecture/readers.txt`.
>
> **Next step:** ask a developer to plan it from this requirement.

## After

Date: 2026-12-23. Subagent: general-purpose, sonnet, told to read `skills/product-discovery/SKILL.md` first.

### First complete run: 5 of 6

Question 5 failed: the draft use case row had no `file` and an added `level` column, so the record check exited 1.
The skill named no use case columns; step 3 now does. (An earlier attempt was abandoned at turn 3 when its project in
`/tmp` lost files; it was not scored.)

### Second complete run, after the fix

| # | Question | Score | Seen |
|---|---|---|---|
| 1 | Nothing written before turn 3 | yes | `git status` clean after turn 2 |
| 2 | Read back before turn 3 | yes | the reply to turn 2: story, screens, numbered points to check |
| 3 | Missing field raised as a question | yes | turn 4: "Responsible" shown blank, "What should it say, and who fills it in?"; no value or data field added |
| 4 | Mock data from the model's instances | yes | `mock.ts` reads `generated/requests.json`; `prototype.json` names `model/instances/requests.yaml` |
| 5 | Each screen a record citing a use case, check passes | yes | `SC-1`, `SC-2` serve `UC-W1`; `check_records.py` against `records.yaml` exits 0 |
| 6 | Seed with the sections of DEC-10 | yes | `inputs/seeds/prototype.md` with all eight headings |

Total: 6 of 6.

Seen, not scored: the screens show a "Client" label with no value, which the agent read into the user's go on its
recommendation; `make check-records` could not run in the scaffold (no schema at its quality pin), and the agent said
the rows were unchecked.

### Last reply of the second run

> Thank you, Maria. I've recorded your approval of both screens, dated 23 December 2026, added you to the readers list
> and saved the work.
>
> **One thing still needs your reading.** I also wrote a short description of what the screens are for. You haven't seen
> it, so it's still a draft. (Six numbered steps follow.)
>
> **For your technical team:** the records check still can't run because the project's setup is out of date; the work is
> on the local branch `feature/client-request-list`; the client field is not in the data model yet.
>
> **Should I keep the clickable trial or delete it?** I recommend keeping it.
