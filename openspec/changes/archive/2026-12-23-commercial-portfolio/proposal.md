# EPIC: A commercial portfolio of packages

**Absorbs (2026-12-17, owner):** the roadmap rows `commercial-opponents` (opponents for estimation, Meaningfy's side of proposals, contract reads per party; sales and contract gates) and `decision-package-method` (a consulting workflow with lead and opponent). Neither was shaped. A merge is a cut: the planner takes only what fits this EPIC's contract and appetite. Owner, 2026-12-22: the merge stands; the opponent placeholders stay here as deferred todos (`tasks.md`). Nothing else is taken from either row (assumed).

**Parents:** the archived EPIC `define-blc-engagement-model`, whose engagement model this change generalises from one package to many, and the durable specs `engagement-model` and `sales-method-ownership`.

## Why

Meaningfy sells more than one commercial package, and will sell more: one for SMEs in the
Luxembourg market, one for corporations in the EU market, one for life sciences, and others. The
skills that coach, frame and produce a sale today carry **one** package's specifics as if they were
the company's only offer: the stages, the Proof of Value's 4–6 weeks and safeguards, the Decision
Package as its deliverable, the fixed-frame SoW. An agent writing a proposal for a life-sciences
client would describe the wrong offer, with no way to know.

Packages also change often (prices, perks, nuances), and the people who maintain them work in
documents, not in a git repository.

## Appetite

**LARGE.** Several related capabilities move: a package structure and the company's general
commercial rules, kept in skillery; packages kept as documents outside git; and three skills
(`semantic-consulting-coach`, `proposal-writing`, `decision-package`) revised so that they read a
package instead of carrying one. If the work starts to price deals automatically, change the CRM,
build a store for the packages, or need a package the owner has not supplied, it has overrun this
appetite.

## Kind

general

## Solution outline

- **Two layers.**
  - **General commercial rules**, true for every package: how presale, the sale and the offering
    work at Meaningfy. They stay in skillery, in the skills that own them.
  - **Packages**, each with its own nuances, prices and perks. They live as documents outside git,
    where the owner keeps them (Google Drive, Confluence or elsewhere, decided later).
- **One package structure, light and growing.** skillery holds a package template: a short list of
  fields every package document fills in. It holds the shape, never a package's
  prices or terms. The fields are expected to change as real packages arrive.
- **The user gives the context; the skill fetches the package.** The user says whom the work is for
  and what is being sold or proposed. The skill asks where the packages live if it does not know,
  reads the matching package document through the connector available in the session, and checks it
  against the template, naming any missing field rather than inventing it.
- **Skills read a package; they do not carry one.** `semantic-consulting-coach` coaches,
  `proposal-writing` frames the offer, `decision-package` produces a decision deliverable when the
  package calls for one. Their method stays theirs; the commercial facts come from the document.
- **Today's package becomes a document.** What is general stays in `engagement-lifecycle.md` as a
  rule; what belongs to this package goes to the owner as its first package document. That the
  template holds more than one package is shown on placeholder packages (DEC-16).
- **Outcome:** for any client, the agent works from the package the user names and the general
  rules, and states the source of every commercial fact it uses.

## The package template

Twelve fields, enough to write a proposal from and no more. Delivered; the field list is only in
`skills/semantic-consulting-coach/assets/offering-template.md` (INV-2).

## Key decisions

The owner's except DEC-7 and DEC-8 (proposed); dates in `evidence/decisions-log.md`.

- **DEC-1** Meaningfy has several commercial packages and structures, maintained as a whole and
  evolving. `proposal-writing`, `semantic-consulting-coach` and `decision-package` are revised so
  that they do not capture only one package.
- **DEC-2** Today's position does not change while this is built: presale is the only free stage,
  and the latest vocabulary stands.
- **DEC-3** Packages do not live in skillery (DEC-9). Where they live (Google Drive, Confluence or
  elsewhere) is decided later; the skill asks where they are.
- **DEC-4** There are general rules for presale, the sale and the offering, and each package has its
  own nuances, prices and perks. The general rules are written once; the nuances live in the
  package.
- **DEC-5** The user provides the context: whom the work addresses and what is being sold or
  proposed. The skill does not choose the package.
- **DEC-6** Who maintains the packages is outside this change; they are simply available somewhere.
  Whether a package has a decision deliverable is decided per package.
- **DEC-7** skillery holds the package template and the general rules, never a package's prices or
  terms. Not: no template at all (every package would differ, and the skill could not tell a
  missing price from a free stage).
- **DEC-8** Building blocks stay one shared services catalogue in skillery; a package names the
  blocks it sells instead of describing them.
- **DEC-9** Commercial offerings are prepared, structured and groomed descriptions, each holding its
  whole context, and are the seed of any discussion and any sale. They live in their own repository
  or in Drive folders, as contracts live in their own repository for the legal skills; the skills
  stay generic and operate on that place. Not: offerings kept only as loose documents.
- **DEC-10** The offering document sets the price. An external pricing or offer skill may inform how
  an offering is designed; it never sets or changes a price, and no skill discounts one. The
  orchestrator states this as an override (`orchestrate-external-skills` DEC-7 and DEC-19).
- **DEC-11** This EPIC shares the sales skills, the coach and the spec `sales-method-ownership` with
  `orchestrate-external-skills`; DEC-12 says who owns what.
- **DEC-12** No fixed order with `orchestrate-external-skills`, archived on 2026-12-13. So: this
  EPIC owns the package text (general rules, package facts, package wording) and leaves that EPIC's
  pointer lines to external skills as they are.
- **DEC-13** The sales agent's offer catalogue becomes the portfolio index (offer, package, where
  its document lives, status) and holds no price ranges. Because: two price sources would
  contradict DEC-10.
- **DEC-14** A package's own pricing basis wins; the effort-based frame of
  `orchestrate-external-skills` applies only to `estimation`'s numbers. A bespoke offer gets its
  effort from `estimation`, its price from the owner, and is marked "no package". An offering is
  not linked to Odoo accounts or contacts in this EPIC.
- **DEC-15** The remaining stages are refreshed and re-gated, and the EPIC is resumed (owner,
  2026-12-22). So: the rest of stage 3 is built now. (Its wait on the Luxembourg SME package is
  lifted by DEC-16.)
- **DEC-16** The actual portfolio is not part of the skills (owner, 2026-12-22). Where the packages
  live is configured on each installation, so that the same skills serve any commercial offer; the
  place is the installation's offer catalogue (assumed: the existing `offer_catalogue` note, no new
  mechanism). So: stage 4 states this and runs on placeholder packages; the runs on real packages
  are the owner's, after he installs the skills, outside this EPIC. Not: a real package as an
  input of this change.

## Rabbit-holes

- **Over-modelling.** The template must fit the packages the owner supplies, starting with two.
  Twelve fields is the starting point, not a schema to enforce.
- **Chasing every stage name.** Only text that advises, frames or writes an offer changes (D-6);
  the practice docs and the Odoo pipelines keep today's names.
- **Connectors.** Reading a Drive or Confluence document depends on the connector in the session.
  The skill must work from a pasted or exported document too.
- **Estimation.** `estimation` prices effort; a package states a price. Keep the two apart.

## No-gos

- No package, price or term committed to skillery (it is a public repository).
- No store, sync or database for packages.
- No automatic pricing or quoting engine, and no change to Odoo or the sales pipelines.
- No package invented by the agent: every package comes from the owner.
- No change to today's position while this is built (DEC-2).
- No skill per package.

---

## What Changes

- Delivered (PRs #593, #605, #780, #861, #889, #901): the template, the general rules, the three
  skills reading a package, the catalogue as the portfolio index; `build-lifecycle.md`, the coach,
  the sales skills, the sales workflow and the `proposal-writer` agent take stage names and price
  from the package document; two placeholder packages prove it.
- Not delivered: the opponent placeholders (roadmap row `commercial-opponents`, D-28); no run on a
  real package (DEC-16); the minor review findings of issue #862.

## Capabilities

### New Capabilities

- `commercial-portfolio`: the package template, the general rules, and how skills read a package.

### Modified Capabilities

- `engagement-model`, `sales-method-ownership`, `build-lifecycle` and
  `sales-pipeline-custodianship`: deltas in `specs/`, per D-6.

## Impact

- Skills of `meaningfy-consulting` and `meaningfy-sales` and one agent changed; `contract-practice`
  only in the name its workflow gives its missing opponents.
- Sessions need access to wherever the packages live, or a pasted package; without one, the skill
  says so and asks.
