> Derives from: EPIC one-session-discovery (`proposal.md`)

## Records touched

Living specs `product-discovery` (delta in `specs/`) and `development-styles` (unchanged).

## Context

- `skills/product-discovery/SKILL.md` (6.7 KB, budget 24 KB): step 1 talks and reads back; step 2
  writes the story and, with no model, builds it with the user; step 3 loops over screens and writes
  missing use cases; step 4 approves and decides.
- `skills/development-style/SKILL.md#rules`, *One owner per phase*: "Follow the skill the phase names."
- Cited, not edited: `skills/live-conversation/SKILL.md#four-ways-to-ask`,
  `skills/conceptual-modelling/SKILL.md#model-validation`, `skills/architecture/SKILL.md#rules`.
- `tests/manual/product-discovery.feature`: run by hand; no CI lane. It only gains
  scenarios (draft: `features/one-session.feature`); no test is moved or rewritten.

## Goals / Non-Goals

**Goals:** DEC-1 to DEC-6. **Non-Goals:** the EPIC's No-gos.

## Decisions

### D-1 One round and one read-back, in step 1
Step 1 first reads the project's model and use cases, then sends one message, in the forms of
`live-conversation`, asking only what they do not answer:

| Group | Topics |
|---|---|
| Story | who uses it and for what; today and what hurts; start to end; what can go wrong; what is out; how they know it works |
| Use cases | who does what to reach which result; what each screen shows and lets them do |
| Model | which things there are and how they relate; one real example of each; which questions the data must answer, with the example's answer |

The read-back has numbered claims: story, use cases, things with definitions and examples (with a
picture of their links), competency questions with answers, screen list, open items, change id. A
correction re-confirms only that claim; only an explicit yes is the go. Because: DEC-1, DEC-4. So:
this replaces the topic list.

### D-2 The go writes every record, the story file first
`inputs/seeds/story.md` gets the whole confirmed read-back (the story in the user's words, the
other claims, who confirmed and when); then use case texts and rows, then model and instances, in
each owner's form. The read-back is the confirmation that `conceptual-modelling`'s elicit and
*Model validation* ask for; who confirmed goes to `evidence/`. Because: DEC-2; a resumed session
reads this file. So: nothing confirmed lives only in the chat.

### D-3 The screen loop
One screen of the confirmed list per turn, as "screen n of m", with what comes next and the options
(correct, accept, stop). Its row is written on acceptance. A new screen asked for joins the list and
m is restated. A correction that proves a recorded claim wrong updates that record in the same turn,
reruns its check and says which. A field no model class carries keeps today's rule. The round, the
read-back, the approval and the fate question carry the same status sentence. On resume the skill
reads the story file and the rows, says what is recorded and goes on. Because: DEC-5.

### D-4 The proof is a manual feature and one measured trial
Skill prose has no unit test here, and a paid scenario run needs a cost approval the EPIC does not
ask for. So: manual scenarios, and a trial case card (`evidence/trial-case.md`) written before any
skill edit, run on 5.2.0 and on the branch by one person in a business or engineering role, the same
for both runs so that the figures compare. It gives both measures: messages and elapsed time. DEC-6.

### D-5 development-style routes to the one session
*One owner per phase* gains: the discovery phases story to screens run as one session led by
`product-discovery`; each phase's owner still gives the form and checks of its record. Because:
DEC-3; without it the existing sentence sends the agent from skill to skill. So: nothing else in
that skill or its `assets/` changes.

## Algorithm / approach

```
read model + use cases -> one round -> read-back -> go -> story file -> use cases -> model
  -> screen 1..m, one per turn -> read-back of records -> fate decision -> seed
```

Example: after one round and one read-back, "Screen 1 of 2: the request list. Next: the detail
screen. Correct it, accept it, or stop."

Safe to repeat: before the go nothing is written, so a lost session repeats the round; after it a
resumed session writes only the records that are missing.

### Anti-patterns
| Don't | Do instead | Why |
|---|---|---|
| Send a second round before the first screen | list the item as open | RISK-1 |
| Fill an open item to keep to one round | ask it at its screen | nothing is invented |
| Skip competency questions or the confirmation to be quicker | put them in round and read-back | RISK-3 |
| Restate the owners' record forms | cite them | one home per fact |

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | Every message of the session that waits for the person says where it stands, what comes next and the options | state | holds: "Screen 2 of 3, next the form; correct, accept or stop"; breaks: "what do you think?" alone | create: none (no stored data); update: none; replace: none; delete: none; bulk or import: none; internal: round, read-back, blocking question, screen, approval, fate question, resume | `product-discovery` SKILL.md | manual scenario "Every pause says where we are", one Examples row per internal path |

The owner's other invariant (git holds the latest platform state) does not apply: no platform here.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| Part of the round unanswered | an asked item has no answer | list it as open; ask at its screen |
| No screen can be listed | empty screen list | ask only that, inside the read-back |
| Reply is "yes, but" | it carries a change | correct that claim, ask for the go on it |
| Confirmed examples fail `linkml-validate` | the model check | fix the agent's own mistake; ask only about a contradiction in the person's values |
| Model imported from another repository | the project's model mode | use it unchanged; missing items go to the seed |
| No `architecture/` folder | it is absent | no rows, as today; use cases stay in the story file |
| Session ends before the go | no story file | run the round again |
| Session ends after the go | story file exists | write what is missing; continue at the first screen with no row |
| Resume with no `architecture/` folder | no rows say which screens were accepted | say so and show them again |

## Risks / Trade-offs

- RISK-1 A long round gets thin answers and rework at the screens. Likelihood medium, impact medium.
  Mitigation: three short groups, open items allowed; the trial counts every operation.
- RISK-2 A long read-back is approved unread. Medium, medium. Mitigation: numbered claims, one
  picture, and the records are read again at approval.
- RISK-3 Concepts confirmed all at once are modelled less carefully. Medium, medium. Mitigation: the
  same checks; a screen correction updates the model. The rest is accepted by the owner.
- RISK-4 One trial case, the person knows it the second time, and elapsed time also varies with the
  agent's own speed. High, low. Accepted by the owner: answers are read from the card and the claim
  covers that case only.
- RISK-5 `low-code-realisation` edits the same files. High, low. Mitigation: the second to land
  rebases and keeps both rules.
- RISK-6 `prototype-first-workflow` and `static-page-medium` also edit
  `skills/product-discovery/SKILL.md` and its manual feature. The summed edits of the three EPICs may
  pass that skill's prose budget; its body (6157 bytes) is already over the lean target (6144). High,
  medium. Mitigation: replace text rather than add, move detail to `references/`, run `make lint` on
  each landing; the later to land rebases.

## Open Questions

None.
