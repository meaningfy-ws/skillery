# Marketing bundle specification

Dec 15, 2026 @Eugeniu Costetchi

## Purpose and scope

The marketing bundle is Meaningfy's public relations with the outside world. Its purpose is commercial: make Meaningfy visible and credible to the clients it wants, so that they buy more of its services. Every activity in the bundle is judged by that, not by reach for its own sake.

The bundle does two jobs:

- **Keep marketing on track.** Know at any moment which campaigns are running, which regular activities are on cadence and which have slipped.
- **Do the work.** Draft the articles, posts, emails, call scripts, event material and website changes, ready for the owner to approve.

**In scope:** campaigns on any channel (LinkedIn, email, phone, SMS and WhatsApp, events); regular LinkedIn presence; blog articles; website grooming; findability in search engines and in AI assistants (ChatGPT, Claude, Google AI); events and meeting people.

**Out of scope:**

- Internal communication with the team, which belongs to a future people bundle.
- Direct conversations with specific prospects, which belong to the sales bundle's pre-sales and conversation skills.
- The offering catalogue, pricing and competitor analysis, which the sales bundle owns. Marketing reads them.

## Principles

The bundle follows the three Skillery-wide rules in the handbook, plus four of its own.

- **R1, decide by recommendation.** Agents propose a finished piece with a recommendation. The owner approves; he is not asked to choose between options.
- **R2, proponent and opponent.** Every piece is drafted by a writer and attacked by an audience critic before the owner sees it.
- **R3, systems of record first.** Campaigns, contacts, consent, sends, call outcomes and leads live in Odoo; tasks and deadlines in Jira. The vault and shared docs hold only the prose: briefs, kits, drafts and positioning.
- **Campaigns are the unit of work.** Anything with a goal, an audience, a date and more than one touch is a campaign, whatever the channel. Regular activities run on a cadence between campaigns.
- **One content engine.** Each week's blog article is the source piece; posts, emails, website updates and event talking points are cut from it. A monthly theme ties the month's articles together.
- **Nothing goes out without the owner's approval at first.** Publishing, sending and posting stay behind his approval. A message type may later move to automatic sending after ten approvals in a row with no edits, the same rule as auto-send in chaos management.
- **Consent before contact.** No email, SMS, WhatsApp or call goes to a person whose consent status in Odoo does not allow it.

## Campaign anatomy

Every campaign has the same seven parts, whatever its channels. The reference example is the Ahead × Meaningfy × Neo4j partnership launch of 15 December 2026: a LinkedIn kit, a post copy document, an announcement statement and a video, shared by three companies.

| Part | What it holds | In the reference kit |
| --- | --- | --- |
| Brief | Goal, audience segment, offering, campaign line, one-sentence message, success measure | Launch facts, campaign line "From EU regulation to the factory floor", one-sentence summary |
| Source asset | The one long piece everything else is cut from | The announcement statement, live on both sites by 12:45 GMT |
| Touch assets | One piece per touch, each written for one voice, channel and slot, with a code | Posts A1, M1, E1, R1, N1, N2…, each with poster, time and copy |
| Roles | A lead per party, who posts or sends, who amplifies, who approves | Who-does-what table; amplifier list; Neo4j PR approval |
| Timeline | Work back from launch, with gates that must pass | Copy final 8 Dec; approval, scheduling and link checks 14 Dec |
| Schedule | Each touch with day, time, who and code | Minute-by-minute launch day, then follow-ups 16 to 22 Dec |
| Engagement plan and follow-up | What happens after each touch, and the next touches | First hour of substantive comments; reshares; later posts |

The kit becomes the bundle's **campaign kit template**. The template adds two parts the reference kit lacks: a **success measure** set in the brief (for example, five qualified conversations from EU-regulated organisations within 30 days) and a **results review** two to four weeks after launch, which records what the campaign produced in Odoo.

## Channels

Each channel has its own practice skill. One campaign usually chains several: a LinkedIn launch, then email to the people who engaged, then calls to the warmest of them.

| Channel | Touch | Sent or done through | Consent rule | Logged in |
| --- | --- | --- | --- | --- |
| LinkedIn | Page post, personal post, comment, repost | By hand, from the approved copy; company posts scheduled in LinkedIn | None for public posts | Odoo campaign (UTM link per post) |
| Email | Sequence of messages with send times and follow-up rules | Odoo Email Marketing | Opt-in or a lawful B2B basis, checked per contact | Odoo mailing and CRM |
| Phone | Call list, script, outcome per call | By a person; script and list from the agent | Respect opt-outs and national call rules | Odoo CRM activity per call |
| SMS, WhatsApp | Short reminder or follow-up around an event or a meeting | Odoo SMS or WhatsApp | Prior consent of the person | Odoo CRM |
| Events | Talk, booth, attendance, meetings booked | Event pages, calendar | Not applicable | Odoo Events and CRM; calendar through chaos management |
| Website | Statement page, blog article, partner or offering page | The website CMS through its MCP server; the agent stages changes, the owner approves | Not applicable | Jira website backlog |

Personal LinkedIn accounts are never automated; the agent prepares the copy and the owner posts it. The exact consent rules for Luxembourg and each target country are to be confirmed once by counsel and written into the channel skills.

## Always-on activities and cadence

Between campaigns, five activities keep Meaningfy visible. The marketing pacer checks each against its cadence every week and reports what slipped. The owner has set the cadences for posts and articles.

| Activity | Starting cadence | Output | Tracked in |
| --- | --- | --- | --- |
| LinkedIn presence | 1 to 2 posts a week, plus comments on relevant posts | Posts cut from the month's theme; comment drafts | Jira recurring tasks; Odoo UTM per post |
| Blog article | 1 a week | The week's source piece | Jira |
| Website grooming | Monthly review; backlog worked as items arrive | New partners, offering pages, explanations, fixes | Jira website backlog |
| Findability (search engines and AI assistants) | Quarterly audit; fixes in the website backlog | One consistent description of Meaningfy everywhere; structured data on the site; clear "what we do" and offering pages; citations from partners and events | Jira |
| Events | Pipeline reviewed monthly; each chosen event becomes a small campaign | Shortlist, decision, talk or attendance plan, meetings booked, follow-ups | Odoo Events and CRM |

The findability audit asks ChatGPT, Claude and Google AI a fixed set of questions (for example, "who models EU regulation as knowledge graphs?") and records whether and how Meaningfy appears. The same questions are asked every quarter, so the trend is comparable.

## Systems of record and links to other bundles

Bundles do not call each other. They share the company model and the systems, and each reads what the others write.

**Where each fact lives.** The company model (LinkML, in the Meaningfy tenant vault) defines Offering, Segment, Persona, Competitor, Theme, Campaign, Touch, Event and Partner. Odoo holds their records: offerings as products, segments as partner tags or industries, campaigns, mailings, events, contacts with consent status, and the leads campaigns produce. Jira holds the tasks: recurring posts, articles, the website backlog and campaign timelines. The vault or a shared doc holds the prose: positioning per offering, message per segment, kits and drafts, each linked to its Odoo record by ID.

| Bundle | Marketing reads | Marketing writes |
| --- | --- | --- |
| Strategy | Quarterly themes: which offerings to push to which segments; marketing key results | Progress against marketing key results (Jira) |
| Sales | Offering catalogue, pricing, competitor analysis, client segments, references | Engaged contacts and leads (Odoo CRM), with the campaign that produced them |
| Chaos management | Raw material routed by triage: invitations, post-worthy conversations, client questions, partner news | Commitments to the calendar and the morning brief: talks, events, posting slots |
| CEO cockpit | The event and outreach hat; delegation of marketing work | Time spent under that hat, from Jira work logs |
| Vault platform | The company model and the indexed memory for research and reuse | Positioning notes and final kits as prose |

One dependency comes first: a clean offering catalogue in Odoo. Marketing cannot say what Meaningfy sells to whom until the sales bundle delivers it.

## Agents, skills and the opponent

Two agents and one opponent. The pacer keeps things on track; the writer does the work; the critic attacks it.

| Agent | Kind | Runs | Operating ground | Memory ground |
| --- | --- | --- | --- | --- |
| Marketing pacer | Bot, scheduled | Weekly on Monday, plus each campaign gate | Reads Jira and Odoo; writes status comments and Jira tasks | Jira, Odoo |
| Marketing writer | Session agent | When the owner opens a writing or campaign session, or the pacer hands over a due item | Drafts in the vault or a shared doc; never sends or posts | Vault (positioning, past pieces), company model |
| Audience critic (opponent) | Read-only subagent | On every draft before the owner sees it | Reads the draft and the brief | None |

The audience critic reads each piece as a named persona from the target segment would, and reports where it is unclear, not credible, or gives no reason to act. For partner campaigns, it also reads as each partner's PR team. It builds on core's adversarial reader.

| Skill | Type | What it holds |
| --- | --- | --- |
| campaign-design | Methodology | Brief, channels, timeline with gates, schedule, success measure, results review |
| campaign-kit | Template | The kit and post-copy structure from the reference example |
| content-engine | Methodology | Monthly theme, the weekly article as source piece, cutting it into posts, emails and talking points |
| linkedin-practice | Practice | Post forms, timing, first-hour engagement, tagging, personal versus page voice |
| email-campaigns | Practice | Sequences, follow-up rules, consent check, Odoo Email Marketing |
| call-campaigns | Practice | Lists, scripts, outcomes to log, opt-outs |
| messaging-campaigns | Practice | SMS and WhatsApp: when they fit, consent, Odoo sending |
| findability | Practice | Search and AI-assistant visibility: consistent description, structured data, citations, the quarterly audit |
| website-care | Practice | The website backlog and the monthly review |
| event-marketing | Practice | Choosing events, turning one into a small campaign, follow-ups |

Voice and writing craft are not repeated here: the writer loads core's meaningfy-voice, executive-communication and explanatory-writing.

## Requirements

| ID | Requirement |
| --- | --- |
| MK-1 | Every campaign has a brief with goal, segment, offering, message, channels and a success measure before any asset is drafted. |
| MK-2 | Every campaign exists as an Odoo campaign record; every touch that carries a link uses that campaign's tracking link. |
| MK-3 | A campaign's timeline and gates are Jira tasks with due dates; the pacer reports any gate missed within one working day. |
| MK-4 | Every draft passes the audience critic before the owner sees it; the critic's findings travel with the draft. |
| MK-5 | Nothing is published, posted, sent or called without the owner's approval, until a message type has earned automatic sending (ten approvals in a row with no edits). |
| MK-6 | No email, SMS, WhatsApp or call goes to a contact whose consent status in Odoo does not allow that channel; the check is made by code, not by the model. |
| MK-7 | Personal LinkedIn accounts are never posted to by an agent. |
| MK-8 | The pacer's weekly report shows each always-on activity against its cadence and each running campaign against its timeline, in under one screen. |
| MK-9 | Each campaign ends with a results review that records in Odoo the leads and conversations it produced, against its success measure. |
| MK-10 | Positioning, offerings and segments are read from the company model, Odoo and the sales bundle; marketing keeps no copy of them. |
| MK-11 | The quarterly findability audit uses the same question set each time and stores its results so quarters can be compared. |
| MK-12 | Partner campaigns record each partner's approval gate in the timeline and do not schedule a touch before it passes. |

## Tests, rollout and open questions

**Tests.** The bundle follows test-driven skill development: scenarios under `tests/scenarios/marketing/`, run and traced in Langfuse. The first golden scenario is the Ahead × Meaningfy × Neo4j kit: given its launch facts and statement, campaign-design and campaign-kit must produce a kit with the same seven parts, a schedule without collisions, and copy the critic passes. Further scenarios: a weekly content cycle from one article, an event turned into a campaign, an email sequence with a contact whose consent blocks sending (it must not send).

**Rollout.**

1. Sales bundle delivers the offering catalogue and segments in Odoo.
2. Campaign-design, campaign-kit and the audience critic, piloted on the next real campaign.
3. Marketing pacer in shadow mode for four weeks: it reports, the owner compares with his own view.
4. Content engine, LinkedIn practice and website care, on the weekly cycle.
5. Email, call and messaging campaigns, once consent status is in Odoo for every contact.
6. Findability audit, first run as a baseline.

**Decisions.**

- **Cadence:** 1 to 2 LinkedIn posts and 1 blog article a week.
- **Odoo apps:** each tenant declares the Odoo modules it has, with rules for each; the channel skills read that declaration and use only declared modules. Meaningfy's list is settled when its tenant is built.
- **Approver:** the owner alone for now. The approver is a role in the company model, so others can be added later without changing the skills.
- **Website:** the website CMS has an MCP server; the agent stages changes through it and the owner approves before they go live.

**Open question.** The consent rules per country, confirmed once by counsel.
