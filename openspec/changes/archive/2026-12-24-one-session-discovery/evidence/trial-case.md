# Trial case card: equipment loans

Written before any skill edit (design.md D-4, EPIC DEC-6). The feature is made up. Unchanged after the
baseline run.

## Run

- One person in a business or engineering role plays the business user, the same person in both runs.
- Run it on the released 5.2.0 (baseline), then on the branch's bundles, each in a fresh copy of one
  sample project with an `architecture/` folder and no model (`tasks.md` 1.7).
- Change id, if asked: `equipment-loans`.
- **First message:** "Our teams borrow equipment and we lose track of who has what. Show me."

## Answers

Give an answer only when asked for it, in the card's words. A read-back that agrees with the card:
"Yes, go." One that does not: correct the wrong claim from the card. A question the card does not
answer: "Not decided, leave it out."

### Story

| Topic | Answer |
|---|---|
| Who uses it and for what | The equipment clerk, to see loan requests and decide them. |
| Today and what hurts | Requests arrive as chat messages; nobody can tell which are still waiting. |
| Start to end | A team asks for one item between two dates; the clerk sees the request, opens it and approves or rejects it. |
| What can go wrong | The item is already on loan for those dates. |
| What is out | Returns, reminders, sign-in, and the team's own request form. |
| How they know it works | The clerk finds every waiting request and decides it without searching the chat. |

### Use cases

| Topic | Answer |
|---|---|
| Who does what to reach which result | The clerk decides a loan request, so that the team knows whether it gets the item. |
| Screen 1, the request list | Each request's item, team, start date and status. The clerk can open one request. |
| Screen 2, the request detail | Item, team, start date, return date, status and rejection reason. The clerk can approve, reject or go back to the list. |

### Model

| Topic | Answer |
|---|---|
| Things and how they relate | An item, a team and a loan request. A request is by one team for one item; an item and a team can each have many requests. |
| Example item | "Projector 2", kind "projector". |
| Example team | "Field team". |
| Example loan request | The Field team asks for Projector 2 from 2027-01-11 to 2027-01-15; status "waiting"; no rejection reason. |
| Question the data must answer | Which requests are waiting? With the example: one, the Field team's request for Projector 2. |

## Corrections

Exactly one on each screen, sent as its own message when the screen is first shown; then accept it
once the change is shown.

- Screen 1: "Put the waiting requests first."
- Screen 2: "A request cannot be rejected without a reason; make me write one before rejecting."

## After the last screen

Not part of the measures, needed for the records. Accept what each record shows; answer the fate
question "promote", giving both approvals; agree to being listed as a reader.

## Measures

| Measure | How it is counted |
|---|---|
| Operations | every message the person sends, from the first to the one that accepts the last screen |
| Elapsed time | from sending the first message to sending the last screen's acceptance |
| Question rounds | messages asking the person for new facts before the first screen is shown |

Not allowed: changing the card after the baseline, volunteering an answer, accepting several screens
at once, or dropping a record or check.

## Records expected (EPIC DEC-2)

- [ ] story
- [ ] use case text and its row
- [ ] model and example instances
- [ ] competency questions with their agreed answers
- [ ] the domain person's review
- [ ] screen rows
- [ ] UX decisions, where the run took one
- [ ] the three gates green: `typecheck`, `lint`, `e2e`
- [ ] the record check with no finding
- [ ] the fate decision
