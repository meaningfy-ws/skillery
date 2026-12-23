# sales-agent

**Audience:** a Meaningfy salesperson who wants the sales agent to groom their Odoo pipelines every
day, and whoever sets it up for them.

## Useful only with its prerequisites

The `sales-agent` agent, in the `meaningfy-sales` bundle, uses five of the bundle's skills
(`sales-operations`, `sales-pipeline-custody`, `sales-accounts`, `sales-qualification`,
`sales-conversations`). They need:

1. **Odoo CRM** with the five sales teams and their stages (the skills hold the expected stages),
   reached through the Odoo MCP server named **`odoo`** ([`mcp-setup.md`](../../environment/mcp-setup.md),
   Step 3d). The agent acts as your Odoo user.
2. **Google Workspace** (mail and calendar) through the server named **`google-workspace`**
   (Step 3c), or the CLI's built-in connectors.
3. **A vault folder for the run notes** and the company memory, as for
   [`vault-assistant`](../vault-assistant/vault-assistant.md).
4. **Your `sales-config.yaml`**, kept in your vault, never in skillery:
   [its seven keys and a filled example](#your-sales-configyaml). Without it, every run stops before
   writing.
5. **Your offer catalogue**, a vault note you keep: your offerings (each with its package document and
   status) and commercial structures (direct, via partner, framework, consortium). Start from
   [the example](#your-offer-catalogue). It holds no price: a price comes from the package document,
   and a price with none always comes to you for approval.

**No package document ships with the skills.** Your package documents stay where you keep them, and you write
the offer catalogue after installing: its "Where its document lives" column is how `proposal-writing`,
`decision-package` and `semantic-consulting-coach` find a package. With no catalogue they ask you
where the packages live.

Keep the server names `odoo` and `google-workspace`: the agent's tool rules name them.

## Your sales-config.yaml

<!-- GENERATED:bundle:sales-config -->
Every run reads it first. A missing
key stops the run before any write: `HALT: configuration <key> missing`.

| Key | Holds |
|---|---|
| `owner` | name and mail of the person the agent works for (whose yes counts, whose drafts) |
| `second_sender` | name and mail of the colleague always in cc |
| `run_note_folder` | the vault folder of the run notes |
| `objection_library` | the vault note holding objections met |
| `partner_notes` | per named partner: the owner's rating and a one-line note |
| `booking_link` | the owner's meeting-booking URL, put in drafts that propose a meeting |
| `offer_catalogue` | the vault note, kept by the owner, indexing each offering's package document and status, and the commercial structures; no price: it comes from the package document, none is *ask first* |

```yaml
# sales-config.yaml: one per installation, kept in the owner's vault, never in skillery.
# Every key is required.
owner:
  name: <owner name>
  mail: <owner@example.com>
second_sender:
  name: <second sender name>
  mail: <second.sender@example.com>
run_note_folder: <vault folder for run notes>
objection_library: <vault note name>
partner_notes:
  <Partner name>: {rating: 3, note: <why>}
booking_link: <https://booking.example.com/owner>
offer_catalogue: <vault note name>
```
<!-- /GENERATED -->

## Your offer catalogue

<!-- GENERATED:bundle:offer-catalogue -->
```markdown
# Offer catalogue

<!-- One per installation, kept by the owner in their vault and named by `offer_catalogue` in
sales-config.yaml. The sales agent reads it and never edits it; the weekly review raises a card for
anything used in a deal but missing here. Placeholders only. -->

## Offerings

| Offer | Package | Where its document lives | Status |
|---|---|---|---|
| <offer name> | <package name> | <place the package document is kept> | <draft, current or retired> |

No price, price range or duration is held here: they come from the package document. A price with
no package document is *ask first*.

## Commercial structures

- **Direct**: <how we contract directly, payment terms>.
- **Via partner**: <who contracts, how the work and the margin are shared>.
- **Framework contract**: <how work orders are priced and approved>.
- **Consortium (tenders)**: <our usual role and share>.

## Materials

- <brochure or case study title>: <link>
```
<!-- /GENERATED -->

## Start

1. Install the bundle: [`setup.md`](../../environment/setup.md), Steps 1 to 6.
2. Write `sales-config.yaml` and your offer catalogue from the examples.
3. Run one close day by hand: in Claude Code, `claude --agent meaningfy-sales:sales-agent`
   and say "close day"; check that the run note opens with the decisions it needs from you. The run
   writes to Odoo and may make mail drafts and calendar holds without guests; each is logged in the
   run note with its old value, so it can be reversed, and nothing is sent or deleted.
4. Schedule the runs (below).

## Scheduling the runs

| Run | When | Prompt |
|---|---|---|
| Open day | Mon–Fri, morning | `Run sales-operations, run type open day.` |
| Close day | Mon–Fri, late afternoon | `Run sales-operations, run type close day.` |
| Weekly review and plan | Saturday and Sunday, morning (the first that runs writes it) | `Run sales-operations, run type weekly review.` |

- **Claude Desktop or Cowork scheduled tasks** load skills, not agent files: paste the prompt above into the task; the skill
  carries the same contract as the agent.
- **Claude Code from a scheduler** (cron, launchd): `claude -p --agent meaningfy-sales:sales-agent
  "close day"`, following the scheduler pattern of the `vault-setup` skill
  (`references/scheduler.md`).

## Your day and your week

There is **one note per working day**. The morning run writes it as your plan: it first re-checks
yesterday's open items in Odoo and mail and drops what is already done, then lists, deal by deal,
whom to talk to, whom to answer and whom to chase. The evening run completes the same note as the
day's record: what happened is written to Odoo, and every deal touched today gets a dated next
step, so none goes stale.

Below the plan, the **attention list** names every item that needs attention, ranked P1 (today),
P2 (this week) and P3 (grooming), each with its count and the change since yesterday: you see the
backlog shrink or pile up. The **weekly review and plan** sets next week's 3–5 sales outcomes, the
focus deals and your capacity (actions per day); each day plans only that many actions from the
focus deals and urgent items, and keeps the rest collapsed under *Later*. Change the plan with
`Owner:` lines in the weekly note.

## Answering the agent

Each run note opens with **Decisions needed**: one decision card per question, soonest deadline
first. Write your answer after the card's `Answer:` (the option letter, `yes`, or `edit: …`). Lines
starting `Owner:` are read too; `Owner: resume` clears a HALT. The next run applies your answers and
marks them applied. To close a deal, just say so: `Owner: Acme Data is lost` (or won) is your
approval; a lost reason you do not give is taken from the evidence and logged.

## What it will not do, and the risks that remain

The agent never sends mail, deletes or merges records, marks a deal won or lost without your word, or imports in bulk:
each comes to you as a card. It never edits a skill; a rule that went wrong comes to you as issue
text to file in skillery.

- **Enforced by the tools:** Odoo `unlink` and `import_records` are denied to the agent on Claude Code.
- **Enforced by the rules only:** mail send and delete (the Google Workspace tool names are not
  fixed). The write
  policy's never-tier and the auditor's HALT cover them.
- **Accepted:** the agent uses your own accounts, so a change it did not log cannot be told from
  yours (it is listed as "unattributed"); your answers in a run note are unauthenticated text.
