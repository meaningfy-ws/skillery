# CEO cockpit package specification

Dec 15, 2026 · @Eugeniu Costetchi

## Purpose

The owner carries several hats at once: CEO, CTO, sales enablement, proposal writer, developer. The cockpit makes those hats explicit, so every piece of work is done under a named role, each role's work is served by the package that owns its craft, and the time spent under each hat is visible. The CEO hat gets its own small set of duties and a delegation ledger; the other hats are the doer roles, served by the existing packages, and are the ones to hand over over time.

This follows the 2026 strategy's own goal: reduce founder dependency (KPI *CEO dependency in sales and tenders*, at most 50 % of bids; Company Objective 2, *turn sales and tendering into a shared organisational capability*). The cockpit measures that shift instead of hoping for it.

## The hats

A hat is a role with accountabilities. The owner wears several today; each is served by a package and has a candidate to take it over. Work is tagged with its hat, so the pacer's weekly accounting shows time per hat.

| Hat | Owns | Served by | Hand over to |
| --- | --- | --- | --- |
| CEO | Vision and strategy, its communication, the executive briefing, policies, partnerships, key negotiations, hiring decisions, the delegation ledger | Strategy package, CEO cockpit | Stays with the owner |
| CTO | Technical direction, architecture choices, the agent stack and Skillery, R&D anchoring | Building and architecture bundles, Skillery | A head of technology or R&D in time; Skillery maintenance to the team |
| Sales enablement | Offer catalogue, playbook, pricing guardrails, website and collateral, pipeline health | Sales and consulting bundles, `sales-agent` | A sales or business development lead (Objective 2, KR 2.1) |
| Proposal writer | Tenders, proposals, statements of work, estimates | `proposal-writing`, `estimation`, `proposal-writer` agent | Two staff producing first drafts (KR 2.3) |
| Contract drafter | Client, partner, subcontractor and hiring contracts | Legal bundle, `lawyer` agent | Operations (Thomas) with the lawyer agent; the owner signs |
| Developer | Hands-on code, prototypes | Building bundle | The delivery team; the owner codes only on admitted initiatives or as logged ad-hoc work |
| Event and outreach lead | Events, talks, outreach, LinkedIn | Consulting (`executive-communication`), core (`meaningfy-voice`) | Shared with a marketing role |

Operations (projects, delivery, team logistics) belongs to Thomas as COO; the owner's contact with it is the monthly ops check-in.

## CEO-only work and the delegation ledger

Five duties stay under the CEO hat, each with a cadence and an opponent:

| Duty | Cadence | Output | Opponent reads it as |
| --- | --- | --- | --- |
| Executive briefing | Monthly, after the pacer's monthly review | A written briefing to the team: where we stand against the year, what changed, what is asked of whom | A team member: is it clear, honest, actionable |
| Ops check-in with the COO | Monthly, before the briefing | A short list of questions the project status notes do not answer; answers filed to the model | Not needed: a working conversation |
| Policy drafting | On need | A company policy note, versioned, in the handbook | An employee affected by it: fairness, clarity, unintended effects |
| Partnerships and negotiation preparation | Per partner or negotiation | A brief: interests, options, walk-away point, concessions, what we ask | The other party |
| Vision and strategy communication | Quarterly and yearly | The strategy update, the year presentation | A new hire: does it say where we go and why |

**The delegation ledger.** Everything the owner hands off (to Thomas, a team member or a bot) becomes a Jira issue (a delegation label or issue type): what, assignee, due date, check-back date, status. The cockpit shows overdue check-backs; the owner never needs to remember what he delegated. An entry closes with its evidence link.

**Doer work under other hats** (a proposal, a contract, code) runs in its package as usual; the cockpit only records the hat and the time, and asks at the monthly review whether it could have been delegated.

## The cockpit view and the cockpit bot

**The view.** One page the owner opens each Monday and before the monthly briefing:

- time per hat last week and month, against the owner's intended split;
- the delegation ledger: open, due, overdue check-backs;
- the CEO duties: next briefing date, open policy drafts, negotiations in preparation;
- founder-dependency signals from the strategy KPIs (share of bids with the owner drafting, tender steps without him);
- the top three of the week from the pacer, each with its hat.

**The cockpit bot.**

| Field | Value |
| --- | --- |
| Goal | Keep the CEO duties on schedule and the delegation ledger closed, and show where the owner's time goes by hat |
| Triggers | Monday 08:30 (view refresh); the monthly review (briefing draft); a ledger check-back date; the owner on demand |
| Operating ground | Jira (delegation issues, hat labels, work logs); Odoo (read: CRM, accounting, HR); the work vault for briefing, policy and negotiation drafts |
| Memory ground | The company model, the pacer's reviews, Thomas's status notes, the ledger |
| Models | Sonnet for drafts and briefs; Haiku for the view and reminders |
| Opponent | Per duty, as in the duties table |
| Decision policy (R1) | Decides alone: the view, reminders, draft wording. Proposes: every briefing, policy and negotiation brief. Never: sends the briefing, publishes a policy, or contacts a partner |
| Done condition | The view refreshed; due drafts written and listed for the owner |

## Requirements and open questions

### Requirements

- **CK-1 Hats.** Each hat is a note with its accountabilities, serving packages and hand-over candidate; work items carry a hat tag, as a Jira label or component, so time per hat comes from Jira work logs (also imported into Odoo).
- **CK-2 Time per hat.** The pacer's weekly work accounting (PL-14) groups time by hat; the cockpit compares it with the owner's intended split.
- **CK-3 Delegation ledger.** Every hand-off is a Jira issue with assignee, due date, check-back date, status and evidence; overdue check-backs surface in the view.
- **CK-4 Executive briefing.** Drafted monthly from the pacer's review and the ops check-in; read by the opponent as a team member; sent only by the owner.
- **CK-5 Policies.** Drafted in the work vault and published in the Confluence Employee Handbook; read by the opponent as an affected employee; published only by the owner.
- **CK-6 Negotiation briefs.** Interests, options, walk-away point, concessions and asks, attacked by the opponent playing the other party.
- **CK-7 Founder dependency.** The view shows the strategy KPIs on CEO dependency and their trend.

### Open questions

- [ ] The owner's intended time split per hat, as a starting point.
- [ ] Where the briefing is published (Confluence, Slack, email) and its template.
- [ ] Which hats Thomas and the team take first, and on what dates.
- [ ] Whether the cockpit view is a dashboard page or a note in the work vault.
