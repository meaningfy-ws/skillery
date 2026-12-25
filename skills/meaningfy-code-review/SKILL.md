---
name: meaningfy-code-review
description: "The Meaningfy pre-PR review: its modes, lenses and dispatch contract, and a catalogue-complete procedure over the cosmic-python region each lens owns. Trigger on 'pre-PR review', 'review against cosmic-python layers', 'review lenses'."
license: Apache 2.0
metadata:
  purpose: software-development
  area: coding
  subject: python
  type: practice
  stage: verify
  maturity: stable
---

# Meaningfy Code-Review

## Overview

The **criteria, modes and dispatch contract** for a Meaningfy pre-PR review: *how to run it* (three
lenses, each its own run or grouped), *the procedure* (diff-driven, over the region each lens owns)
and *how to report*. The read-only standalone *run* is performed by the external `code-review`
command or the `code-reviewer` agent wrapper (which loads this skill). If `code-review` is not
installed, offer to install it (`dependencies.yaml`); if the person declines, say that you work
without it: the main thread dispatches the lenses, no one-command run. The review **criteria are the
`cosmic-python` catalogue itself**: this skill scopes and sequences it, it does not restate it.

External skills help here; `skill-orchestration` names them, when to use them and the Meaningfy rule that wins.

## Review modes

A review has **two modes**. The analysis is always isolated from implementation context.

- **Standalone (default)**: the read-only analysis, one subagent run per lens, in parallel:
  `correctness` and `design`, and `security` as a third run when the caller names a security
  surface or a recorded risk. The reports are aggregated into one prioritised report. No dialogue.
- **Interactive**: entered when the developer starts discussing the PR code or the returned findings.
  It runs in the **main thread** over the *aggregated* findings; the reviewer explains findings,
  weighs trade-offs against the cited principles and co-designs fixes. It stays **read-only**:
  accepted fixes are applied later by the `implementer`.

**Always-subagent rule.** The review *analysis* MUST run as subagent execution(s), isolated from the
implementation context, never inline. Only the aggregation and the interactive discussion happen in
the main thread.

### Dispatch contract (standalone)

- The **dispatcher** is the caller (the main thread, or the external `code-review` command), because
  the read-only `code-reviewer` agent cannot spawn subagents. It launches the runs and aggregates.
- Each subagent receives **only its lens id or group plus the review context**: the diff, the
  EPIC/specs, the Gherkin, the stage's gate report, the static checks that passed (the skip list),
  and the lead's impact result where the brief has one. Never the implementation session history.
- A single lens is one run. The group `correctness`+`design` is one run reporting per lens id; inside
  an EPIC it is the stage's review set, and the review set of each appetite is the `reviews` of
  `epic-delivery`'s workflow file (the rule is there). No lens changes what it checks when grouped.
- The **deep review** is three single runs, `correctness`, `design` and `security`. The caller asks
  for it only from LARGE up and on a recorded risk: a `RISK-` row of the PLAN that names the stage
  or its files, or a decision under `## Delivery decisions` in `evidence/decisions-log.md`, cited in the brief. A
  MEDIUM change with a recorded risk keeps its set, the risk named as a focus, and the review says
  that the deep review applies from LARGE up.
- One run of all three lenses is refused. The five single lenses of the earlier version are gone:
  a request for them is refused and answered with the map in `agents/code-reviewer.md`.
- Where a workflow entry has `ux`, an optional UX lens runs when screens changed: usability and
  accessibility of the changed screens. It is review only; designing screens is the UX designer's job.

### Lenses

Three lenses. Each is a **region of the `cosmic-python` standard and of `design-by-contract`'s entries**, anchored to existing catalogue
ids; no new ids are minted here, and together the regions cover the entries no gating check fully enforces, and the SKILL contract.

| Lens | Region it owns; the examples are not a limit |
|------|----------------------------------------------|
| **`correctness` · Specs, tests and docs** | conformance to the EPIC **requirements/specs** (not the plan): acceptance criteria, edge and error scenarios, no undocumented divergence; **and** the `cosmic-python` testing contract (the per-layer test table in §"Rules", `BP-COVERAGE-PER-LAYER`, the testing checklist, Gherkin step definitions); **and** doc agreement: every page the diff changed, or that names a changed symbol, command, phase or file, agrees with the code. A test that repeats an equivalence class, or proves again at a higher tier what a lower one proves, is a Warning citing the testing checklist. **Property quality**: a property a plausible wrong implementation also passes is a finding. **Traceability**, from a MEDIUM EPIC up: each brief item, `DEC-` and spec scenario of the stage has a change and a test in the diff; a missing one is a finding. Below MEDIUM nothing changes. |
| **`design` · Architecture, principles, fit** | the structural contract: the four layers and the dependency law, `BP-ABC-INTERFACES`, `BP-INJECT-ADAPTERS`, `CC-DIP`, and the structural anti-patterns (`AP-IO-IN-MODELS`, `AP-LOGIC-IN-EDGES`, `AP-PARALLEL-LAYOUTS`, cycles); each touched ADR's Confirmation (by its tool where one exists, by reading where not; an automatable one that is not automated is a finding); any workaround of one of our own libraries; the clean-code and SOLID entries (`CC-*`) and the within-unit best practices and anti-patterns (`BP-DOMAIN-REVEALING-NAMES`, `BP-STRICT-BASE-MODEL`, `BP-CONSTANTS-ENUMS`, `BP-EXCEPTIONS-MODULE`, `AP-FREESTR-ANYLAYER`, `AP-DICT-AS-MODEL`, `AP-EXCEPTIONS-EMBEDDED`); contract placement (`BP-CONTRACT-AT-PORT`, `BP-INVARIANT-IN-MODEL`, `BP-COMMAND-QUERY`, `AP-CONTRACT-WEAKENED`; a precondition its own body checks again); the reuse principles (`PR-SURVEY-FIRST`, `PR-REUSE-COMPACT`, `PR-SSOT-DRY`) and the duplication anti-patterns (`AP-DUP-CONST`, `AP-MISPLACED-SHARED-INFRA`, `AP-OVER-FRAGMENTATION`, `AP-VERBATIM-EXTERNAL`): a new abstraction or a duplicate where an existing one would have served is a finding; **plus** the fit and refactoring investigation of new and touched code, recommendations only, each candidate with its blast radius from the brief. |
| **`security` · Security and safety** | secrets and credentials, injection (command, SQL, XSS), the OWASP top 10, `BP-VALIDATE-AT-BOUNDARY`, `AP-DUP-VALIDATION`, sensitive-data handling per `guardrails`, and `AP-SPARQL-FROM-STRINGS`, which a passed Semgrep check does not excuse because it sees only f-strings. |

**Where a finding lands.** `correctness` is the only lens that judges against the requirements and
specs; the others judge the code against principles whatever the requirements say. Validation at a
boundary is `security`'s; a misplaced import, a magic string and a duplicated sibling are `design`'s.

## Review procedure (per run)

The region is the checklist, and it survives catalogue growth. Every run follows four steps:

1. **Scope in.** Open the lens's region of the catalogue and the matching `cosmic-python` SKILL
   sections. Take the brief's skip list: do not report an entry that a listed static check enforces
   and that passed in the gate report. Give the time to what no check enforces.
2. **Gather.** Read the diff (new and touched code), the specs and the covering Gherkin.
   `correctness` also reads the stage's gate report instead of running the suite, and applies the T1
   consistency checks to it (the count against the tests added; exit 0 with failures listed; a file
   type with no gate); a mismatch, a missing or a red run is a finding. Outside an EPIC the caller
   supplies the gate report, or `correctness` runs the project's full gates. Take the upstream
   impact result from the brief, flag HIGH/CRITICAL and run no GitNexus tool; with no result in the
   brief, say the blast radius was not computed and go on.
3. **Look for defects.** Look in what the diff changed and cite a catalogue id where one applies,
   reading up the nearest entry for a defect no id names. The region decides which findings are
   yours; you do not walk every entry one by one. Stay silent where nothing is wrong. Finish with
   the `cosmic-python` "Before you hand over" check.
4. **Emit.** Report by priority, per lens id (below). `design` also proposes how new and touched
   code could fit better: **recommendations only, the review never edits code**.

## Output format

Each run reports its own findings; a standalone review aggregates the runs into one report. Tag each
finding with its **lens id**, also in a grouped run, with **file:line**, **what**, **why** (the
principle id) and **how to fix**:

- **Critical**: breaks functionality, security or architecture boundaries; must fix before merge.
  Every Critical is reported in full.
- **Warnings**: quality issues, missing non-critical coverage, naming. At most five per lens, one
  line each, the most serious first; say how many were left out, per lens.
- **Suggestions**: none, unless the brief asks for refactoring (`design`'s recommendations, with
  blast radius).

The cap is lifted when the brief says that the EPIC fixes every accepted finding. A grouped run writes
one result line per lens id, with the fields `epic-delivery` defines.

**Calibrating Critical**, one example per lens: `security`, a guard that fails open; `correctness`,
behaviour that diverges from a spec scenario, an acceptance scenario with no test, or a page that
states wrong behaviour; `design`, a broken layer rule, a contradicted decision record, or a defect
that loses data or hides an error.

## Boundary & Related Skills

**Owns:** the two modes, the **dispatch contract** (one run per lens or the group
`correctness`+`design`; the deep review as three runs), the three lens **regions**, the diff-driven
procedure and the report format with its cap.
**Does NOT** own the rules themselves (the `cosmic-python` catalogue is the checklist: cite, never
restate), perform the run (external `code-review` / `code-reviewer` wrapper), or fix code (the
`implementer` applies accepted fixes). The fit and refactoring investigation is recommendations-only.
**Related:** `cosmic-python`, `design-by-contract`, `guardrails`, `meaningfy-git-workflow`, `epic-delivery` (scales the review to the EPIC's size), external `code-review`.

Answers `VAL, VER, ADQ, ROB, CLR, RSK` in `test-strategy`'s matrix (`references/software.md`, `references/documentation.md`, `references/ui.md`, `references/architecture.md`).
