# Life management package specification

Dec 15, 2026 · @Eugeniu Costetchi

## Purpose

The life management package helps the owner plan and run his personal life with the same calm and clarity the strategy package brings to the company: objectives per life dimension, a life roadmap built around the family's calendar, and daily support with reminders, errands, budget and encouragement.

**Shared engine, separate ground.** Planning and retrospectives use the strategy package's engine: the same horizons (week, month, quarter, year), the same look-back-then-plan cycle, and a weekly frame that holds personal and professional priorities side by side, so a client deadline and a school holiday are weighed in one view. Everything else is separate: the life roadmap, the life vault, its bots and their access. Business bots never read the life ground; the life bots read only the business calendar's free and busy times and the weekly frame.

## Life dimensions, objectives and the roadmap

**Dimensions.** The owner's life model has its own dimensions, each able to carry objectives for the year and the quarter, set only by the owner:

| Dimension | Examples of objectives |
| --- | --- |
| Body | Exercise rhythm, sleep, outdoor time |
| Mind | Reading, learning, rest from screens |
| Soul | Reflection, gratitude, time alone |
| Couple | Regular time together, one trip for two |
| Family | Holidays with the children, presence at their activities |
| Home and errands | Chores, repairs, administrative paperwork |
| Finances | Personal budget, savings plan, recurring payments |
| Professional | The bridge to the strategy package: the owner's own work objectives and capacity |

**The life roadmap.** A year view built from fixed dates first, then plans around them:

1. **Fixed dates:** the children's school holidays and term dates, birthdays and anniversaries, public holidays in Luxembourg, the wife's known commitments, recurring family activities.
2. **Anchors:** the year's family holidays and couple time, placed in the school holidays and proposed early enough to book well.
3. **Rhythms:** weekly and monthly routines per dimension (sport, date night, calls with family abroad).
4. **Projects:** personal projects with a goal and an end (a trip, a home improvement, a purchase), each in its own life-vault project.

The quarterly and yearly sessions place the anchors; the weekly session shows the coming two weeks of fixed dates and anchors beside the work frame, so conflicts surface before they happen.

**Balance, not scoring.** The monthly retrospective shows time and attention per dimension as information, not a grade; the owner decides what to rebalance.

## Daily support

| Service | What it does | Channel |
| --- | --- | --- |
| Calendar | Proposes events for anchors, rhythms and errands in free slots; adds them after the owner's yes | Personal calendar |
| Reminders | Reminds of deadlines, birthdays, bookings to make before prices rise, paperwork due dates | Slack direct message or the Orca app |
| Errands and chores | Keeps a list with due dates, groups errands by place and suggests a slot | Life vault to-do list |
| Budget | Tracks the personal budget against plan from figures the owner provides, flags upcoming large payments | Monthly note in the life vault |
| Affirmation | One short morning message tied to the week's personal intention, never generic | Slack direct message, 07:30 on working days |
| Paper and admin | Shares the scanning slots of chaos management for personal paper mail | Calendar slot |

The morning message carries the day's personal fixed dates and at most one personal action, so it stays a nudge, not a second inbox.

## Package composition and gates

| Component | Kind | Job |
| --- | --- | --- |
| Life planner | Lead agent | Runs the personal part of each horizon session (with the shared engine): life objectives, the roadmap's anchors, the dimension balance |
| Life assistant | Lead agent | Daily: morning message, reminders, errands, calendar proposals, budget notes |
| Life critic | Opponent | Checks each plan for overload, for a dimension left out for a whole quarter, and for conflicts between family dates and work commitments |
| `life-model` | Skill (policy + template) | Dimensions, the roadmap's layers, the life vault's note kinds |
| `life-planning` | Skill (practice) | Placing anchors around school holidays, booking lead times, rhythms |

### Life assistant bot

| Field | Value |
| --- | --- |
| Goal | Keep the owner's personal week on track with a light touch |
| Triggers | 07:30 working days (morning message); 18:00 Sunday (week ahead); a due reminder; the owner on demand |
| Operating ground | The life vault; the personal calendar (proposals, then writes after a yes); Slack direct messages |
| Memory ground | The life vault only; its own index, separate from the company's |
| Reads (no write) | The business calendar's free and busy times; the weekly frame |
| Models | Haiku for reminders and the morning message; Sonnet for the week-ahead and planning |
| Decision policy (R1) | Decides alone: reminders, the morning message, errand grouping. Proposes: every calendar event, every booking, every budget change. Never: books, pays, or sends anything to anyone else |
| Done condition | The day's or week's message sent; proposals listed |

### Gates

- **Family and couple.** Anything that involves the owner's wife or children (a trip, an activity, a message, a shared calendar event) is proposed to the owner, never booked or sent on its own.
- **Money.** No payment, booking or subscription is made by an agent; budget figures come from the owner.
- **Health and private matters.** Body and mind objectives are kept as the owner states them; the agents store no diagnoses or medical details and infer none.

## Vaults and access control

Recommendation: three vaults, separated by repository, not by folder. A folder inside one vault (today's `07 Perso/` with `private: true`) relies on every agent obeying a property; a separate repository is enforced by Git permissions, by which deployment indexes it and by which bot holds a key.

| Vault | Holds | Who can read | Index | Bots |
| --- | --- | --- | --- | --- |
| Company memory | What the company shares: notes opted in with `memory: common`, shared files | The team and company bots | Company Cognee dataset | Strategy, chaos management, sales, delivery |
| Work vault (the owner's) | The owner's professional notes, projects, drafts, sessions | The owner and his work bots | The owner's work dataset; opted-in notes flow to the company dataset | Strategy, chaos management, sales |
| Life vault | Personal life: family, couple, home, finances, body and mind | The owner and the life bots only | Its own dataset, on infrastructure the owner controls, never merged | Life planner, life assistant |

**Rules.**

1. **One-way flow.** Life to work: never, except the weekly frame's busy times and personal capacity. Work to company: only notes a person marks `memory: common`.
2. **Separate keys.** Each bot holds a credential for the vaults its specification names and no other; the vault MCP server enforces the scope (vault platform specification, FR-20, FR-21).
3. **No cross-vault wikilinks.** A note refers to another vault by a web link, never by a wikilink that would resolve on a machine holding both.
4. **One deployment each.** Each vault is a tenant of the vault platform with its own deployment, so the life vault can run on the owner's own machine or server.
5. **Migration.** `07 Perso/` moves out of the current vault into the life vault once the vault CLI exists, with its links checked by the linter.

**Systems of record here too.** Dates live in the calendar and reminders in the phone's reminder app; the life vault holds plans, reflections and trip notes, not lists a system can hold.

## Requirements and open questions

### Requirements

- **LM-1 Life model.** Dimensions, objectives, anchors, rhythms and personal projects are note kinds in the life vault's schema.
- **LM-2 Shared engine.** Life objectives join the strategy package's horizon sessions; the weekly frame shows personal fixed dates and anchors beside work priorities.
- **LM-3 Fixed dates first.** School holidays, birthdays, anniversaries and public holidays are loaded before anything is planned; anchors are proposed with booking lead times.
- **LM-4 Proposals, not actions.** Every calendar event, booking and family-related message is proposed and written only after the owner's yes.
- **LM-5 Daily nudges.** One morning message on working days and one week-ahead note on Sunday, each short and tied to the week's intention.
- **LM-6 Balance view.** The monthly retrospective shows attention per dimension as information.
- **LM-7 Separation.** The life vault, its index and its bots are isolated from company and work vaults by repository, credentials and deployment.

### Open questions

- [ ] Where the school calendar comes from (the school's published dates, a shared family calendar) and who keeps it current.
- [ ] Whether the wife has a shared calendar the assistant may read, with her agreement.
- [ ] Where the life vault and its index run (the owner's own machine, a private server) and whether it syncs to the phone.
- [ ] Budget source: figures the owner enters monthly, or an export from the bank.
- [ ] Tone and language of the morning message.
