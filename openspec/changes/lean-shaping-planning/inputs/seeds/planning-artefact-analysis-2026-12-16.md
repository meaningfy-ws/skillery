# Seed: leaner, crisper and faster planning (analysis of 2026-12-16)

Secondary input for a future `lean-planning` EPIC; never groomed. Owner's request: find how
EPICs, PLANs and designs can be shorter while keeping their essence, precision and clarity;
embed YAGNI and "minimal necessary and sufficient" in shaping and planning; plan faster; and
consider shaping and planning a large EPIC in one session. Figures are measured unless marked
as estimates; savings are the readers' estimates.

## 1. Size: where the bytes go (first sample, 12 EPICs read in full)

Sample: `branch-discipline`, `commercial-portfolio`, `evaluate-catalogue`, `skill-types` (over
budget); `workflow-contract`, `scenario-runner`, `orca-binding`, `dependency-lint` (LARGE, at
budget); `phase-opponents`, `epic-portfolio-review`, `evidence-scope`, `roadmap-dates`
(MEDIUM, SMALL). Lean baselines: archive `2026-12-14-lead-economy`, `2026-11-29-test-gate-ladder`.

- **The budget is a target.** Designs land just under it: SMALL 8,181 of 8,192; MEDIUM 12,265
  to 12,768 of 12,288; LARGE 16,211 to 16,425 of 16,384. Texts are compressed to fit, not scoped
  down ("the LARGE budget is full"). `proposal.md` and `tasks.md` have no budget and absorb the
  overflow (`phase-opponents`: 16 KB proposal for a MEDIUM design).
- **Bytes by cause** (about 470 KB read; estimates):

| Cause | KB | Examples |
|---|---|---|
| History in the shaped docs | ~70 | STATUS banners, re-shape narratives, superseded DECs still listed (`orca-binding` DEC-3, 5, 14), closed OQs and RISKs, ticked stages, `## Delivery decisions` logs in `design.md` |
| One fact written 3 to 5 times | ~45 | `epic-portfolio-review` PF-1..8 in proposal, design, spec, tasks, qa; What Changes and Impact restating specs and tasks |
| Gate-minimum padding | ~20 | invariant cells "delete: none, deleting removes the key"; generic error rows; "accepted, low" risks |
| YAGNI | ~15 | `epic-portfolio-review` task 3.6 pre-writes the agent; `dependency-lint` checks for deferred EPICs; `branch-discipline` DEC-13 claim (~11 KB, advisory by its own RISK-10; a plain lock file would do) |

  Parked EPICs (`evidence-scope`, `dependency-lint`) carry design text their deferral says is dead.
  Estimated minimal size: 25 to 40 % smaller per file with no precision lost.
- **Causes in the method.** Every step adds and none subtracts: the attack turns each
  counterexample into a row; the gate's recovery fixes all add rows; amendments append.
  `epic-delivery` (`SKILL.md` lines 133, 168) puts `## Delivery decisions` in `design.md`: four of
  seven entries in `.design-budget-exempt` cite it. The gate's minimum counts and the six-path
  invariant clause reward filler. The proposal template's What Changes, Capabilities and Impact
  invite restatement.

## 2. Prose (second sample, 11 EPICs; rewrites with fact checklists)

Sample: archive `agent-runtime`, `delivery-economy`, `review-restructure`, `role-rules`,
`stage-sessions`, `initiative-flow`, `roadmap-spine`, `lint-contract`, `hook-driven-sessions`,
`flow-delivery`, `retire-opencode-distribution`.

- **Metrics per 100 words:** hedges near 0 (the gate works); brackets 3 to 8; ID codes 2 to 7 in
  designs; code spans 4 to 20. Task entries average 22 to 140 words per sentence. Proposals hold
  1.3 to 3 times the words of their designs.
- **Line-level rewrites save little:** 12 passages saved 12 % (4,384 to 3,841 bytes); another 12
  were byte-neutral, and task entries grew 20 to 60 % once given a verb and a "done when". The
  sentences are mostly sound.
- **Structural rewrites save a lot:** `retire-opencode-distribution/proposal.md` rewritten as a
  crisp work shape went from 11,107 to 6,071 bytes (-45 %), every DEC, RISK, rabbit-hole and
  no-go kept. Two design decisions went from about 3,300 to 1,100 and 900 to 430 bytes.
- **Patterns:** history before the problem (re-shape logs above Appetite and Why); the bet not
  decidable from the first 15 lines; ID-dropping (meaning sits in a file the builder never gets);
  slug anchors (94 anchors, ~4.2 KB in four `tasks.md`); coined terms undefined ("T3", "the
  floor", "the twin rule", "legacy ratchet"); negation-heavy rules; "rejected:" straw men
  ("Rejected: a MAJOR bump"); repeated tails ("(by recommendation)" ten times); semicolon chains
  where a list serves; task entries as verbless fragment lists without "done when" (a precision
  gap, not only a style one: `stage-sessions` 1.1 "timeout" has no value).
- **Template and skill as causes:** the Solution outline comment asks for "enough detail to
  start" and for outcomes at once; the DEC row makes "rejected:" mandatory; Appetite comes
  before Why; What Changes and Impact repeat the Solution; "keep it at shaping altitude" and
  "stays short" have no measure; the skill has no example proposal.

## 3. Proposed changes (operationalisation)

1. **Current state only.** Amendments rewrite the DEC in place; banners, superseded DECs,
   re-gates and delivery decisions go to `evidence/decisions-log.md`. Lint: `STATUS`,
   `superseded`, `Amended`, `As delivered`, `[x]` in the shaped docs.
2. **One home per fact.** DEC in the proposal, HOW in the design, a task is verb, files, steps,
   "done when", size. What Changes and Impact become one line or pointers; Capabilities stays.
3. **Necessity as gate item 14:** every section and row traces to a seed, DEC, scenario or
   failure case; an untraced one is a gap.
4. **Surplus attack:** `plan-attacker` also asks "what can be cut with no failure case lost?".
5. **Minimums as "rows naming this change's risk"**; fewer with a reason; an empty write path is
   `none`, unexplained.
6. **Budget the whole change** (proposal + design + tasks), with a lower target, only after 1 to
   3 land, or density rises instead.
7. **A late amendment repeats the appetite check.**
8. **A parked EPIC drops its PLAN** and re-derives it on resume.
9. **Work-shape order and length:** Why first, then Appetite; the bet is decidable from lines
   1 to 15; one `**Parents:**` line; the text before the first `##` at most 6 lines.
10. **Decision skeleton:** `DEC-n <decision>. Because <reason>. So <consequence for the
    builder>. [Not: <alternative a reviewer would propose>, because <cost>]`; "rejected" only
    when real. A DEC over 600 bytes or a design D-n over 1,200 bytes is flagged.
11. **Task skeleton:** `N.n <verb phrase> (D-n; DEC-n)` / Files (at most 3) / Steps (test first)
    / Keep / Done when / Size. Short IDs (`D-4`), not slug anchors; a tool resolves them.
12. **Writing rules:** define a coined term at first use; state rules positively and name the
    exception; a list or table for three or more parallel items; problem, decision,
    consequence in that order.

## 4. Speed (transcripts with a `phase=plan` mark, mark to PLAN commit, gaps over 5 min not active)

- Wall time is mostly waiting: `evidence-scope` 755 min wall, 34 active; `consumer-gap-fixes`
  207 and 40. Skillery plans take 4 to 45 active minutes.
- Tools often outweigh writing: `evidence-scope` 8 min model, 26 min tools; `retire-opencode`
  7.5 and 18.5; `agent-runtime` 17 and 23, 10 of them subagents.
- 20 to 140 file edits per plan; 100K to 1.4M output tokens.

Levers, largest first: ask the decision round as soon as its questions are known, while gating
continues; write less (section 1); a plan lint for the mechanical gate items (anchors, minimums,
invariant columns, superseded DECs, budget) before gate run 1, which often fails at about 8.6;
attack and gate run 1 in parallel (both read-only); narrow checks while planning, `make validate`
once before the push (assumed to explain the tool time, unverified); write each file once;
shape and plan TINY and SMALL in one session.

## 5. Shaping and planning in one session, larger EPICs included

The split rests on one reason: "one session carrying both grew its context" (commit "feat: run
shaping and planning as two planner sessions", `stage-sessions` DEC-10, D-36). Compaction at the
phase boundary answers it; `epic-planning` step 4 already allows "compact the session, or
reset", and `guardrails` *Session hygiene* offers a compact at a phase boundary. The independent
read of the PLAN comes from `gate-runner` and `plan-attacker`, which read only the files, not from
the reset. One session also removes the hand-over window in which a second planner (the
skillery-lead bot) can pick the EPIC up, the collision recorded in
`branch-discipline/inputs/seeds/planning-collision-2026-12-16.md`, and keeps the owner present
for the closing decision round. Costs: at LARGE, four elicitation rounds fill the context, so the
session compacts at the shape-to-plan boundary with a focus line, and a compaction loses nuance
not written to `inputs/qa.md`; the gate run by a fresh reader is what tests that the EPIC stands
on its files. Proposal: one session by default at every appetite; the agent asks the owner to
compact at the boundary; a fresh session or the bot only when the owner leaves.
