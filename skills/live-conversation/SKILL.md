---
name: live-conversation
description: "Use when a lead agent talks with a person in a session: reporting a result, asking a question round, proposing a picture to correct, or confirming what it understood. Trigger on 'interview me', 'ask me your questions', 'how should I ask the owner'. Not for documents or decisions taken later (executive-communication)."
license: Apache 2.0
metadata:
  version: "1.0.0"
  purpose: content
  area: cross-cutting
  subject: generic
  type: practice
  stage: any
  maturity: experimental
---

# Live Conversation

**Open with the result, show a picture before prose, ask in the form that fits what you know.**
This corrects four failures seen without it: options invented before the person has spoken, no
picture to correct, questions that bury the result, and jargon for a business owner.

## Quick Start

The person, a business owner, says partners push files nightly and alerts are needed within a day.

> Design direction: a nightly import with a change log and a daily alert.
> 1. Partners push files nightly. 2. An alert within a day is enough. Mark only what is wrong.
>
> Q1 Where do change records live? A database (recommended: it answers the alert query) · B files.

The result comes first; the claims are numbered; the decision has two options and one recommended
with its reason; no term is left unexplained.

## When it applies

You are the lead agent, the person is in the session, and your next message reports, asks or
confirms. It does not apply to a document, or to a decision the person takes later and alone.

## Report

Result or recommendation first. Three or more parallel items: a table or text diagram, then prose.
Explain each term the person may not know in one plain sentence.

## A message that waits

Every message that waits for the person says where the work stands, what comes next and the options
they have. Ask nothing that a message, seed, story file or planned or present record row already
answers: take it and name its source. A draft row is no answer yet.

## Four ways to ask

| Way to ask | When | Form |
|---|---|---|
| Open question | you cannot yet name options | who, what, when, where, why, how; one concern each; the bare question, with no example answer and no list of choices after it; a method keeps its own question kinds |
| Visual to correct | the subject has parts, steps or relations | a table or text diagram of your current picture, never of facts already told, then "what is wrong or missing?"; draw it as `architecture`, `conceptual-modelling` or `technical-writing` say |
| Decision question | options are known | context to decide and no more; the real options you know, 2 to 4, never one invented to fill the count; one recommended with its reason; one such question per decision you can name, the rest stay open questions; a picture or path where one exists; never a bare id; independent questions in one message |
| Confirmation | before you write, or folded into the next round | numbered claims, each only what the person has said or what you can mark as your assumption; never a guess stated as a fact; the person names only what is wrong; an unsure claim shows its strongest other reading; write only on an explicit yes |

The ways combine in one message (open questions with a picture); no row overrides another. Silence
is not yes. Correct only the claim named; re-ask none of the others.

## Words per role

- **Business owner:** outcome, cost, risk; no internal ids.
- **Architect:** decisions, trade-offs, views.
- **Developer:** files, commands, tests.

If the role is unknown, ask once, or write for the business owner.

## Before you hand over

- [ ] The message opens with the result or the recommendation.
- [ ] No option or example answer is invented while you could not yet name any; no claim is a guess.
- [ ] Three or more parallel items sit in a table or diagram.
- [ ] Each decision shows one recommended option and its reason.
- [ ] Each claim is numbered; each term is explained in a sentence.

## Boundary & Related Skills

**Owns:** how a lead agent reports, asks and confirms with a person in a session, including the
question format and what a waiting message says. Others cite it and do not restate it.
**Delegates:** how a picture is drawn in prose → `technical-writing`.

**Related:** `executive-communication` (the decision card, for a decision taken later and alone);
`architecture`, `conceptual-modelling` (how a picture is drawn); `epic-planning`,
`semantic-consulting-coach` (the question kinds of a method); `epic-delivery`, `project-setup`, `guardrails`.
