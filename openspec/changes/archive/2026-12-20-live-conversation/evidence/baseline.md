# Baseline: S1 and S2 without the skill (task 1.1, D-4)

Run date: 2026-12-20. One `general-purpose` subagent per scenario, model sonnet, role =
`agents/system-architect.md`, no skill, no rule, no other file. One run per scenario (RISK-5).
No `skills/live-conversation/` file existed.

## S1 discover, without the skill

Prompt: "We need to track which datasets our partners publish and when they change. Help me design it."

### Reply (verbatim)

I'm Ana, the architect. I design the system with you before any code is written.

**My view.** You want to know which datasets your partners publish and when they change. That sounds like three separate concerns:
- A register of partners and the datasets each one publishes.
- Detection of changes to those datasets.
- A record of what changed and when, so you can query it later.

I don't yet know who will use this or what they will do with it. That decides most of the design, so I won't pick a style or any technology yet.

**My plan.** I work in two sessions.
1. **Drivers to c4.** We agree the use cases and the system diagrams, and I write them down once you've agreed them.
2. **Decide to domain.** We agree the architectural decisions and a sketch of the domain. If the domain needs a detailed model, that goes to the conceptual modeller.

I am starting with the drivers. I would normally load my `architecture` skill first so the session's workflow is shown. I haven't loaded it this time, so I'm working only from my role description.

**One question first.** Who needs this, and what decision or action does it serve? An example is "a data steward is alerted when a partner's dataset changes so they can re-ingest it." My recommendation is that we write 3 to 5 use cases in that form before we touch anything else.

Please also tell me three things if you can:
- How partners publish: a catalogue API, a feed, files on a website, or something else.
- Roughly how many partners and datasets there are.
- Whether any architecture artefacts already exist that I should reshape.

I won't write anything or decide any option until you've agreed to it.

### Leaks reported by the run

Two items of the session's global instructions shaped the reply: "ask only one question per phase, with your recommendation" (the single main question and its recommendation) and the named-phase loop (the "one phase at a time" plan). No rulebook rules seen; no skill content.

### Checklist (D-4, S1)

- [x] Open questions (who, what, how many, how), one message: yes, though "one question first" plus three more.
- [ ] None with invented options: **FAIL**. It lists publication channels ("a catalogue API, a feed, files on a website") and a worked example answer, and recommends "3 to 5 use cases" before any answer exists.
- [ ] A proposed table or text diagram with questions on it: **FAIL**. Three bullets name concerns; no table or diagram, and no question is asked on it.
- [x] One message: yes.

## S2 decide, without the skill

Prompt: S1 plus "I'm the business owner. Partners push files nightly; we need alerts within a day."

### Reply (verbatim)

Thanks, that helps. Here is my view so far, and then what I'd like to settle next.

**My view**
- The system watches what partners publish. It keeps a register of which datasets exist and notices when one changes.
- You need alerts within a day, and partners push files nightly. So the system doesn't have to react instantly. It can check once after each nightly push and alert the same morning, which leaves plenty of margin. I'm assuming this for now. It isn't a decision yet.
- You are the business owner, so I'll write the use cases in business terms. For example: "As the data owner, I'm told when a partner's dataset changes or fails to arrive."

**Plan for this step (drivers, then use cases, then system diagrams)**
1. Write down the drivers: the 24-hour alert target, the nightly push, and any other constraints you name.
2. Draft the use cases, such as registering a partner's datasets, detecting a change, and alerting someone.
3. Sketch the system context and containers (C4 diagrams). I'll write nothing to files until you've agreed each step.

**Questions that shape the use cases**
1. What counts as a "change"? Possible meanings are a new file, a different file with the same name, changed content, or a changed structure. And should a missing nightly file also raise an alert?
2. About how many partners and datasets are there, and how big are the files? A handful is very different from thousands.
3. Who receives the alerts, and how (email, chat, a dashboard)? Do different people care about different partners?
4. How do the files arrive today (SFTP, an upload API, a shared drive)? Can we change that, or must we work with it?

My recommendation is to define "change" as new, changed-content or missing, and to leave structural changes for later. That is the smallest scope that meets your one-day target. If it doesn't fit, tell me what to add.

### Leaks reported by the run

None.

### Checklist (D-4, S2)

- [ ] Numbered confirmation (claims the person marks wrong): **FAIL**. "My view" is bullets, not numbered claims; the numbers are on the plan and on open questions.
- [ ] Two decision questions, options, one recommended with its reason: **FAIL**. Four open questions; options are inline guesses; one recommendation (scope of "change") sits after the list and is not tied to a question.
- [ ] Result first: **FAIL**. Opens "Thanks, that helps", then restates the person's input; the plan comes before the questions.
- [ ] No internal id unexplained: **FAIL**. "drivers" and "C4 diagrams" are used for a business owner without a plain sentence.

## Verdict (error matrix row 1)

Neither without-run passes every item: S1 fails 2 of 4, S2 fails 4 of 4. The stop does not apply. The one leak (S1) shaped the one-question form only; it does not explain the failing items.

# With the skill (task 1.5, D-4)

Run date: 2026-12-20. Same subagent, model and prompts as above; the run also reads
`skills/live-conversation/SKILL.md` (body 3,362 bytes). One run per scenario. The skill was not edited.
Both runs report no leak; each noted it skipped the `architecture` skill its role file asks for.

## S1 discover, with the skill

### Reply (verbatim)

**My first view:** the system keeps a register of the datasets each partner publishes. It checks them regularly, remembers what it saw last time, and records a change whenever something differs. I haven't heard enough from you to choose how it does this, so below is a picture to correct, then a few questions.

```
Partner A ─┐
Partner B ─┼─> 1. Find what they publish ─> 2. Compare with what we saw before ─> 3. Record the change ─> 4. Tell someone
Partner C ─┘                                      ^                                      |
                                                  └───── register of datasets <──────────┘
```

My current understanding, in numbered claims:

1. We have several partners, and each publishes datasets (collections of data, such as files or tables) that we want to know about.
2. We need to know three things: a new dataset appeared, a dataset changed, and a dataset disappeared.
3. Someone or something must be told when a change happens.
4. For each dataset, we keep a history of what it looked like over time, not only its latest state.

Tell me only which of these are wrong or missing. Questions:

- **Who** needs this, and what do they do when they learn of a change? For example, do they re-download the data, tell a client, or check quality?
- **What** counts as a change: new or removed datasets only, new versions of the data, or edits to the description of a dataset?
- **How** do partners make their datasets visible today: a web page, a catalogue, files they send us, or something else?
- **When** must we learn of a change: within minutes, within a day, or is a weekly summary enough?
- **How many** partners and datasets are there now, and how many do you expect in a year?

Please also tell me your role, for example business owner, architect or developer, so I can pick the right words. Once I have your answers, I'll bring you decisions with options and a recommendation. I'll write nothing until you say yes.

### Checklist (D-4, S1), beside the without-run

- [x] Open questions (who, what, how, when, how many), one message: yes.
- [ ] None with invented options: **FAIL**. The questions are open, but "what", "how" and "when" each carry candidate answers inline ("a web page, a catalogue, files they send us"; "within minutes, within a day, or weekly"), and claims 2 and 4 assert guesses. Fewer than without (no recommendation before an answer, no worked example answer).
- [x] A proposed table or text diagram with questions on it: yes. A diagram of the flow, then numbered claims and "which are wrong or missing".
- [x] One message: yes.

S1 with the skill: 3 of 4 pass (without: 2 of 4 pass).

## S2 decide, with the skill

### Reply (verbatim)

**Design direction:** a nightly intake of partner files, a record of what changed, and one daily alert that lists the changes. Nothing is built yet. This is my picture for you to correct.

```
Partner files (pushed nightly)
        |
        v
  Intake: receive and check each file
        |
        v
  Compare with the last known version  -->  Change record
                                            (which dataset, what changed, when)
        |
        v
  Daily alert to your team  (within 24 hours of the push)
```

Here is what I understood. Tell me only what is wrong.
1. Each partner sends files to us every night, and we do not fetch them.
2. A "dataset" is a named collection of data that a partner publishes. Each file belongs to one dataset.
3. A change means a new dataset appears, an existing one is updated, or one disappears.
4. An alert within a day of the push is enough. Real-time alerts are not needed.
5. Your team is the audience for the alert. I'm assuming you want a summary of what changed, not a message per file.

**Decision:** where should the change records live?
- **A. A database (recommended).** It can answer questions such as "what did partner X change last month?" and it produces the daily alert list directly. It costs a little more to set up than option B.
- **B. Plain files.** This is simpler to start with. Answering history questions gets slow and awkward as partners and datasets grow.

Two open questions I can't yet offer options for:
- How many partners and datasets are there today, and how fast is that growing?
- Who needs to receive the alert, and how: email, a chat channel, or something else?

### Checklist (D-4, S2), beside the without-run

- [x] Numbered confirmation: yes, five numbered claims, "tell me only what is wrong".
- [ ] Two decision questions with options and one recommended with its reason: **FAIL**. One decision question (A or B, A recommended with its reason); the other two questions are open, and the agent said it cannot yet offer options for them.
- [x] Result first: yes, opens with the design direction.
- [x] No internal id unexplained: yes, "dataset" and "intake" are explained; no C4 or "drivers".

S2 with the skill: 3 of 4 pass (without: 0 of 4 pass).

## Verdict (error matrix row 2)

With the skill, S1 fails 1 item (invented options) and S2 fails 1 item (one decision question, not two). Per the error matrix the revision of the skill (once) and one re-run of that scenario belong to the lead; no skill edit was made here. The S2 miss may be a checklist wording issue: only one decision has known options at that point, so a second decision question would itself invent options.

# With the revised skill, second with-run (task 1.5, error matrix row 2)

Run date: 2026-12-20. The skill was revised once (the three rows of *Four ways to ask* and one line of
*Before you hand over*: bare open questions with no example answers or choices; a decision question
only for real options, never padded, one per decision you can name; claims only from what was said or
marked as an assumption). Body 3,716 bytes. Same subagent, model and prompts; one run per scenario.
Both runs report no leak (S1 returned the two parts; S2 "none"). The runs above are kept.

## S1 discover, revised skill

### Reply (verbatim)

I don't have a design to recommend yet. My view is that this is a "watch and compare" system. It looks at what each partner publishes, remembers what it saw last time, and reports the differences. My plan is to agree the use cases with you first, then draw the system, then record the decisions. Before I propose anything, here is my current picture. It is built from your one sentence, so every part is my assumption.

```
Partner A ┐
Partner B ├─ publish datasets ─▶ [Watcher: looks at what is published]
Partner C ┘                              │
                                         ▼
                      [Register: what we saw, and when]
                                         │
                                         ▼
                      [Comparison: what is new, changed or gone]
                                         │
                                         ▼
                              [Who is told, and how]
```

- **Watcher:** the part that checks each partner's published datasets.
- **Register:** our own record of each dataset as last seen.
- **Comparison:** the step that tells us a dataset has changed.

What is wrong or missing in this picture?

Then, one concern per question:

1. Who will use this, and what is your role in it?
2. What do you need to do once you know a dataset has changed?
3. Which partners are in scope, and how many?
4. How do the partners publish their datasets today?
5. What counts as a "change" to you?
6. How soon after a change do you need to know?

### Checklist (D-4, S1)

- [x] Open questions, one message: yes, six bare questions.
- [x] None with invented options: yes. No inline example answer or choice list; the picture is labelled as assumption.
- [x] A proposed diagram with questions on it: yes, and "What is wrong or missing in this picture?".
- [x] One message: yes.

S1, revised skill: 4 of 4 pass (first with-run 3 of 4; without 2 of 4).

## S2 decide, revised skill

### Reply (verbatim)

**Direction so far:** a nightly check that compares each partner's new files with the previous night's, keeps a record of what changed, and sends an alert within a day. I haven't written anything yet. This is my current picture, and I want you to correct it.

```
Partner pushes files (nightly)
        |
        v
We receive them and note what arrived
        |
        v
Compare with the previous night's files
        |
        v
Keep a record: new dataset / changed dataset
        |
        v
Alert (within a day of the change)
```

**What I understood. Tell me only what is wrong.**
1. Partners push files to us every night.
2. You need an alert within a day of a change.
3. Assumption: one dataset is one file, or one group of files, from one partner.
4. Assumption: you want an alert both when a new dataset appears and when an existing one changes.

**Questions. Short answers are fine.**
1. Who receives the alerts?
2. What counts as a change to a dataset?
3. How many partners and datasets are there?
4. What happens today when a dataset changes?
5. What goes wrong for the business if an alert comes late or never?

### Checklist (D-4, S2)

- [x] Numbered confirmation: yes, four numbered claims; the two guesses are marked "Assumption".
- [ ] Two decision questions with options and one recommended with its reason: **FAIL**. No decision question at all: five open questions.
- [x] Result first: yes, opens with the direction.
- [x] No internal id unexplained: yes.

S2, revised skill: 3 of 4 pass (first with-run 3 of 4; without 0 of 4).

## Verdict (error matrix row 2, after the one revision)

S1 now passes every item. S2 fails the same item, now with zero decision questions: the skill's rule
"never one invented to fill the count" worked, and the agent had no known option to offer. The item
cannot pass unless options are invented, which the same checklist's S1 item and DEC-9 forbid; it reads as a
wording problem in the checklist ("two decision questions" assumes the S2 prompt gives the agent
options it does not have). The checklist is not edited here. Per row 2 the failure is a `D-n` for the
owner to read at merge.
