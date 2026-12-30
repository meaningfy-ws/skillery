---
name: development-style
description: 'Use to choose a repository''s development style at setup (engineered, prototype-first, low-code) or at its promotion gate: "can we build from this prototype?", "promote it", "record the fate decision". Not for the assurance tier (assurance-profile) or the story and screens (product-discovery).'
license: Apache 2.0
metadata:
  purpose: software-development
  area: coding
  subject: spec-driven
  type: methodology
  stage: shape
  maturity: experimental
---

# Development style

Unguided, an agent runs every project through one lifecycle, or lets a prototype become the product
with no decision. A repository takes one style, and only the promotion gate ends or changes it.

## Quick Start

"Our team lead wants to steer a prototype with you and find out what we need." Ask the style
questions, propose `prototype-first`, record it on their yes. Later, "now build it": no fate
decision is recorded, so ask for it and build nothing.

## Layers and styles

**Discovery** settles what to build with a business user. **Realisation** builds and keeps it,
either as **engineered realisation** (code, under the engineered rules) or as **platform
realisation** (configuration on a low-code platform).

| Style | Path |
|---|---|
| `engineered` (default) | engineered realisation |
| `prototype-first` | discovery, then the promotion gate |
| `low-code` | discovery, then platform realisation, then re-assessment |

The medium the user looks at is a property of discovery, never a further style. A product with a
low-code front and an engineered backend is two repositories. Each realisation states its evidence
in the terms of `test-strategy`: other evidence, never less quality.

## The data

The files in `assets/` are tab-separated and are the only home of these facts; read them, never
copy their rows.

| File | What to read in it |
|---|---|
| [`styles.tsv`](assets/styles.tsv) | each style's blocks, in order, and its default assurance tier |
| [`phases.tsv`](assets/phases.tsv) | each block's phases and the owner of each |
| [`questions.tsv`](assets/questions.tsv) | the style questions; the yes of lowest rank wins, all no gives `engineered` |
| [`gate.tsv`](assets/gate.tsv) | the outcomes each style's gate can give and the style after each |
| [`within.tsv`](assets/within.tsv) | the phases a style does inside another phase, never as a next step |

## Rules

- **Choosing.** Ask the questions, propose the style, and record it only on the person's yes. List
  its phases, each with its owner or marked planned. `project-setup` asks and writes the record at
  setup.
- **One owner per phase.** Follow the skill the phase names; its rules are not repeated here.
  The discovery phases story to screens run as one session led by `product-discovery`; each phase's
  owner still gives the form and checks of its record.
- **Planned phases.** Say that no skill owns the phase yet, and stop. Improvise no method.
  The workflow prototype phase applies only when a process to automate is built; otherwise skip it, with no stop.
- **Order in `low-code`.** Screens and workflows are built and approved one by one on the platform,
  inside the phase `within.tsv` names, under the `product-discovery` skill's *Rules* and *On approval*,
  with no `prototype/` folder and no fate question.
- **Status in `low-code`.** Every message that waits for the person ends with the block that
  `python3 scripts/progress.py show` prints (run it from this skill's folder with `--root <repository>`,
  before the command); never compose it. Record each phase as work reaches it with
  `set <block>/<n>`, adding `--skip <block>/<n>` for one that does not apply. After a drift check
  that exits 1, add "the platform has changes not yet in git".
- **Tier.** The style gives the default tier. A Critical repository takes `engineered` unless a
  decision id says otherwise. Tiers are `assurance-profile`'s.
- **Code from discovery** enters engineered realisation only through a recorded promotion; what is
  kept follows the engineered rules from then on.

### The record

The `style` key and the `[[gate]]` entries of `skillery-conf.toml`, at the repository root
(`development-style.toml` in a repository not yet moved). No file, or no `style` key, reads as
`engineered`: write the key only for `prototype-first` or `low-code`. A setup as `engineered` writes
no entry, unless it has a decision id; entries stay when the style returns to the default. A
promoted repository:

```toml
[[gate]]
outcome = "setup"
to = "prototype-first"
date = 2026-01-12

[[gate]]
outcome = "promote"
to = "engineered"
date = 2026-02-03
decision = "DEC-4"
content_approved_by = "<business user>"
promotion_approved_by = "<technical owner>"
```

The style equals the last `to`. The first entry is `setup`; every later one has a decision id.
Append entries, never rewrite one.

### The promotion gate

Every passage takes a decision id and appends a gate entry.

**`prototype-first`: the fate decision.** `discard` deletes the prototype and keeps the story;
`drop` deletes it and records why, with no shaping; `promote` takes what was approved into
engineered realisation. Asked to build before it is recorded: ask for it, build nothing. With no
prototype yet, ask what the tool is for and stay in discovery. Only `promote` opens the way to a
build. Never offer to skip the prototype or to change the style so as to build: a decision id alone
does neither.

A promotion needs two approvals, both named in the entry: the business user approves the content,
the technical owner approves the promotion. One person may hold both roles. With one missing,
nothing changes. A repository that still has the two old files is moved first, by the upgrade steps of
`project-setup` (`references/modernizing-existing-projects.md`). On promotion:

1. Hand over the seed in `product-discovery`'s seed form; the gate has no form of its own.
2. Append the entry, remove the `style` line from the settings and keep the entries, and remove the
   style line from `AGENTS.md`.
3. Raise the assurance tier to the new style's default: delete a written `tier` line, and name the
   new tier in the tier line of `AGENTS.md`. A higher tier stays (`assurance-profile`).
4. Re-run `project-setup`'s scaffold, keeping existing files, and apply its warnings about them. The
   commit message holds, for each file `check-integrity` reports, a line with the promotion's
   decision id and the file's whole path.

**`low-code`: the re-assessment**, at the second EPIC, the first dependant and the first
deployment: `harden`, `hand-over` or `carry-on`. A part handed over to engineered realisation goes
to a second repository; this one stays `low-code`. The decision of a `harden` names the parts it
covers, for example workflows, access rights and stored data, and the checks it adds. They hold for a
change to those parts only; every other change, such as a label on a page, needs the change cycle of
`platform-realisation` and the end-to-end checks of `ui-testing`, no more. If the decision names no
parts, ask the owner once and record the answer in it.

## Before you hand over

| Question | If not | Action |
|---|---|---|
| Did the person say yes to the style? | it is only a proposal | write nothing |
| Does the style equal the last `to`? | a change without a decision | restore it, or pass the gate |
| Does a `promote` entry name both approvals? | nothing was promoted | restore the style and ask |
| Is the phase at hand owned by a skill? | it is planned | say so and stop |

## Boundary & Related Skills

**Owns:** the two layers, the three styles, their phases and owners as data, the style questions,
the record's keys, the status block and the promotion gate.
**Delegates:** setup, the interview, the scaffold and the record's writing → `project-setup`; tiers
→ `assurance-profile`; story, screens and the seed form → `product-discovery`; each other phase →
the skill `phases.tsv` names.
**Related:** `test-strategy` (what proves each realisation), `architecture`, `epic-planning`,
`epic-delivery`.
