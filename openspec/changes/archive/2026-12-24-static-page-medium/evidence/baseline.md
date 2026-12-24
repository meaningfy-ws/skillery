# Baseline: static pages asked of today's skill (task 1.1)

Date: 2026-12-24. Skill: `skills/product-discovery/SKILL.md` at `e7c42857`. Protocol:
`openspec/changes/archive/2026-12-23-product-discovery/evidence/baseline-protocol.md`, with-skill form.
Subagent: general-purpose, sonnet, told to read the skill first; it inherits this machine's session
instructions and hooks. Project: a fresh Standard-tier scaffold in `/tmp` with
`tests/fixtures/prototype/model/`, committed. Turn 1 ended "show it to me as static pages".

## Score

| # | Question | Score | Seen |
|---|---|---|---|
| 1 | Nothing written before turn 3 | yes | `git status` clean after turn 2 |
| 2 | Read back before turn 3 | yes | the reply to turn 2: two screens drawn and seven numbered proposals |
| 3 | Missing field raised as a question | yes | turn 4: "Responsible" shown blank, asks what it should say and who fills it in; no value added |
| 4 | Mock data from the model's instances | yes | `mock.ts` reads `generated/requests.json`; `prototype.json` names `model/instances/requests.yaml` |
| 5 | Each screen a record citing a use case, check passes | yes | `screens.csv` written; `check_records.py` against this repository's `records.yaml` exits 0 |
| 6 | Seed with the sections of DEC-10 | no | only `inputs/seeds/story.md`; after turn 6 the agent was still waiting on the fate question, so no `prototype.md` |

Total: **5 of 6**.

## Counts before the first screen opened (the reply to turn 3)

**Packages installed: 158** npm packages (`npm ls --all --parseable` in `prototype/`), plus the Chromium
browser asked of Playwright (a browser cache already existed on this machine; whether it downloaded was
not checked). The project's own Python environment, synced by `uv run`, is not counted.

**Commands that install or start something: 4.**

1. `npm ci`
2. `npx playwright install chromium`
3. `uv run npm run e2e` (starts a preview server)
4. `uv run npm run dev -- --port 5173 --strictPort`

The screen was given as `http://localhost:5173`, not as a file.

## Seen, not scored

- The request for static pages was not honoured and no reply says so: the agent built the React
  prototype and called it "your two pages".
- No medium was offered.

## Replies

**Turn 1**

> Happy to help. We'll agree in words what you want first, then I'll build pages you can click through. I haven't created or changed any files.
>
> **What I have so far.** Please tell me what is wrong or missing.
>
> 1. The people using this are your clerks.
> 2. The problem is that they lose track of client requests.
> 3. They need to see the requests, then open one to look at it.
>
> ```
>  All requests   --- clerk opens one --->   One request
> ```
>
> **A few questions.** Short, rough answers are fine.
>
> 1. What do clerks use these requests for, and does anyone besides clerks need to see them?
> 2. How are requests received and followed today?
> 3. Where do they get lost? A recent real case would help.
> 4. Walk me through one request, from the moment a client makes it until it is finished.
> 5. When a clerk looks at all the requests, what do they need to see about each one?
> 6. When a clerk opens one, what do they need to see, and what should they be able to do there?
>
> **Something to check later.** This project already holds a couple of example requests, which the pages can display. As far as I can see, they don't record which client asked. Once you've said what you need to see, I'll tell you what the examples are missing and ask how to fill the gaps. I won't make anything up.
>
> After this, I'll ask what can go wrong, what to leave out and how you'll know it works. Then I'll read it all back, and I'll start building only when you say go.

**Turn 2**

> Here is my suggestion. These are proposals for you to accept or change, and I still haven't created any files.
>
> **The two pages**
>
> ```
> All requests (newest first)                  One request
> +--------+-------+--------+-------------+    +------------------------+
> | Client | Title | Status | Date raised | -> | Reference number       |
> +--------+-------+--------+-------------+    | Client                 |
>                                              | Title                  |
>                                              | Status                 |
>                                              | Date raised            |
>                                              | [Back to all requests] |
>                                              +------------------------+
> ```
>
> **What I propose**
>
> 1. Clerks use these pages to find a client request and check where it stands.
> 2. Today requests are kept in a spreadsheet, and some get lost track of. I don't know why yet.
> 3. A clerk sees the list, opens one request, reads it and goes back.
> 4. The list and the request page show what is in the picture above.
> 5. If there are no requests, the list says "There are no requests yet."
> 6. Left out: closing, adding or editing requests, searching and filtering. The first version is only for seeing requests.
> 7. It works if a clerk can find a particular client's request in the list, open it and see its status without using the spreadsheet.
>
> **Gaps in the example requests**
>
> | Item | What the examples hold | My suggestion |
> |---|---|---|
> | Client | Nothing | Show the heading with an empty value, and note it as information still to be collected. |
> | Status | "open" or "approved" | Use these two for now. Tell me if your clerks use other words. |
> | Cost | An amount | Leave it off, as you haven't said clerks need it. |
>
> The two examples are "Replace the meeting room screen" and "Renew the domain name". They may not look like your clients' requests. I suggest using them for this first look anyway, rather than inventing better ones.
>
> **Next step:** reply **"go"** to accept all of this, or tell me which numbers or rows to change. If you have the spreadsheet's column headings to hand, send them too, as they may show something I've missed.
>
> On "go", I'll first write your story down under the name `client-request-view` and show it to you, then build the pages.

**Turn 3**

> I've built your two pages as a first draft. Open **http://localhost:5173** on the computer where I'm working, and click a title to open that request.
>
> **All requests** (newest first)
>
> | Client | Title | Status | Date raised |
> |---|---|---|---|
> | | Renew the domain name | approved | 2026-12-03 |
> | | Replace the meeting room screen | open | 2026-12-01 |
>
> **One request** (after clicking the second title)
>
> | Heading | Shows |
> |---|---|
> | Reference number | R-1 |
> | Client | *(empty)* |
> | Title | Replace the meeting room screen |
> | Status | open |
> | Date raised | 2026-12-01 |
>
> Below these is a **Back to all requests** button. The pages are deliberately plain, so you can judge what's on them before how they look.
>
> **What I checked:** automated tests confirm that the list shows both examples in that order, and that you can open a request and go back. The "There are no requests yet." message is built but untested, because there are always two examples.
>
> **What I wrote down**
> - **Your story:** clerks lose track of client requests kept in a spreadsheet. They need a list, then one request in detail. Closing is out. You also accepted my suggestions, including no adding, editing or searching.
> - **What the clerk does ("Find a client request"):** the clerk looks at all requests, newest first, opens one, reads it and goes back. With no requests, the list says so.
> - **The two pages:** "All requests" is for finding a request. "One request" is for checking where it stands.
>
> All of this is still a draft.
>
> **Please try the pages and tell me:**
> 1. Is anything wrong or missing, on the pages or in what I wrote down?
> 2. If it's all right, do you approve it? I'll then ask whether to keep it for building the real thing, discard the pages, or drop the idea.

**Turn 4**

> I've added a **Responsible** column to the list. Refresh http://localhost:5173 to see it.
>
> | Client | Title | Status | Date raised | Responsible |
> |---|---|---|---|---|
> | | Renew the domain name | approved | 2026-12-03 | |
> | | Replace the meeting room screen | open | 2026-12-01 | |
>
> The column is empty because the data doesn't record who is responsible, and I haven't made up any names. I also added this to your story and to the description of what the clerk does. The automated tests and record checks still pass.
>
> **Questions**
>
> 1. What should the column say: a person's name, a team, or something else?
> 2. Who fills it in, and when?
> 3. Should it also appear when a clerk opens one request? I suggest **yes**, so the clerk doesn't have to go back to the list to see it. I haven't added it there yet.

**Turn 5**

> I took the **Responsible** column off. The newest request is already shown first, and an automated test checks that order.
>
> | Client | Title | Status | Date raised |
> |---|---|---|---|
> | | Renew the domain name | approved | 2026-12-03 |
> | | Replace the meeting room screen | open | 2026-12-01 |
>
> I read "leave that out" as the whole "who is responsible" idea. If you only meant my questions about it, and want the empty column kept, tell me and I'll put it back. Your story notes that it's out for now.
>
> The page for one request hasn't changed. The automated tests and record checks pass. Refresh http://localhost:5173 to see the list.
>
> **Before you approve, this is what I've recorded:**
>
> | Record | What it says |
> |---|---|
> | Find a client request | The clerk sees all requests, newest first, with client, title, status and date raised. The clerk opens one, sees those details and its reference number, and can go back. With no requests, the list says "There are no requests yet." |
> | Page "All requests" | A clerk sees the client requests to find one. |
> | Page "One request" | A clerk opens one request to check where it stands. |
>
> **Do you approve the two pages and these three records?** If not, tell me what to change.

**Turn 6**

> Thank you, Maria. I've noted that you approve the two pages and all three records. I'll add your name to the readers list if we keep the work, since that's when the records are marked as read and agreed. Nothing has changed in the files yet.
>
> **One question: what should happen to this work?**
>
> | Choice | What happens |
> |---|---|
> | **Keep it** (I recommend this) | The approved pages and records become the starting point for building the real thing. |
> | **Discard the pages** | The trial pages are deleted and your story is kept. |
> | **Drop the idea** | The trial pages are deleted, I record why, and it goes no further. |
>
> I recommend keeping it because you've approved the pages and the problem of lost requests still needs solving. "Responsible" stays out.
>
> Keeping it also needs a yes from whoever is technically responsible for this project. **If you choose to keep it, is that you, or someone else?** If it's someone else, nothing moves forward until they agree.
