# The token economy

How Skillery keeps its method cheap, and where each rule lives. This page narrates and points: it
cites requirement ids and never restates a rule. The ids, with their one-line statements, levels
and enforcement, are in the catalogue
[`requirements.yaml`](../../skills/guardrails/assets/requirements.yaml); the text of the meta
principle, R1 and R2 is in [`guardrails`](../../skills/guardrails/SKILL.md) and nowhere else.

## 1. Why

A model session costs tokens in three ways: what it reads, what it keeps in its window and what it
writes. Each turn re-reads the whole window, so a long session pays for its old reading again and
again, and a cold cache (a gap in the work) pays the full price once more. Cost therefore follows
the size of the window and the number of turns, not the number of tasks.

Three habits make that cost grow without making the work better: loading a whole skill when a step
needs one card, keeping a session open across unrelated goals, and reading the same artefact twice.
The method answers each with a rule that a person or a check can cite by id, so the saving does not
depend on anyone remembering it.

The money side is deliberately left out of the rules. Token and money figures are measured
baselines, never limits (C4); a skill states which model runs a role, not what it may spend (SK-12);
each session records its tokens per phase so a baseline can be measured (SY-6). A model spend of any
kind is a decision for the owner under R1.

## 2. Target shape

**Iterations.** Work runs as short iterations, one goal each. An iteration has a goal, its inputs, a
done condition, a stop condition, an output and a next trigger; the method's principle 13 in
[`README.md`](README.md#2-principles) names these six fields. State lives in files, so a session
that ends loses nothing (MP-1).

**Leads and workers.** A lead spans one iteration and holds reports and verdicts; a worker carries
only the tools it uses and loads one card, not a whole skill (BU-5, SK-8, MP-2). Each agent has one
goal per session (C3).

**Four skill types.** Every skill is a methodology, a practice, a policy or a template (SK-1), and
each type adds its own part: a methodology its decision policy and phases (SK-6, SK-7), a practice
its card (SK-8), a policy its numbered rules (SK-9), a template its copy script (SK-10). The types
are defined once, in core (CO-2).

**Bundles and core.** Core is the platform every bundle depends on (SY-1), with the strictest size
budget (CO-5); a bundle has one role and declares its dependencies (BU-1, BU-2, C1), and they stay
acyclic (SY-4).

**Checks.** A check is deterministic, names the id it enforces and ships a failing fixture (LI-1,
LI-2, LI-3). A new requirement lands with its check (LI-5).

## 3. How it works

Each rule has one owner. The table gives the owner a reader follows to the text.

| Rule | What it governs | Owner |
|---|---|---|
| MP-1, MP-2, MP-3, MP-4 | The meta principle: state in files, routing, one read, machine versus judgement | [`guardrails`](../../skills/guardrails/SKILL.md) §6 |
| R1 | Decisions, and every model spend | [`guardrails`](../../skills/guardrails/SKILL.md) §1 |
| R2 | The opponent of every activity | [`guardrails`](../../skills/guardrails/SKILL.md) §5, run by [`adversarial-reader`](../../skills/guardrails/references/adversarial-reader.md) for drafts |
| SK-1 to SK-12 | A skill's type, trigger, size, review profile, card and model | The skill's own body; the type table is in the catalogue |
| BU-1 to BU-5 | A bundle's manifest, dependencies, opponents and agents | [`bundles.yaml`](../../bundles.yaml) and [`governance.md`](governance.md) |
| CO-1 to CO-6, SY-1 to SY-6 | Core and the system as a whole | [`governance.md`](governance.md) and the catalogue |
| C1 to C6 | What a bundle must prove | The catalogue, checked bundle by bundle |
| LI-1 to LI-10 | How a check is built | [`quality.md`](quality.md) and the lint under `tools/repo_lint` |

How a rule is kept:

- The catalogue test, `tests/test_requirements_catalogue.py`, checks the catalogue's structure and
  that every id this page cites exists; an id with no entry fails it.
- The ownership tripwire, `tests/ownership.yaml`, flags a skill or this page when it grows a copy of
  a rule's text, which is why this page holds none.
- The method's [Definition of Done](README.md#9-definition-of-done) carries the iteration contract
  and scenario evidence, so a change is not done without them.
- Rules that are only a requirement today, with no check yet, are enforced by a reviewer or the
  navigator; the lint that will check the SK, BU and CO requirements is a later EPIC's, and until it
  lands the catalogue's `enforcement` field says who checks each one.

Several requirements are proposed, not decided: SK-5 to SK-8 and BU-1 to BU-5 carry
`source: proposed` and wait for the owner to accept or reject them. Until then they are citable but
not binding.

## 4. Reasoning

**Why a catalogue, not a document of rules.** The rules once lived in a handbook outside the
repository, so no skill owned them and no check could cite them. One data file with stable ids lets
a check, a skill and a brief point at a rule without copying it, and a data test keeps the file
honest.

**Why this page cites and does not quote.** A rule restated in a doc drifts from its owner. The page
carries the story and the links; the ownership tripwire and the catalogue test keep it that way.

**Why no budgets in the rules.** A token or money limit measured once and written as a rule goes
stale, and a limit invites cutting reading and checking rather than waste. The rules bound
structure (one goal per session, one read, one card) and leave the figures to measurement.

**Why the owner decides every spend.** A model spend cannot be undone, so it falls under R1: the lead
proposes and the owner accepts or rejects. A reader subagent inside a working session is not a spend
(owner, 2026-12-15).

**Where the decisions are.** The initiative's slicing record and the audit of 2026-12-14 sit in
[`openspec/changes/archive/2026-12-15-economy-rules/inputs/`](../../openspec/changes/archive/2026-12-15-economy-rules/inputs/); the order
of the later EPICs is in [`roadmap.html`](roadmap.html), opened from a checkout. Decisions taken by recommendation while the
owner was away wait for the owner's validation.
