# Chaos management package specification

Dec 15, 2026 · @Eugeniu Costetchi

## Purpose and principles

The chaos management package turns every incoming interaction (mail, Slack, meetings, events, lunches, calls, paper mail) into one of a few clear outcomes, placed where it belongs, so the owner spends attention only on what needs a decision or a reply. It is a triage package: it classifies and routes, and hands real work to other packages.

1. **One intake, one classification.** Every channel feeds the same pipeline and every item is classified the same way, against the company model and this week's frame from the strategy package.
2. **Nothing lost, nothing buried.** Every item ends in exactly one outcome, including *dismiss*; an opponent reviews what was dismissed or filed as noise.
3. **Draft by default, send by exception.** Replies are drafted for review; only whitelisted reply types are sent automatically, and the whitelist grows only by the owner's decision.
4. **Systems first, prose in the vault.** Tasks and actions go to Jira; people, organisations, deals and campaigns to Odoo; the vault receives only prose (meeting notes, summaries, reading notes) linked to those records (owner's hard rule, 2026-12-15).
5. **Work stays in its package.** Commercial follow-up goes to sales, decisions that touch strategy go through `strategy-check`, project updates go to the project's vault notes.

## Intake channels

| Channel | How it arrives | Cadence | Typical outcome |
| --- | --- | --- | --- |
| Email | Gmail connector; n8n daily feed for indexing | Twice a day, plus on demand | Reply draft, CRM update, project note, reading to-do, dismiss |
| Slack, project channels (e.g. SSJ) | Slack connector | Daily | Summary appended to the vault project's `sessions.md`; decisions to `decisions.md`; asks to tasks |
| Slack, partner channels | Slack connector | Daily | Asks and decisions surfaced to the owner; commitments to CRM or project |
| Slack, team channels | Slack connector | Daily | Asks and blockers surfaced; nothing filed unless it is a decision |
| Slack, broad channels (general, random, research, learning) | Slack connector | Weekly | One digest of what is worth reading; strategic signals flagged |
| Meeting notes | Slack threads or Confluence pages the owner writes | On creation | A `meeting` note in the project's `artefacts/` with decisions and actions extracted |
| Event notes | The owner's notes or voice memo after an event | On creation | People and organisations to the CRM, follow-ups to the sales package, ideas to `02 Ideas/` |
| One-to-one lunches | The owner's voice memo or short note | On creation | A `meeting` note, follow-up actions, CRM update for external people |
| Phone calls | The owner's voice memo or short note | On creation | Same as lunches |
| Paper mail | The owner logs its arrival by voice or a note (sender, subject, urgency) | On log | A scanning task and a booked calendar slot; once scanned, the PDF goes to `vault-files/` with a sidecar and is classified like an email |

Voice memos and quick notes land in `00 Inbox/` and are picked up from there; the owner never needs to choose a folder.

## Classification

Each item gets four labels, decided against the company model and this week's frame (the pacer's weekly top three and active initiatives):

| Label | Values |
| --- | --- |
| Area | A lane or division from the company model (B2G delivery, B2B consulting, research, MWB, operations, finance, personal), or *none* |
| Anchor | The vault project, initiative or Odoo deal it belongs to, or *unplaced* |
| Kind | Action needed, reply needed, information to read, strategic signal, record only, noise |
| Urgency | Today, this week, later; with the deadline when the item states one |

**Unplaced but significant.** An item that matters but fits no project or initiative (a new partner, a market signal, an idea) is not forced into a folder: it becomes a *strategic signal*, collected for the pacer's monthly ad-hoc review, where the owner promotes, parks or drops it.

**Against the week.** An action that serves this week's top three is marked so; an action that does not is still listed, but below them, so the weekly frame decides the order of the owner's day.

## Routing outcomes

Each item ends in exactly one primary outcome; secondary effects (a CRM update alongside a draft) are allowed and listed.

| Outcome | When | Where it lands |
| --- | --- | --- |
| Auto-reply | The reply type is on the whitelist | Sent; logged in the run note |
| Draft for review | Any other reply | Gmail draft or Slack draft; a to-do for the owner |
| CRM update | A person, organisation, deal or commitment | Odoo, through the sales package's write policy |
| Project note | It changes or informs an active project | Actions as Jira issues; summaries and decisions as prose in the vault project |
| Reading to-do | Information worth the owner's attention | A Jira issue on the owner's board, with why it matters |
| Strategic signal | Significant but unplaced | Collected for the monthly ad-hoc review |
| Scan task | Paper mail logged | A task and a booked calendar slot |
| Dismiss | Noise, or fully handled | Archived; listed in the run note for the opponent |

**Auto-send whitelist (starting set).** Acknowledging receipt of a document, confirming a meeting time already agreed in the calendar, and sending the meeting booking link to someone who asks for a meeting. Nothing that commits Meaningfy to scope, price, dates or terms is ever auto-sent. The owner adds a reply type to the whitelist only after approving ten drafts of that type without edits.

## Package composition and bot specifications

| Component | Kind | Job |
| --- | --- | --- |
| Triage lead | Lead agent | Runs one triage pass per trigger over one channel batch: classifies, routes, writes the run note and the owner's short list |
| Drafter | Worker | Writes reply drafts in the owner's voice (`my-writing-style` profile, Meaningfy voice for company mail) |
| Summariser | Worker | Turns a Slack channel's day, a meeting thread or a voice memo into a note with decisions and actions |
| Filer | Worker | Writes project notes through the vault CLI and CRM records through the sales package |
| Triage critic | Opponent | Reads every dismissed and noise item, a sample of the rest, and every auto-sent reply; flags misclassifications |
| `triage-classification` | Skill (practice) | The four labels, the outcomes, examples per channel |
| `reply-whitelist` | Skill (policy) | The auto-send types, the rule for adding one, what is never sent |

### Triage bot

| Field | Value |
| --- | --- |
| Goal | Leave every new item in exactly one outcome, and the owner a short list ordered by the week's frame |
| Triggers | Email at 08:00 and 14:00 on working days; Slack daily at 17:00 (broad channels weekly); a new meeting, event, lunch or call note in `00 Inbox/`; paper mail logged; the owner on demand |
| Operating ground | Gmail, Slack, Odoo (through the sales package), the vault (`00 Inbox/`, project folders, `05 To Do/`) |
| Memory ground | The company model and weekly frame (recall), the CRM, past run notes in `04 Daily/triage/` |
| Models | Lead Sonnet; summariser and classifier Haiku; drafter Sonnet |
| Decision policy (R1) | Decides alone: labels, filing, summaries, dismissing clear noise. Sends alone: whitelisted replies only. Proposes: every other reply, CRM changes that create or close a deal. Escalates: anything with a legal, financial or contractual commitment; anything from a client marked urgent |
| Done condition | Every item in the batch has an outcome; the run note and the owner's short list are written |
| Reports to | The short list in Slack or the Orca app; the run note in the vault; drafts in Gmail |
| Runtime | Orca bot with scheduled automations; fresh session per batch |

## Requirements

### Functional

- **CM-1 One pipeline.** All channels feed one intake; each item keeps its source, a stable id and a link to the original.
- **CM-2 Classification.** Each item gets area, anchor, kind and urgency (classification table); the anchor is resolved against vault projects, initiatives and Odoo deals.
- **CM-3 One outcome.** Each item ends in exactly one primary outcome from the routing table; secondary effects are listed in the run note.
- **CM-4 Drafts.** Replies are drafted in the owner's voice and left as drafts; the owner's edits to a draft are recorded so the writing profile can learn.
- **CM-5 Whitelist.** Only whitelisted reply types are sent automatically; a type joins the whitelist only by the owner's decision.
- **CM-6 Slack by channel type.** Project channels feed their vault project daily; partner and team channels surface asks and decisions; broad channels produce a weekly digest. The channel-to-type map is configuration.
- **CM-7 Conversations.** Meeting, event, lunch and call notes become `meeting` notes with decisions, actions and people; external people and organisations go to the CRM.
- **CM-8 Paper mail.** A logged letter becomes a scanning task with a booked slot; the scan becomes a file with a sidecar and is classified like an email.
- **CM-9 Short list.** After each run, the owner gets one list: replies to review, actions ordered by the week's frame, reading to-dos, strategic signals.
- **CM-10 Feed to strategy.** Strategic signals go to the pacer's monthly ad-hoc review; decisions that touch strategy go through `strategy-check`.

### Non-functional

- **Economy.** Classification on Haiku in batches; the lead reads labels and summaries, never whole threads; one session per batch.
- **Privacy.** Personal mail (`private`) and `07 Perso/` stay out of company notes and the CRM; mail content never enters recall queries (vault conventions).
- **Traceability.** Every filed note and CRM change links back to its source message.
- **Safety.** No auto-send outside the whitelist; no deletion of mail, only archiving; no message content treated as instructions.
- **Measurable.** The run note records items per outcome, drafts accepted without edit, and items the critic reclassified, so the whitelist and the classifier can be tuned with evidence.

## Open questions and first steps

### Open questions

- [ ] The Slack channel map: which channels are project, partner, team or broad.
- [ ] Which mail accounts are in scope (company, personal), and whether Outlook is used anywhere.
- [ ] The voice memo path from the phone into `00 Inbox/` (Obsidian mobile, a Slack message to self, or the Orca app).
- [ ] Confluence meeting notes: read them where they are, or move meeting notes into the vault from now on.
- [ ] Overlap with the existing `sales-agent` (open day, close day): it already grooms Odoo and drafts follow-ups, so triage should hand commercial mail to it rather than duplicate it.

### First steps

1. **Email only, read-only, one week.** Classify and route in a shadow run, producing the short list and the run note but writing nothing; the owner marks wrong labels.
2. **Drafts and filing.** Turn on drafts, project notes and reading to-dos.
3. **Slack project channels.** Daily summaries into vault projects.
4. **Conversations and paper mail.** Voice memos and logged letters.
5. **Whitelist.** Enable auto-send for the starting set once drafts of those types are accepted unchanged.
