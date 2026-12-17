---
name: technical-writing
description: Write clear documentation, explanations, summaries and docstrings, in AsciiDoc/Antora or Markdown, with a light clarity check. Trigger on "document this", "write docs/README", "explain how X works", "add docstrings", "summarise this module". Not for explainer craft (explanatory-writing).
license: Apache 2.0
metadata:
  purpose: content
  area: cross-cutting
  subject: generic
  type: methodology
  stage: any
  maturity: stable
---

# Technical Writing

## Overview

Clear, concise documentation, explanations, and summaries. Aligns with the project's
established terminology (read `MEMORY.md` and existing docs first).

## Quick Start

The docs stage of an EPIC that changed an installation step (the plugin is now added from a new
source).

1. **Load** `technical-writing` and follow *The documentation workflow* below. In a change, the
   evidence goes to `openspec/changes/<id>/evidence/`.
2. **Inventory.** The EPIC's proposal names what changed (here, the old add command and the new
   one). Search the docs for the old one; every page that names it is owed. Write `evidence/docs-owed.md`:

   | Page | Owed | Type | Check |
   |---|---|---|---|
   | `docs/install.md` | The new add command | How-to | Cold reader |
   | `README.md` | The entry-point link | Reference | Clarity check |

3. **Write.** Run the new command once in a scratch environment (step 4), then fix the how-to's step with it and the version of the
   tool it runs on (its `--version`). Fix the README link.
4. **Verify.** Run the page's commands in a scratch environment (a fresh container or config, so
   nothing already installed helps), then the project's docs gate (named in its `AGENTS.md`
   *Checks* block). Both must pass; fix and re-run a failure. Then Vale.
5. **Cold-read** the how-to (*The cold reader* below): brief a fresh agent with only the draft page
   and "carry it out". In `evidence/cold-read.md`, one row per step: what it did, where it got
   stuck, the fix. Read again until nothing is stuck.
6. **Publish.** Open one PR with the pages and both evidence files; the gate's output goes in the
   PR description.

Output: one PR; every row of `docs-owed.md` written, the docs gate green, a cold read with no
stuck point.

## What you produce

- **Code explanations** for onboarding/knowledge transfer (suggest a stronger model for deep
  architectural analysis).
- **Summaries** of modules, epics, or areas.
- **Docstrings** — Google style unless the project uses another convention (check existing code).
- **Documentation pages** — AsciiDoc (Antora) or Markdown for `docs/`.
- **README updates.**

## Clarity check (apply to everything you write)

Apply the **lightweight clarity check owned by `clarity-gate`**
(actionable · current · specific references · single-source). It is defined there; this skill
*applies* it to prose and does not restate the criteria. The full gate (for specs) also
lives in `clarity-gate`.

## The cold reader (task-oriented pages: how-to, tutorial, installation manual)

Running a page's snippets verifies that they work. The cold reader validates that a reader can use
the page. Give a fresh agent only the page (the draft, before it is published), with no other
context, and have it carry out what the page says. Where it gets stuck, fix the page. When it runs in a delivery is
`epic-delivery`'s.

## The documentation workflow

The workflow is the file [`assets/workflows/documentation.workflow.json`](assets/workflows/documentation.workflow.json);
loading this skill starts it. When it runs in a delivery, and the load order, are `epic-delivery`'s
(`references/stage-loop.md`). It also runs on demand, without a change. It ends in one PR.

| Phase | What happens | Evidence |
|---|---|---|
| inventory | List the pages owed (missing, false, stale): page, owed, type, check | `evidence/docs-owed.md` |
| write | Write them; architecture pages go through `architecture`'s method | the pages |
| verify | Run the snippets, the project's docs gate and Vale | the gate's output and Vale's findings, in the PR description |
| cold-read | Run the cold reader on the task-oriented pages | `evidence/cold-read.md` |
| publish | Scrub the changed pages, then open the PR | the PR |

The adversarial read (`adversarial-reader`, as a maintainer who knows what the change altered) runs once, at the exit of `write`, on the written pages, against the criteria of `inventory` and `write`; inputs: `docs-owed.md`, the change's decisions, the docs folder (`guardrails` `references/adversarial-reader.md` §7).

Read `references/docs-checks.md` when you run `inventory`, `verify` or `publish`: it adds the
old-wording search, the planted bad page and the scrub. At `verify`, run Vale as the Vale paragraph
of the project's `.quality/README.md` (fetched from skillery's `quality/`) says and list its findings in the PR description.

- **Documents covered:** the manuals (user, installation, developer) and the architecture pages.
- **Architecture pages:** the ADR-status rule is `architecture`'s; link each ADR to the change that
  implemented it.
- **Which check a page gets:** see the cold reader section; other pages get the lightweight clarity
  check.

## Writing style

External skills help here; `skill-orchestration` names them, when to use them and the Meaningfy rule that wins.

- Direct language, no fluff. Prefer tables and lists over long prose.
- Reuse before writing: summarise what a specification of record states and link to it, never
  restate its requirements; keep passages that already explain well and polish them for coherence
  rather than rewrite them; strengthen the project's existing example rather than invent a second.
- Code examples where they clarify; file:line references when explaining code.
- AsciiDoc: follow Antora conventions (`docs/antora.yml`, `docs/antora-playbook.yml`).
- Markdown: standard GitHub-flavored.

### Explanation sub-mode

The defaults above suit Reference and How-to docs. When the page is a Diátaxis **Explanation** (an
explainer, a "how X works" narrative, broad-audience teaching prose), borrow the texture craft from
`explanatory-writing` — one controlling metaphor, a concrete
example beside every abstract claim, self-answered question pivots. The terse/tables default still
governs Reference and How-to output.

## Boundary & Related Skills

**Owns:** documentation, explanations, summaries, docstrings, the documentation workflow (docs stage) and the cold reader. **Does NOT** plan (`epic-planning`),
run the full clarity gate (`clarity-gate`), or write/modify production code or tests.
**Related:** `clarity-gate` (full gate), `epic-planning`, `epic-delivery` (order of the docs stage, when the cold reader runs), `architecture` (method for C4 and ADR pages), `explanatory-writing` (Explanation-quadrant texture), `writing-antipatterns` (genre-conditional failure modes for Tutorial/How-to/Reference), `executive-communication` (answer-first structure when a document carries a recommendation).

Answers `VAL, VER, ADQ, ROB, CLR, RSK` in `test-strategy`'s matrix (`references/documentation.md`, `references/generic-writing.md`).
