# Q&A record: agent runtime, "Agents do the right thing"

**Secondary input, never groomed.** Round 1 prepared 2026-12-11 by the shaper; answers blank until
the owner gives them. Proposed appetite VERY LARGE (Q-1), so at most 4 rounds; this is round 1.
Each question: concern, options, recommendation (Rec).

**Round 1 answered 2026-12-11 by the owner: "all recommended".** The blank `Answer:` lines below
are superseded by the section "Round 1 answers" at the end of this file; the questions are kept as
asked.

## A. Shape and order

**Q-1. Appetite.** Four stages, one bundle removed (breaking), many artifacts migrate, delivered in
stages: that is VERY LARGE. Options: (a) VERY LARGE; (b) LARGE with stages 3 and 4 cut to the hard
rows only; (c) split now into two EPICs (retire and triggers; inventory and enforcement).
Rec: (a), because the stages share one role inventory and one hook mechanism and splitting would
repeat the shaping; (c) is the fallback if the answers below grow the scope (HUGE is not allowed).
- Answer:

**Q-2. Stage order.** Options: (a) as listed, 1 retire, 2 triggers, 3 inventory, 4 enforcement;
(b) 3 before 1 so the inventory is built before the bundle goes; (c) 1 and 2 in parallel, then 3,
then 4. Rec: (c). Stage 1 is mostly deletion and is independent of 2; stage 4 needs 3 (hooks read
its data) and a place for the moved strict-spawn guard; `delivery-economy` needs 3 first, so 3 and 4
come before its builder briefs.
- Answer:

**Q-3. Golden-thread parents.** Which living specs does the EPIC derive from? Rec: `activity-tools`,
`subagent-dispatch`, `session-navigation` (removed), `workflow-definitions` (removed),
`drift-detection` (removed), `rules-first-routing`, `catalogue-governance`, `distribution`,
`catalogue-architecture`; and issues #445, #447, #448, #327, #446, #449, #441 as sources. Correct
the list if a spec is missing.
- Answer:

## B. Stage 1: retire the navigator

**Q-4. Which navigator duties move to enforcement (the open owner question).** The navigator
carries four strict-mode ids in `hooks.yaml`: `strict-commit` (block a commit when the phase's
skill or gate is missing), `strict-archive` (block an archive while drift is open, CHK-137),
`strict-spawn` (keep a spawn within the model rule and the appetite's review set),
`strict-reminder` (phase reminder). Options: (a) move spawn and archive, drop commit, reminder, the
band, the phase-gate warnings and the workflow files (the lead's recommendation); (b) move only
spawn; (c) move all four as plain hooks. Rec: (a). The spawn guard is exactly #446's rule (a hook on
`agent.spawn`, now a plain hook, no mod framework needed); the archive check protects the spine; the
commit gate and reminder duplicate `epic-delivery`'s stage loop and `meaningfy-git-workflow` and
need the workflow files you are dropping. Confirm that CHK-141 and CHK-142 are dropped with them.
- Answer:

**Q-5. What replaces what the skills say about the navigator?** `epic-delivery` tells the lead to
write a `mark:` line the navigator reads, to expect a band, and to respect `fixer_max_red_runs`
(the navigator warns on red runs). `session-retrospective` also reads the mark. Options: (a) keep
the `mark:` line as a plain convention for the retrospective, delete the band and the warning text,
keep `fixer_max_red_runs` as a rule the lead states in the brief; (b) delete the mark too;
(c) keep everything that is text and delete only code. Rec: (a): the retrospective needs the mark;
the red-run limit is a delivery rule, not a navigator feature, and costs nothing as text.
- Answer:

**Q-6. Breaking change and release.** Options: (a) MAJOR bump to 4.0.0 with a CHANGELOG note
telling installers to uninstall `meaningfy-navigator`, one release for the whole EPIC;
(b) a 3.x minor that first marks the bundle deprecated and an empty stub, removal in the next MAJOR;
(c) MAJOR release at the end of stage 1, others as minors. Rec: (c). The navigator has no users
other than the owner's machines (nothing else installs it by default; check this), so no deprecation
cycle is needed, and an early MAJOR keeps the removal separate from the enforcement work.
Please confirm nobody else has the bundle installed.
- Answer:

**Q-7. The workflow files and the 3 specs.** Remove all 11 `*.workflow.json` (9 in skills, 2 in
`docs/navigator/`; four skills beyond the lead's five carry one: sales-operations, contract-practice,
technical-writing, epic-delivery), the lint and `bundle_gen` code that validates them, and REMOVE the
requirements of `session-navigation`, `workflow-definitions` and `drift-detection` by delta spec.
Options: (a) remove all; (b) keep the workflow files as documentation of phases. Rec: (a): the
phases already live in each skill's method text; a second copy drifts.
- Answer:

## C. Stage 2: triggers

**Q-8. Ownership of #445 against `evaluate-catalogue`.** `evaluate-catalogue` batch A rewrites the
long descriptions on Haiku after D and R2 land. Options: (a) #445 moves here (types, caps, listing
budget check, descriptions to size); `evaluate-catalogue` then measures the result and batch A shrinks
to what is still over after this; (b) #445 stays with batch A; this EPIC only adds the type field and
CI check; (c) leave both. Rec: (a), as the lead proposed: the description size problem is a
run-time defect (skills invisible), measuring before fixing it wastes the spend `evaluate-catalogue`'s
own EPIC warns about. It needs a logged edit of `evaluate-catalogue` (batch A scope), which is yours
to approve.
- Answer:

**Q-9. Is the listing budget known?** The issue assumes a size budget but did not check it. Rec: the
first task is a spike reading the Claude Code docs and a measured run (how many characters of
descriptions the listing shows before it goes name-only, and whether `disable-model-invocation` skills
cost nothing); the caps (250 characters for entry skills) are set from that number, not from the
issue. Do you accept a number-first approach, with the caps as the design's decision?
- Answer:

**Q-10. Skill types and which skills are procedures.** Options for the type field: (a) a
`type: entry | reference | procedure` entry in the existing `metadata` facets (`facets.yaml`), linted;
(b) a new top-level frontmatter field. Procedure skills named in #445 and #447: `rule-steward`,
`vault-daily`, `session-retrospective`. Rec: (a); procedures marked `disable-model-invocation: true`.
Confirm the three, and whether `vault-planning` and `rule-learner` are entry or procedure.
- Answer:

**Q-11. How `rule-steward` gets triggered (#447).** Options for the schedule: (a) a documented
cron or `/schedule` definition the owner enables (rule-steward needs the local rule store, so a cloud
routine may not reach it); (b) a nudge only, printed by `rulebook load` when the last steward report is
older than 7 days; (c) both. Also whether `session-retrospective` gets the same nudge after an archive.
Rec: (c) with the retrospective nudge included, since a schedule the owner forgets to enable is the
same failure; `rules.py` is the only writer of rules, so the nudge change must go through the rulebook
skill's owner path. Is the rule store reachable from a scheduled run on your machine?
- Answer:

**Q-12. Bring in the superpowers disciplines (#448).** Options: (a) copy or wrap
`test-driven-development`, `systematic-debugging` and `verification-before-completion` into
meaningfy-core, drop superpowers from the recommended install; (b) keep superpowers, document the
override. Related: `brainstorming` was used once; `epic-planning` already points to it. Rec: (a) as
thin Meaningfy wrappers that state our version and cite the originals (licence check first; if the
licence forbids copying, wrappers only), and drop `brainstorming` from our references in favour of
`epic-planning`'s elicitation. The global routing file (`~/.claude/CLAUDE.md`) is outside the repo:
we would only list the lines you must change. Which option, and is `brainstorming` kept?
- Answer:

**Q-13. External-skill register.** `orchestrate-external-skills` (active, not delivered) registers
external skills including superpowers and adds an orchestrator skill whose description adds to the
listing budget. Rec: this EPIC reads that change's register as it stands, and the two changes meet
at delivery: whichever is delivered second reconciles the dependency list and the budget count.
Acceptable, or must one wait for the other?
- Answer:

## D. Stage 3: one inventory per role

**Q-14. One file or two.** `model-matrix.json` (13 roles to a model, linted against agents) already
exists. #327 proposes an `activity-tools.yaml`. Options: (a) one data file per role holding tools,
denied patterns, fallback, model, effort, bypass families, replacing `model-matrix.json`;
(b) keep `model-matrix.json` and add a second file. Rec: (a), one file, one lint; the tool table and
the model table are rendered from it (`activity-tools.md` generated, drift fails `make validate`).
- Answer:

**Q-15. Role granularity.** The matrix roles (lead, planner, builder, fixer, reviewer-single,
reviewer-merged, checker, cold-reader, explorer, attack, gate-run-1, gate-run-2, spec-delta) and the
agents (17) do not map one to one. Rec: the inventory keys on role; each agent file names its role in
metadata; spawns outside our agents (`general-purpose`, `Explore`, forks) get their own rows so the
model rule has something to check against. `delivery-economy` reads the same rows. Agree?
- Answer:

**Q-16. Models and effort per role (#446).** Starting point from the issue: Haiku for lookups,
inventories, triage and checklist checks; Sonnet for builders, reviewer lenses, infra-reviewer,
ops-watch, cold reader, technical-writing drafts; Opus for lead, planner, architect, the gate and
decisions a review informs. Effort: low for checker and ops-watch, medium for implementer. Note the
matrix puts `reviewer-merged`, `attack` and `gate-run-1` on Opus. Rec: keep the matrix as the starting
values, add effort, and let the cost report decide changes later; do not tune values in this EPIC.
Which of these do you want to change now?
- Answer:

**Q-17. The model rule for spawns.** Options: (a) a hook on `agent.spawn` denies a spawn with no
named agent and no `model`; (b) it warns; (c) text only in `team-and-briefs.md`. Rec: (b) first, with
the denial switched on once a transcript count shows the warnings are rare, because a false deny
blocks a lead mid-stage. This is the moved strict-spawn guard of Q-4. Fork: allowed only when a brief
says why. Deny or warn?
- Answer:

**Q-18. Serena and pyright (#449).** Rec: `implementer` and `code-reviewer` get
`mcp__serena__get_diagnostics_for_file` as a row of the inventory; `project-setup` scaffolds
`[tool.pyright]` as the issue lists; the `activity-tools.md` `serena_repl` name is fixed or marked
"unverified" until the lint checks names against the installed Serena. Out of the repo's reach: the
global routing text. Do you want the lint to check Serena names against the installed server (needs
Serena at lint time, so a local-only check), or "unverified" marks only?
- Answer:

**Q-19. Role lint scope (#327 decision b).** Options: (a) skillery's own agents only; (b) also project
agents through a shipped check. Rec: (a); project agents later, when a second user asks.
- Answer:

## E. Stage 4: enforcement for subagents

**Q-20. The sandbox-bypass gate (#327 decision a, item 4).** Options: (a) deny `dangerouslyDisableSandbox`
unless the command is in the families a row names; (b) warn only; (c) leave out of this EPIC. Rec: (b)
now, in the same warn-then-deny way as Q-17: a wrong deny stops a builder at a legitimate `uv` or
`make` call, and the family list is not yet measured. Item 6 (the per-subagent write and bypass
count) is the measurement that lets the deny be switched on.
- Answer:

**Q-21. Rules reaching subagents (#441, item 1).** Options: (a) a `SubagentStart` hook injects the
`rules.py load --activity <a> --brief` output; (b) the agent definitions load it as a first step;
(c) keep the lead pasting and add a check that the brief carries it. Rec: spike first whether Claude
Code's `SubagentStart` can inject text into a subagent's context and knows the activity; if yes (a)
in the existing `rules-first` mod; if not (c). Subagents run no `rules.py load` by design, so (b)
contradicts that design. Agree to spike-then-decide, with (c) as the fallback?
- Answer:

**Q-22. Guards as hooks versus lane lists.** `no-poll-loops` must see inside `bash -c`, `sh -c`,
`timeout`; builder roles must be denied `pkill -f`, `killall`. The "lanes a repository names as
lead-only" overlaps `delivery-economy` (#360, #367). Rec: this EPIC delivers the mechanism and the
two generic guards (wrappers, `pkill`/`killall`) read from the inventory; the per-repository lane list
and the test queue stay in `delivery-economy`, which adds its rows to the same file. Is that cut right,
and who owns #367 (heavy lanes in builder sessions)?
- Answer:

**Q-23. Measurement (#327 item 6, #441 item 4, #446 item 5).** One transcript audit script counting,
per agent type, writes by Bash against Edit or Serena, bypasses, model, and whether the brief carried
the rules. Options: (a) in `session-retrospective` (it runs digest and report scripts already);
(b) in `rule-steward`'s weekly review; (c) both read the same script. Rec: (a) host it, (b) calls it;
note that #441 says the script is about 100 lines and can be contributed.
- Answer:

## F. Proof and risk

**Q-24. What must the EPIC prove (test-scenario interview).** Proposed assertions, to confirm, cut or
add to: (1) after the navigator is gone, `make validate`, the bundle build and a clean install pass,
and no text still names it; (2) a skill whose type is `entry` keeps its description visible in the
listing: measured, before and after, with the count of name-only skills going to zero for entry
skills; (3) a scenario where `rule-steward` is due and the nudge or schedule fires; (4) an agent whose
`tools:` breaks its role's row fails `make lint`; an agent with an unset model or unnamed spawn is
caught; (5) a hand-written wrapper loop (`timeout 100 bash -c 'until ... sleep'`) and `pkill -f` are
blocked in a builder; (6) a subagent starts with the activity's rules without the lead pasting
them (or the fallback check fails the brief without them); (7) a full week's cost-by-model report
shows no Opus subagent spawn outside the roles that name Opus. Edge cases to name: a plugin with no
navigator installed upgrading; a project agent with no role; an unattended run with no lead.
Gherkin per agent whose behaviour changes (`implementer`, `code-reviewer`)? Rec: yes for those two,
plus a scenario each for the lint, the hooks and the nudge. Which of (1) to (7) do you cut or add?
- Answer:

**Q-25. Risks, what could go wrong in the world around it.** Proposed, with handling to confirm:
RISK-1 the listing budget is not what the issue assumes (mitigate: spike first, Q-9); RISK-2 a deny
hook blocks legitimate work in a builder or the lead (mitigate: warn first, Q-17 and Q-20); RISK-3
removing the navigator leaves installers with a failing plugin update (mitigate: CHANGELOG, MAJOR,
Q-6); RISK-4 Claude Code's `SubagentStart` cannot inject text (mitigate: spike, fallback Q-21);
RISK-5 the superpowers licence or version drift of the copied disciplines (accept or mitigate by
citing the upstream version); RISK-6 `evaluate-catalogue` and `orchestrate-external-skills` change
the same descriptions at the same time (mitigate: Q-8, Q-13); RISK-7 hooks read one data file, a
broken file disables every guard (mitigate: a lint on the file and a test that fails closed).
Which to mitigate, accept or cut? Is there a risk we have not named, for example client-confidential
text passing a new subagent hook?
- Answer:

**Q-26. No-gos.** Proposed: no tuning of models beyond the matrix values; no change to the global
routing file (the owner edits it); no cost reduction of tests, review economy, CI or merge policy (all
of that is `delivery-economy`: #360, #363, #366, #367, #391, #392, #424, #385, #451, #407, #395, #412,
#411, #434); no project-agent lint; no new bundle; no deny hook switched on without a measured warn
period; no rewrite of descriptions beyond the cap (that is `evaluate-catalogue`). Add or remove?
- Answer:

**Q-27. What `delivery-economy` may rely on.** Proposed contract: the inventory file path and schema
(role, tools allow and deny, model, effort, bypass families, guard patterns), the model rule for
spawns, and the hook that reads the file. `delivery-economy` adds rows and hooks, does not change the
schema without a logged change here. Is `delivery-economy` expected to wait for stage 3, or to start
with the schema as a draft?
- Answer: see "Round 1 answers" below.

## Round 1 answers (owner, 2026-12-11: "all recommended")

Every question takes the recommended option. The owner confirmed these points in words.

| # | Answer | Becomes |
|---|---|---|
| Q-1 | VERY LARGE | Appetite |
| Q-2 | Stages 1 and 2 in parallel, then 3, then 4. Cross-EPIC order: stage 1 merges first; `delivery-economy` then runs alongside stages 2 to 4 | DEC-1 |
| Q-3 | Parents as recommended | Golden thread |
| Q-4 | Move the spawn and archive guards into stage-4 enforcement; drop the commit and reminder guards, the band, the phase-gate warnings and the workflow files; CHK-141 and CHK-142 go with them | DEC-2 |
| Q-5 | Keep `mark:` and `fixer_max_red_runs` as plain text; delete the band and warning text. This EPIC re-homes the navigator text in `epic-delivery` `stage-loop.md` (lines 112-113) | DEC-3 |
| Q-6 | MAJOR bump at the end of stage 1, CHANGELOG note to uninstall the bundle; no deprecation cycle. Not yet confirmed: that nobody else has the bundle installed | DEC-4, RISK-3 |
| Q-7 | Remove all 11 workflow files, their lint and bundle_gen code, and the requirements of `session-navigation`, `workflow-definitions`, `drift-detection` (REMOVED deltas) | DEC-5 |
| Q-8 | #445 moves here from `evaluate-catalogue`; that change gets a logged note | DEC-6 |
| Q-9 | First task of stage 2 is a spike measuring the listing budget; caps are set from the number | DEC-7 |
| Q-10 | `type: entry / reference / procedure` in `metadata` facets; procedures `disable-model-invocation: true`; the three named (`rule-steward`, `vault-daily`, `session-retrospective`). `vault-planning` and `rule-learner` left to the spike | DEC-8 |
| Q-11 | Schedule definition plus a `rulebook load` nudge; the same nudge after an archive for `session-retrospective` | DEC-9 |
| Q-12 | Thin Meaningfy wrappers for TDD, debugging, verification (licence checked first); drop superpowers from the recommended install; `brainstorming` replaced by `epic-planning`'s elicitation | DEC-10 |
| Q-13 | Reconcile at delivery: whichever of this EPIC and `orchestrate-external-skills` lands second reconciles the dependency list and the budget count | DEC-11 |
| Q-14 | One data file replaces `model-matrix.json`; the tool and model tables are rendered from it | DEC-12 |
| Q-15 | Keyed on role; each agent names its role; non-skillery spawns get rows | DEC-12 |
| Q-16 | Keep the matrix values, add effort, no tuning here | DEC-13 |
| Q-17 | Spawn-model hook warns first, denies later after a measured warn period | DEC-14 |
| Q-18 | Serena diagnostics for `implementer` and `code-reviewer`; `[tool.pyright]` scaffold; `serena_repl` fixed or marked unverified; no installed-Serena name check | DEC-15 |
| Q-19 | Role lint covers skillery's own agents only | DEC-12 |
| Q-20 | Sandbox-bypass gate warns first, denies later | DEC-14 |
| Q-21 | Spike first whether `SubagentStart` can inject rules; if yes, in the `rules-first` mod; if not, a check that the brief carries them | DEC-16 |
| Q-22 | This EPIC owns the mechanism and the generic wrapper-matching and `pkill`/`killall` guards; `delivery-economy` owns per-repository lane lists and the test queue (#367 with it) | DEC-17 |
| Q-23 | One audit script hosted in `session-retrospective`, called by `rule-steward` | DEC-18 |
| Q-24 | Seven assertions as proposed; Gherkin for `implementer` and `code-reviewer` plus a scenario each for the lint, the hooks and the nudge | Proof |
| Q-25 | RISK-1 to RISK-7 as proposed, mitigated as stated (RISK-5 accepted with the upstream version cited) | Risks |
| Q-26 | No-gos as proposed | No-gos |
| Q-27 | `delivery-economy` relies on the inventory path and schema, the spawn model rule and the hook that reads the file; it adds rows and hooks and does not change the schema without a logged change here. Whether it waits for stage 3 or starts on a draft schema was not answered separately; the owner's order (it runs alongside stages 2 to 4) implies a draft | DEC-17, open |

## Round 2 (owner, 2026-12-11, asked by the lead with both EPICs' open points)

| Question | Answer | Lands in |
|---|---|---|
| Does anyone besides the owner have `meaningfy-navigator` installed? | Only the owner | DEC-4, RISK-3 |
| Where do the review sets go when the workflow files are removed? | Into `epic-delivery`'s text. **Superseded by round 3:** the review sets stay in the `reviews` block of `epic-delivery.workflow.json` | DEC-3 |
| When do the spawn-model and sandbox-bypass hooks switch from warn to deny? | After one delivered EPIC with warnings below 5 % of spawns | DEC-14 |
| May `delivery-economy` build on a draft inventory schema? | Yes | DEC-1, DEC-17 |

## Round 3: the owner re-shapes stage 1 (2026-12-11)

The owner's words, verbatim, typos theirs:

> i am not using the navigator dysplay, but i sense you follow somwhow the workflow not sure how ell, so i need you to eep the engine, learn from other simialr engines and enforce and harden it, make it reusable eventually on its own, not now however, or recommed replacing it with anothe better workflow engine; but indeen no need for the dysplay becayse it is not visible in orca, unless you knw how to displa it in orca ... but it shall be neough to show a process like onc ein a whiele fter impoarant steps/phases

What the lead drew from it, and what the shaper recorded as decisions (proposal.md, "Re-shape
2026-12-11"):

| # | Decision from the owner's words | Becomes |
|---|---|---|
| R3-1 | Keep the engine, the 11 workflow files, the 3 specs (modified, not removed) and the review sets where they are | DEC-19 |
| R3-2 | Drop the status line and the band; show a progress report after important phases and steps; in Orca an inline HTML card, elsewhere a compact text line | DEC-20 |
| R3-3 | Enforce: strict mode by default everywhere | DEC-21 (opt-out open, Q-28) |
| R3-4 | Harden by learning from similar engines; the stage ends with "harden ours or replace it" | DEC-22 |
| R3-5 | Reusable later, not now: no separate package, repo or bundle; keep the core free of skillery names | DEC-24, No-go |
| R3-6 | Later stages build on the engine, not new plain hooks | DEC-25 |
| R3-7 | Revisit release: removing the display and strict by default | DEC-23 (confirm, Q-29) |
| R3-8 | Revisit appetite | Appetite, Q-30 |

## Round 4 (the last round at VERY LARGE: the cap is four): questions from the re-shape

Gaps still open after this round are recorded as assumptions for the developer. Each question has a
recommendation.

**Q-28. The opt-out of strict mode.** Strict becomes the default. Options: (a) a repository may keep
loose by naming `"mode": "loose"` in its own workflow file (today's mechanism turned round), and the
person may switch a session with a command; the refusal text shown to the model no longer names the
command; (b) no opt-out at all, only per-gate accepted deviations (the existing way to accept a
deviation, logged); (c) loose only by a person's command, never a file. Rec: (a). A repository with
no `openspec/changes/` (the navigator's own rule: it "says more" there) must not be blocked by a
spine it does not have, and the person needs a way out; the hardening is that the model is not told
the way out and may not write the file (Hardening 3). Answer:

**Q-29. Release.** With the bundle kept, strict by default can now refuse commits and archives in
repositories that installed the navigator under loose, and the display goes: breaking behaviour.
Options: (a) MAJOR at the end of stage 1 (4.0.0), CHANGELOG naming the default change and the opt-out;
(b) a MINOR with strict default after one minor in which strict is on but warns. Rec: (a), DEC-23;
stage 4's warn-first rule for new hooks (DEC-14) is a separate matter. Answer:

**Q-30. Appetite.** Stage 1 swaps a deletion for a comparison, a hardening list, a progress report
and strict by default. The deleted code is gone from the plan; the hardening is net-new. Options: (a)
stay VERY LARGE, with the hardening list cut to the items the comparison confirms and anything beyond
the first six candidates a follow-up EPIC; (b) split now: this EPIC keeps stages 2 to 4, and a new EPIC
`workflow-engine` takes stage 1; (c) stay VERY LARGE with no cut. Rec: (a): the owner wants few EPICs;
split to (b) only if the comparison's first task lists more than six confirmed items, and say so then
as a logged re-shape. Answer:

**Q-31. What the progress report shows and when.** Options for the trigger: (a) a phase
transition, a gate passed or failed, a stage end (the lead's list); (b) also a drift warning. For the
form: an Orca inline HTML card (one self-contained file in `ORCA_CHAT_SCRATCH_DIR`, under 512 KB, a new
name each time) and otherwise one text line. Content, kept small: the change, the phase, stage n of
m, tasks done of total, the gates (passed, failed, open) and the next step. Rec: (a), that content,
nothing more; the card is pure: the engine produces data, a renderer per client draws it (DEC-20).
Assumed, to be proved by the stage's spike: a hook cannot draw into an Orca chat reply, so the engine
hands the data to the model as hook context and the model (the lead) writes the card or the line.
Do you accept that the model renders it from engine data? Answer:

**Q-32. Hold the later stages on the comparison?** Stages 3 and 4 build on the engine (DEC-25). If the
comparison ends in "replace", the later stages move to the replacement. Options: (a) stage 3 may start
on a draft inventory while the comparison runs, stage 4 waits for the engine decision; (b) both wait;
(c) neither. Rec: (a): the inventory is data and does not depend on the engine; the hooks do. Answer:

## Round 4 answers (owner, 2026-12-11, in the session "Workflow systems for agent skills")

- **Q-30:** (b), split now: "no wait do not delete what exists, come pne you could plan to refactor
  it, tehn better to move out into a new epic refactoring of the navigator into a solid workflow
  system". Stage 1 moves to the EPIC `workflow-engine` (re-shape log, second entry). Q-28, Q-29 and
  Q-31 move with it and are asked there.
- **Q-32:** answered in the lead's session, 2026-12-11 ("all recommended, go ahead"), adjusted for
  the split: `workflow-engine`'s comparison stage runs alongside this EPIC's triggers and inventory
  stages; this EPIC's enforcement stage waits for `workflow-engine`'s harden-or-replace decision;
  `delivery-economy` is unchanged.
- In the same session the owner also answered, consistently with `workflow-engine` Q-1, Q-2, Q-4 and
  Q-8: opt-out by the repository's workflow file or the person's command, never told to the model;
  MAJOR 4.0.0 when `workflow-engine` ships, none for this EPIC; the progress card after a phase
  transition, a gate result or a stage end (inline HTML in Orca, one text line elsewhere); the
  engine runs as command hooks over a small library, with the in-app module as an optional extra.

## Appetite re-sized (owner, 2026-12-12)

- **Appetite:** LARGE, no longer VERY LARGE. Stage 1 left for the EPIC `workflow-engine`, so the
  three stages that remain (2 to 4) no longer cut across the method. This supersedes the answers to
  Q-1 and Q-30 as to size; they stay above as given. Becomes DEC-27, which supersedes DEC-26. No
  scope, stage or other decision changed. The question-round cap is four at LARGE as at VERY LARGE.

## Planning round: three readings (owner, 2026-12-13)

Asked with the gated PLAN; the owner answered "As recommended".

- **D-3, narrows DEC-18:** `rule-steward`'s report names the audit's command and does not run the script.
- **D-9, narrows DEC-25:** the wrapper fix stays in `no-poll-loops` and the rules at start in `rules-first`.
- **D-10, reads the no-go on deny hooks:** `pkill -f` and `killall` are denied in subagents from day one;
  the no-go covers the spawn and bypass rules.
- **Scenarios:** signed off by the owner on the same day, from a summary of the nine spec files.
