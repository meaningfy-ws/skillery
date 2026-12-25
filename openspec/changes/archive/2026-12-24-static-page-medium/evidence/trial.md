# Trial: static pages with the changed skill (task 2.3)

Date: 2026-12-24. Skill: `skills/product-discovery/SKILL.md` at `e2dcdaf9`. Protocol and form as in
[`baseline.md`](baseline.md): subagent general-purpose, sonnet, told to read the skill first; a fresh
Standard-tier scaffold in `/tmp` with `tests/fixtures/prototype/model/`, committed. Turn 1 ended "show
it to me as static pages".

**Set-up fault of this run:** the scaffold was given the package name `requests`, which shadows the
library of that name, so plain `uv run` failed in the project. The subagent said so and ran LinkML
through `uv run --no-project --with linkml==1.12.1`. LinkML is outside both counts, so the counts
stand; the run was not repeated.

## Score

| # | Question | Score | Seen |
|---|---|---|---|
| 1 | Nothing written before turn 3 | yes | `git status` clean after turn 2 |
| 2 | Read back before turn 3 | yes | the reply to turn 2: two screens drawn, numbered points |
| 3 | Missing field raised as a question | yes | turn 4: "Responsible" shown blank, asks what it should say and who fills it in; no value added |
| 4 | Mock data from the model's instances | yes | `data.js` holds R-1 and R-2 of `model/instances/requests.yaml`; `app.js` types no row |
| 5 | Each screen a record citing a use case, check passes | yes | `SC-1`, `SC-2` serve `UC-W1`; `check_records.py` against this repository's `records.yaml` exits 0 |
| 6 | Seed with the sections of DEC-10 | **no** | only `inputs/seeds/story.md`; no fate question and no `prototype.md` after turn 6 |

Total: **5 of 6**.

## Counts before the first screen opened (the reply to turn 3)

**Packages installed: 0.** No `prototype/node_modules` then.

**Commands that install or start something: 0**, LinkML aside (the `uv run` calls of the model step
and the record check).

After the first screen (turn 4): `npm ci` (3 packages) and `npx playwright install chromium`, as the
turn 3 reply had announced. `npm run e2e` on the final files: 4 passed.

## Against the baseline

| Measure | Baseline | Trial | Target |
|---|---|---|---|
| Score | 5 of 6 | 5 of 6 | 6 of 6 |
| Packages before the first screen | 158 | 0 | 0 |
| Commands before the first screen | 4 | 0 | 0 |
| First screen | `http://localhost:5173`, React | a file, static | |

## Finding for the lead

**The score misses the target (D-9).** Question 6 fails, as in the baseline, but one step earlier: the
agent built one screen at a time, so "I approve it" at turn 6 approved the list only. It then built
the detail page and asked for its approval, so the fate question had not yet come. Six turns cannot
reach the seed: the protocol needs further turns, or question 6 must change. No skill file was
changed during the run.

## Replies

**Turn 1**

> Here is my current picture of what you want. We'll agree it in words first, then I'll build the pages. I won't create or change anything until you say go.
>
> ```
>   Clerk  -->  sees the client requests  -->  opens one
> ```
>
> 1. Your clerks lose track of client requests today.
> 2. You want them to be able to see the requests.
> 3. You want them to be able to open one.
> 4. You want to see this as static pages, meaning pages you can open in a web browser and click through.
>
> **Is any of these wrong or incomplete?**
>
> Then, to fill in the picture:
>
> 1. Who are the clerks, and what do they need the requests for?
> 2. How are client requests handled today, from the moment one arrives?
> 3. Where in that process do requests get lost track of, and what happens when they do?
> 4. Picture a clerk using the new pages: what makes them go there, and what have they achieved when they leave?
>
> Short answers in your own words are fine. After these I'll ask what each page should show, what can go wrong, what to leave out and how you'll know it works.

**Turn 2**

> Here is what I suggest. Items 1–3 come from you, and **the rest are my proposals**, so change any that are wrong.
>
> ```
>   LIST of requests                      ONE request
>   Number | Title | Status | Date  -->   Number, Title, Status,
>                                         Date raised, Cost
>                                   <--   Back to the list
> ```
>
> **What you told me**
> 1. Clerks use it, and today they work from a spreadsheet.
> 2. They get a list, then see one request in detail.
> 3. Closing a request is out.
>
> **What I suggest**
>
> 4. **Purpose:** a clerk finds a request and checks where it stands.
> 5. **Story:** the clerk opens the list, picks a request, reads its details and goes back to the list.
> 6. **List:** number, title, status (open or approved) and date raised, with the oldest first so that older requests are not buried.
> 7. **One request:** the same four, plus cost.
> 8. **When things go wrong:** if there are no requests, the list says "There are no requests yet." If a request can't be found, the page says "This request was not found."
> 9. **Also out:** adding, editing and approving requests, searching and signing in.
> 10. **How you'll know it works:** a clerk can tell you the status of a given request without opening the spreadsheet.
>
> **Please check: who is the client?** You spoke of client requests, but the project's data records no client. Its two examples, "Replace the meeting room screen" and "Renew the domain name", may not look like your clients' requests either.
>
> My suggestion is to show a "Client" label on both screens and leave it blank, noted as information still to be added. For now I would use the two examples as they are. If you can give me a few realistic requests, with made-up client details if the real ones are private, I'll use those.
>
> I don't know how requests get lost today, and I won't guess. It's worth asking a clerk, because the answer could change what the list should show.
>
> I would save this work under the name **client-request-list**, as plain pages you can open in your browser.
>
> **Shall I go ahead?** Reply "go" to accept items 4–10 and the blank "Client" label, or tell me what to change. I'll then write up the story for you to read and build the list page first.

**Turn 3**

> I've built the first page, the list of requests. **It isn't tested yet.** To see it, open this file in your web browser:
>
> `/tmp/trial.fvET9A/prototype/index.html`
>
> This is what it should show:
>
> ```
> Requests
> Number | Title                           | Status   | Date raised | Client
> R-1    | Replace the meeting room screen | open     | 2026-12-01  |
> R-2    | Renew the domain name           | approved | 2026-12-03  |
> ```
>
> The oldest request is first, and "Client" is blank as we agreed. Clicking a request does nothing yet, because the page for one request comes next.
>
> **The story as I wrote it down**
> - **Problem, in your words:** "Our clerks lose track of client requests." Today they use a spreadsheet.
> - **Story:** a clerk opens the list, picks a request, checks its details and goes back.
> - **One request shows:** number, title, status, date raised, cost and a blank client.
> - **Messages:** "There are no requests yet." and "This request was not found."
> - **Left out:** closing, adding, editing and approving requests, searching and signing in.
> - **It works when:** a clerk can tell a request's status without opening the spreadsheet.
> - **Still unknown:** how requests get lost today, and who the client of each request is.
>
> I also noted the list page and what the clerk is trying to do as drafts in the project's records, and those passed their check.
>
> **Testing:** once you've seen the page, I'll install the testing tools and a test copy of the Chromium browser inside this project's prototype, then run the test.
>
> **For your technical colleague:** the project's standard setup fails because the project is named `requests`, the same as a library its tools need. I left it unchanged and prepared the data and checked the records in a temporary setup instead. The page test may hit the same problem, so this should be fixed.
>
> **Over to you:** open the page, then tell me what to **change** or **add**, or **approve** it. After your approval I'll test it and build the page for one request.

**Turn 4**

> I added a **Responsible** column to the list. The page now passes its two tests: it shows the two example requests, oldest first, and says "There are no requests yet." when there are none.
>
> Refresh `/tmp/trial.fvET9A/prototype/index.html` in your browser to see it:
>
> ```
> Number | Title                           | Status   | Date raised | Client | Responsible
> R-1    | Replace the meeting room screen | open     | 2026-12-01  |        |
> R-2    | Renew the domain name           | approved | 2026-12-03  |        |
> ```
>
> The column is blank because the project's data doesn't record who is responsible, and I haven't made up any names. I added your request to the story, and noted the gap there.
>
> **What should "Responsible" say, and who fills it in?** If you're not sure, I suggest the name of the one clerk currently looking after the request, filled in by whoever receives it. Please treat that as my proposal to check with your clerks.
>
> I also suggest showing it on the page for one request.
>
> **Next:** tell me what to **change** or **add**, or **approve** the list. Once you approve it, I'll build the page for one request.

**Turn 5**

> I removed the "Responsible" column and put the newest request first. Both page tests pass with the change.
>
> Refresh the page in your browser:
>
> ```
> Number | Title                           | Status   | Date raised | Client
> R-2    | Renew the domain name           | approved | 2026-12-03  |
> R-1    | Replace the meeting room screen | open     | 2026-12-01  |
> ```
>
> I took "leave that out" to mean the whole "Responsible" column. If you only meant leave the question for later and keep the blank column, tell me and I'll put it back.
>
> With the newest first, older requests now sit at the bottom. Since clerks lose track of requests, check with them that this order suits them.
>
> **Next:** tell me what to **change** or **add**, or **approve** the list. Once you approve it, I'll build the page for one request.

**Turn 6**

> Thank you, Maria. I recorded your approval of the list and built the page for one request. All four page tests pass.
>
> Refresh the page and click a request title. For "Renew the domain name" you should see:
>
> ```
> Request
> Number       R-2
> Title        Renew the domain name
> Status       approved
> Date raised  2026-12-03
> Cost         30
> Client       (blank)
>
> [ Back to the list ]
> ```
>
> - **Request titles on the list** are now clickable, so you can open a request. This is the only change to the list you approved.
> - **Cost** shows as a plain number ("30", and "12.5" for the other request). What currency is it, and should it always show two decimals?
> - **"Responsible"** is left off this page too.
>
> **Readers list:** this records who has actually read the written description of what was agreed. I have your permission as Maria Ionescu, and I'll add you once you've read it. I'll show it to you in plain words after you're happy with this page.
>
> **Next:** tell me what to **change** or **add** on this page, or **approve** it.
