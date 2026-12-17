# Strategy package specification

Dec 15, 2026 · @Eugeniu Costetchi

## Purpose

The planner keeps one answer current at every horizon: what Meaningfy is trying to achieve this year, this quarter, this month and this week, which work serves it, and whether the company is healthy enough to get there. It replaces the feeling of being lost with a weekly plan that traces up to the year's objectives, and it flags drift before it becomes a surprise.

It rests on a **company model**: a knowledge graph of what Meaningfy is (divisions, lanes, projects), what it measures (KPIs) and what it wants to change (objectives and key results). The strategy content already exists in Confluence (*Draft strategy 2026*); what is missing is the model that links it to daily work, and an agent that keeps the links alive.

**The planner proposes; the owner decides.** Every objective comes from the owner (as `vault-planning` already requires); the agent drafts, checks, connects and reminds.

## Package composition

Decision (2026-12-15): the strategy package holds two agents, one opponent and one shared skill around one company model. Operations is a separate package that feeds the pacer and calls the strategy check.

| Component | Kind | Horizon | Job |
| --- | --- | --- | --- |
| Strategic planner | Lead agent | Year, quarter | Owns the company model and the OKRs: sets direction, positioning, objectives, key results, lanes and policies with the owner |
| Pacer | Lead agent | Month, week | Tracks execution against the plan: scores key results with evidence, computes KPIs, flags drift, keeps "where we stand" current, drafts the weekly top three |
| Strategy critic | Opponent agent | Any | Attacks drafts from both agents and every strategy check against the policies, the flywheel rule, the trade-offs and capacity |
| `strategy-check` | Skill (practice) | On demand | Any agent asks: given a decision, which objectives and lanes it touches, what it helps, what it costs, whether it breaks a policy; returns a short verdict without a planning session |
| Company model | Data (vault notes, indexed) | Always | The shared ground of both agents and the skill |

**Boundary with operations.** The operations package (project status, delivery, team) writes status notes per project; the pacer reads them weekly and monthly and never asks operations to report in another form. When operations faces a decision, it calls `strategy-check`; a decision that changes an objective, a lane or a committed key result is escalated to the owner and lands in the planner's next session.

Systems of record (owner's hard rule, 2026-12-15): objectives, key results and initiatives live in Jira (its OKR app, or epics and issue types where the app is not reachable through the connector); KPI inputs come from Odoo (accounting, HR, CRM, campaigns) and Jira (work logs); the vault holds only prose (reviews, briefings, strategy narrative, drafts) linking to those records.

## Year roadmap and the admission gate

Decision (2026-12-15): the year plan is a roadmap of initiatives, the operational layer under the OKRs. Every initiative is linked to at least one key result, and nothing enters the roadmap without passing a gate.

- **Initiative.** A project or a bounded piece of work with an owner, a lane, the key results it serves, an appetite and a quarter. It sits between key results and projects in the company model; one initiative can span several projects.
- **The roadmap view.** Initiatives by quarter and lane, each showing the key results it serves, its status and its last evidence. An initiative serving no key result shows as unaligned.
- **The admission gate.** A candidate initiative enters the roadmap only when (1) `strategy-check` returns *fits* or *fits with a condition*, (2) it names the key result it moves, and (3) the lane is below its cap of active initiatives. Otherwise it waits in a candidates list, or the owner stops another initiative to make room.
- **Work-in-progress cap.** Each lane and the owner personally have a maximum number of active initiatives, set at the quarterly session. The cap is the guard against distraction: a new initiative beyond it requires pausing one.
- **Exits.** An initiative ends done (evidence linked), paused or dropped, each recorded in the decision log.

## Planned and ad-hoc work

Decision (2026-12-15): the package accounts for all work, planned or not, and treats ad-hoc work as a source of value to examine, not a failure.

Each week the pacer sorts the work done (from project status notes, commits, the vault's session logs and the calendar) into three buckets:

| Bucket | Meaning | What happens |
| --- | --- | --- |
| Planned and done | Work on the week's top three or an admitted initiative | Counts as progress against its key results |
| Planned, not done | Top-three items or initiative milestones that slipped | Carried over once; slipping twice flags the initiative at the monthly review |
| Ad hoc | Work on nothing in the roadmap, often driven by interest or opportunity | Recorded without judgement, with the time it took and what it produced |

Once a month the ad-hoc list comes to the owner, and each item gets one decision: **promote** (it becomes a candidate initiative and goes through the gate), **park** (kept as an idea in `02 Ideas/`), or **drop**. The monthly review also shows the share of time that went to planned work against ad-hoc work, as information for the owner, not as a target; the owner may set a target later.

## The company model

Two spines meet at the lane: the structure of the company (company, division, lane, project, activity) and its intent (objectives and key results), with KPIs watching health and policies constraining choices.

*Diagram: Lanes tie daily work to objectives; KPIs watch the health of the whole (Company model · what Meaningfy is, measures and wants to change)*

A lane is a stream of work that lives longer than a project (for example B2G delivery, B2B consulting, research, MWB). A lane can address several objectives and an objective can be served by several lanes; a project contributes to one or more key results. KPIs are always-on health measures and never duplicate a key result. A decision log records every continue, adjust or pause on an objective, a lane or a project.

**Sources for the model's top.** The identity layer is seeded from the Employee Handbook (second edition, 2026) and its pages in the Meaningfy space:

| Model element | Source page | Content |
| --- | --- | --- |
| Mission | *Updated Mission statement 2026* | "We empower organisations to build knowledge-centric systems where information is clear, machines understand context, and people make better decisions based on shared meaning." |
| Positioning | *Updated Mission statement 2026* | Two profiles: semantic interoperability and enterprise knowledge graphs for European clients; data and AI for SMEs. The model keeps both as positionings, each served by lanes |
| Vision | *Draft strategy 2026* | Information and knowledge flow effortlessly between people and machines, enabling fairer, more transparent societies |
| Values | *Meaningfy Values* | SMILE: Service, Mastery, Integrity, Leadership, Exploration |
| Divisions | *Company structure* | Service Lounge (A), R&D Workshop (B), Start-Up Studio (C), a self-reinforcing ecosystem |
| Roles and profiles | *Role structure* | Profiles (semantic, software, DevOps, QA engineer and others) with five levels, distinct from roles; the source of capacity per lane |

Two additions to the drawn model follow from these pages: **positioning** sits between the company and its lanes (which market each lane serves), and **roles and people** attach to lanes and projects, so the planner can check capacity.

## Horizons and cadence

Each horizon has one session with one goal (the iteration contract), on a schedule, plus the owner's ad-hoc questions.

| Horizon | Session | When | Goal (done condition) | Output in the vault |
| --- | --- | --- | --- | --- |
| Year | Strategy review | December, and on demand | Objectives, KPIs, policies and lanes for next year agreed by the owner | `05 To Do/Objectives YYYY.md`; model updated |
| Quarter | OKR setting and review | First week of each quarter | Company and division KRs for the quarter set; last quarter scored with evidence | `04 Daily/reviews/YYYY-Qn.md` |
| Month | Leadership review | First working day | KPIs first, then OKR progress; each off-track item gets continue, adjust or pause | `04 Daily/reviews/YYYY-MM.md`; decision log entries |
| Week | Plan and review | Monday morning plan, Friday afternoon review | Top three outcomes for the week, each traced to a KR or a KPI; last week's outcomes checked | `04 Daily/reviews/YYYY-Www.md` |
| Day | Briefing (later, separate bot) | Each morning | Today's work, traced to the week | daily note |

The monthly rhythm follows the strategy page's governance section: health first, change second, then a decision.

Year and quarter sessions belong to the strategic planner; month and week sessions to the pacer.

## Bot specification

| Field | Value |
| --- | --- |
| Name | Strategic planner |
| Goal | Own the company model and the OKRs; run the yearly and quarterly sessions with the owner |
| Triggers | Schedules (first week of each quarter; December for the year); an escalation from the pacer or a strategy check; the owner on demand from Slack or the Orca app |
| Operating ground | The vault: `05 To Do/`, `04 Daily/reviews/`, project folders (read), the company model notes (write through the vault CLI) |
| Memory ground | The company model in the vault, indexed in Cognee; the decision log; past reviews |
| Reads (no write) | Jira (PM26 and delivery projects: status, epics), Odoo (pipeline, deals), Confluence (strategy pages), the calendar, finance figures for KPIs |
| Lead | Planner agent: runs one horizon session per trigger, Sonnet; Opus for the yearly strategy session |
| Workers | Alignment checker (deterministic: the model's coverage report) |
| Opponent | Strategy critic: attacks each draft plan against the policies, the flywheel rule, the explicit trade-offs and the capacity constraint ("no objective justifies chronic overload") |
| Decision policy (R1) | Decides alone: how to phrase drafts, what to flag, which evidence to cite. Proposes for approval: objectives, KRs, lanes, weekly top three. Never: changes a committed objective or drops a project; writes to Jira only what the owner approved; never writes to Odoo |
| Escalates | A KR at risk with no remedy; a KPI past its alert threshold; a project with no objective for a quarter; an objective with no project |
| Done condition | The horizon's review note written, its proposals approved or deferred by the owner, the model updated |
| Reports to | The review note in the vault; a short summary in Slack; open decisions in Orca's "Needs you" |
| Runtime | Orca bot with scheduled automations; fresh session per trigger |

The table above specifies the strategic planner.

### Pacer

| Field | Value |
| --- | --- |
| Goal | Keep "where we stand" against the plan current, and the owner informed of drift |
| Triggers | Monday morning (weekly plan), Friday afternoon (weekly review), first working day of the month (monthly review); a status note marked at risk by operations |
| Operating ground | The vault: `04 Daily/reviews/`, key result and KPI notes (write values and scores through the vault CLI); project status notes (read) |
| Memory ground | The company model, past reviews, the decision log |
| Reads (no write) | Operations' status notes, Jira, Odoo, finance figures, the calendar |
| Lead | Pacer agent, Sonnet |
| Workers | KPI collector (reads sources, computes KPIs, Haiku); alignment checker (shared with the planner) |
| Opponent | Strategy critic: rejects a weekly plan that exceeds capacity or adds work without removing any |
| Decision policy (R1) | Decides alone: KPI values, KR scores with evidence, drift flags. Proposes: the weekly top three, continue, adjust or pause on an off-track item. Never: changes an objective, a key result or a lane |
| Escalates | To the owner: a KPI past its alert threshold, a committed KR at risk. To the planner: a lane or objective that no longer holds |
| Done condition | The week's or month's review note written; proposals approved or deferred |
| Reports to | The review note; a short Slack summary; open decisions in Orca's "Needs you" |

### Strategy check (skill)

- **Input:** a decision in one paragraph (what, who asks, by when) and the asking agent's lane.
- **Output:** one short verdict: objectives and lanes touched, expected effect on key results and KPIs, cost in capacity, policies broken if any, and one of *fits*, *fits with a condition*, *conflicts* or *needs the owner*.
- **Opponent:** the strategy critic reads the verdict once before it is returned.
- **Economy:** reads the company model through recall, never the whole vault; no planning session is started.

## Requirements

### Functional

- **PL-1 Company model.** The model's entities and relations are defined in the tenant schema (LinkML, vault platform specification) ; objectives, key results, initiatives and lanes are records in Jira, KPI inputs come from Odoo and Jira, and only policies, decisions and narrative are vault notes with required properties. The graph that links them is assembled in the index from those sources.
- **PL-2 Traceability.** Every project is linked to a lane; every lane to one or more objectives; every key result to its objective and to the projects that contribute to it (many to many).
- **PL-3 Coverage report.** A deterministic check lists projects with no objective, objectives with no project, key results with no evidence, and lanes carrying more projects than their capacity.
- **PL-4 KPI computation.** Each KPI has a formula, a source, a threshold and an owner; the collector computes it from its source and records the value with its date.
- **PL-5 OKR quality.** Draft OKRs are checked: an objective is qualitative and has 2 to 4 KRs; each KR is an outcome, measurable, dated and has an evidence source; committed and exploratory are marked.
- **PL-6 Weekly plan.** Each Monday, a draft of the week's top three outcomes, each traced to a KR or a KPI, built from open project tasks, the calendar and last week's review.
- **PL-7 Reviews.** Each horizon's review scores progress with evidence links and records decisions (continue, adjust, pause) in the decision log.
- **PL-8 Strategic assessment on demand.** On request, an assessment of a direction or positioning option against the model: which objectives and lanes it serves, which policies it breaks, what capacity it takes.
- **PL-9 Seeding.** A one-off import of the 2026 strategy (mission, policies, KPIs, OKRs, divisions) from Confluence into the model, with every inconsistency listed for the owner.

PL-4, PL-6 and PL-7 at the month and week horizons are the pacer's; PL-1 to PL-3, PL-5, PL-8 and PL-9 are the planner's.

- **PL-10 Strategy check.** Any agent can call `strategy-check` and gets a verdict in one short answer; a verdict of *conflicts* or *needs the owner* creates a decision request.
- **PL-11 Operations feed.** Operations writes one status note per active project with a fixed shape (status, next milestone, risks, at-risk flag); the pacer reads only these notes, not operations' working files.

* **PL-12 Roadmap.** Initiatives are Jira records with owner, lane, key results served, appetite, quarter and status; the roadmap view groups them by quarter and lane and marks unaligned ones.
* **PL-13 Admission gate.** A candidate is admitted only with a fitting strategy check, a named key result and room under the lane's cap; refusals and pauses are recorded in the decision log.
* **PL-14 Work accounting.** Weekly, the pacer classifies work done as planned and done, planned not done, or ad hoc, with time and output, from status notes, commits, session logs and the calendar.
* **PL-15 Ad-hoc review.** Monthly, each ad-hoc item gets promote, park or drop from the owner; promoted items enter the gate as candidates.

### Non-functional

- **Short sessions.** One horizon per session; the model and past reviews are recalled, never loaded whole.
- **Evidence over narrative.** A KR is scored only with a linked artefact (a contract, a release, a proposal), as the strategy's evidence standard requires.
- **Calm by design.** A weekly plan never exceeds the owner's stated capacity; the critic rejects plans that add work without removing any.
- **Systems of record.** Structured records (OKRs, initiatives, scores) are written to Jira after the owner's approval; Odoo and Confluence are read; the vault holds prose only.
- **Auditable.** Every proposal and decision is a dated note; every change to the model is a commit.

## Skills needed

| Skill | Type | State | What it covers |
| --- | --- | --- | --- |
| `vault-planning` | Methodology | Exists (vault-assistant) | Year, quarter (OKRs), month and week planning and review; every objective from the owner. Extend with the model links and the cadence above |
| `okr-practice` | Practice | New | Writing and checking OKRs (PL-5), committed versus exploratory, scoring with evidence, check-in questions |
| `company-model` | Policy + template | New | The model's kinds and relations, how to add a lane or a KPI, the coverage report (PL-3); lives with the vault toolkit's tenant schema |
| `kpi-review` | Practice | New | Computing and reading KPIs, thresholds, what an alert triggers |
| `strategy-critique` | Practice | New | The critic's attack lines: policies, flywheel, trade-offs, capacity, evidence |
| `semantic-consulting-coach` | Practice | Exists (consulting) | Positioning, pricing and partnering judgement for strategic assessments (PL-8) |
| `decision-package` | Practice | Exists (consulting) | Format for a strategic recommendation when the owner asks for one |

Added for the package: **`strategy-check`** (new, practice), the shared decision-fit skill above; `kpi-review` serves the pacer, `okr-practice` and `company-model` serve both agents, and `strategy-critique` is the critic's.

## Seeding, first run and open questions

**What exists to seed from. The identity layer comes from the Employee Handbook pages listed under the company model. The Confluence page** *Draft strategy 2026* holds the mission, vision and SMILE values, the three-division flywheel, five decision policies, the KPI dashboard, four company OKRs, division OKRs and the monthly review rhythm. Jira project PM26 (Meaningfy 2026) holds the epic PM26-7 *OKRs, Quarterly Strategic Planning Sessions & Monthly Retrospective*, in progress and not updated since February 2026.

**Inconsistencies the seeding must surface.** The strategy page carries two versions of the KPIs and OKRs (sections 5–7, and the "locked" version after them): for example a client-concentration ceiling of 50 % in one and 60 % in the other, and Objective 1 framed once as company cashflow and once as Division A. The owner picks one.

**First run: the 2026 review and the 2027 draft.** It is mid-December, so the first session is the yearly one: score the 2026 OKRs with evidence, record what was learnt, then draft 2027 objectives with the owner. That run also tests the model on real content.

### Open questions

- [ ] Lanes: are they the three divisions, or finer (B2G delivery, B2B consulting, research, MWB, TrustHive, internal operations)?
- [ ] The shape of operations' status note, agreed with whoever owns the operations package.
- [ ] KPI sources: where cash runway, burn and utilisation come from (accounting system, timesheets), and who owns each.
- [ ] Who else uses the planner: Thomas for operational translation of OKRs, division leads for their OKRs.
- [ ] Capacity: how the owner states weekly capacity so the critic can enforce it.
