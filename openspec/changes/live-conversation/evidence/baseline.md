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
