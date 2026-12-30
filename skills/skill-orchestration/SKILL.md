---
name: skill-orchestration
description: "Load before answering which skill to use, and whenever a non-Meaningfy skill is used: only it names the owner and the Meaningfy rule that wins. Triggers: \"which skill for\", \"is there a skill for\". Not for the work itself, planning or feedback."
license: Apache 2.0
metadata:
  purpose: knowledge
  area: cross-cutting
  subject: generic
  type: methodology
  stage: any
  maturity: experimental
---

# Skill orchestration

One router for one question: which skill serves this goal. For a goal it names the Meaningfy skill
that owns the work, the external skill that may help, when and how to use it, and the Meaningfy
preference that wins over it. The external skills are method books from Meaningfy's forks. They
inform; the Meaningfy skill decides.

Do not load it to do the work: the owning skill does that and points here only where external help
applies.

## Quick Start

Goal: "which skill for preparing a negotiation?"

1. It is selling, so open the sales reference.
2. The row names `sales-conversations` (owns the meeting plan) and the external `negotiation`
   (before the call, for listening, labels and calibrated questions, never for price moves).
3. The preference that wins: no discount, and the offering document sets the price. Say so if the
   external advice leads to a concession.
4. If `negotiation` is not in your list of available skills, it is not installed: name it and give its command from `assets/install.md`. If the
   owner declines, say you continue without it, with `sales-conversations` alone.

## Routing

1. Name the goal in one sentence.
2. Open the reference of the bundle that owns it, and take the row whose goal fits. A goal that
   spans bundles takes a row from each.
3. Load the Meaningfy skill of column 2 first: it owns the work. Then use the external help of
   column 3 as written there, and apply the preference of column 4.
4. A row with no external help means the Meaningfy skill alone.

- Read `references/meaningfy-core.md` when the goal is writing, documentation, voice, an executive message, git, guardrails, rules, testing or debugging: it adds the rows for that bundle.
- Read `references/meaningfy-consulting.md` when the goal is advising, strategy, a decision or managing a team: it adds the rows for that bundle.
- Read `references/meaningfy-sales.md` when the goal is selling, positioning or marketing: it adds the rows for that bundle.
- Read `references/meaningfy-architecture.md` when the goal is system design, domain or schema modelling: it adds the rows for that bundle.
- Read `references/meaningfy-building.md` when the goal is planning, writing, reviewing or releasing code: it adds the rows for that bundle.
- Read `references/meaningfy-devops.md` when the goal is servers, stacks, monitoring or secrets: it adds the rows for that bundle.

A goal in the owner's Obsidian vault belongs to the `vault-*` skills of the plugin `vaultsmith`: take
the one whose description fits.

Only the person can start `vault-setup`, `vault-daily`, `vault-promote` and `vault-tidy`, so they are
never among your available skills. If `vault-conventions` is listed there, whichever plugin it comes
from, these four are installed too: when the goal needs one, tell the person to type it, for example
`/vault-tidy`, and do not offer to install the vault skills.

If the goal needs a vault skill and `vault-conventions` is not among your available skills, the vault
skills are not installed: they are in the plugin `vaultsmith`, whose repository is private. Say so
once, offer no install, go on without them and say what is lost: the skills for a vault goal.

The same holds for the skills in column 2 of the sales and consulting references. If the one a row
names is not among your available skills, it is not installed: it is in the plugin `meaningfy-sales`
or `meaningfy-consulting` of the marketplace `vaultsmith`, whose repository is private. Say so once,
offer no install, go on with the external skill and the overrides below, and say what is lost: the
owner's method for that goal.

## Overrides

With an external skill loaded, these Meaningfy preferences win. Where its advice conflicts, set the
advice aside and say which preference applies.

- **Selling.** No discount: a concession is scope, timing or a reference role, never money.
  Qualification uses our scheme
  (`sales-qualification`), outreach our rules (`sales-conversations`). A guarantee comes only after
  the owner's yes.
- **Price.** An offering document sets the price, or the owner for a bespoke offer; `estimation`
  gives effort only. An external skill may inform how an offering is
  designed or a conversation is prepared, and never sets or changes a price. No row here names a
  price, a package or a term.
- **Pressure and persuasion.** The selling method of `sales-conversations` wins: no pressure, no
  invented urgency or scarcity, no leverage, no flattery or mirroring in writing, and no
  persuasion in binding text or a public tender.
- **Honest claims.** `meaningfy-voice` wins: no spin and no overclaiming. Every figure is the
  client's own or published with its source. Give ranges, not one confident number.
- **Free work.** Presale is the only free stage. A free audit, diagnostic or pilot is a paid
  stage of the package in hand (`semantic-consulting-coach`).
- **Offer shape.** Offers come from the services catalogue: one recommended option with at most one
  fallback (`proposal-writing`, `sales-qualification`). No decoy tiers, no anchors.
- **People's data and gifts.** The personal-details and Odoo rules of `sales-accounts` and
  `sales-qualification` win: only what a person shared or published, no bought lists, no gifts to a
  buyer under procurement rules. Drafts only, never sent by the agent.
- **Voice.** `meaningfy-voice` is the only voice; an external brand voice or casual tone is not used.
- **Documentation.** Meaningfy's voice is the style: British spelling, no em dash, no contractions
  in binding text, checked by Vale in the `verify` phase of `technical-writing`. The external
  documentation skill is guidance only. `technical-writing` wins on workflow, Diátaxis page types
  and format (AsciiDoc/Antora or GitHub-flavoured Markdown). The changelog comes from Conventional
  Commits through release-please (`meaningfy-release`).
- **Structure and size.** `cosmic-python` wins on layering, folder names, where interfaces live,
  the services layer, adapters, the `core` component, models without I/O, validation at the
  boundary, function size and the extraction threshold. The book sets inform design reasoning only.
  A generic repository base is allowed, whatever the books advise.
- **Enterprise patterns.** Fowler's Patterns of Enterprise Application Architecture is loaded on
  demand only, never beside Evans's Domain-Driven Design as equal guidance.
- **Citing.** Cite a book by title and author (for example Never Split the Difference, Chris Voss),
  never by the fork's links.

Guidance with no override: `good-strategy-bad-strategy`, `high-output-management` and
`made-to-stick` may shape executive writing and strategy reasoning. For marketing and management no
house rule exists yet: the external skill is used as it is.

## A missing external skill

When a row routes to an external skill, check your list of available skills. If it is not there, it
is not installed: say so before you continue, name it, give its install command from
`assets/install.md` and offer to install it. If the owner declines, say you continue without it and do the work
with the Meaningfy skill.

## Boundary & Related Skills

**Owns:** the routing of a goal to the Meaningfy and external skills that serve it, and the
preferences that win over external advice.
**Delegates:** the work itself → the skill each row names; reporting a skill problem →
`skillery-feedback`.
**Related:** `sales-conversations`, `technical-writing`, `semantic-consulting-coach`,
`epic-planning`, `guardrails`, `meaningfy-voice`, `cosmic-python`.
