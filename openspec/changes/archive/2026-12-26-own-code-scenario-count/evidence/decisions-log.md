# Decisions log: own-code-scenario-count

## Shaping and planning

2026-12-25 · split · `own-code-repository-tools` is split with all three outcomes kept: it keeps the cleaning of `tools/` and builds the type check for `tools/` only; `own-code-tests` takes the 135 test files that leave the Ruff list; `own-code-scenario-count` takes the count of the feature scenarios and the BDD decision · owner decision, after the blind review of the four own-code EPICs found three outcomes that share no file (`inputs/seeds/split-decision.md`)
2026-12-25 · DEC-1 · taken as answered: one table in the evidence, no feature file edited · round 1 of `own-code-repository-tools`, Q4, option A, "Accept all as recommended (Recommended)"
2026-12-25 · DEC-2 · taken as answered: the decision goes to the owner at the close; executable scenarios are a new EPIC · the same round, Q5, option A
2026-12-25 · DEC-3 · new: one line per scenario, the table tallied by a command, a second reading of a sample · the old PLAN had three counts per file and a sum, which a wrong count can satisfy; it adds no file outside the evidence
2026-12-25 · Starts after · none · the review, sections 3 and 6: the outcome edits evidence only and shares no file with any EPIC; A-1 to A-3 of `design.md` are checked by task 1.1
2026-12-25 · appetite · SMALL, lower edge; 1 stage, 7 tasks · no code and no new concept, but about 420 judgements, a second reading and an owner decision
2026-12-25 · kind · `general`, the planner's choice; the old EPIC was `development` · no code, test or model changes; put to the owner in `inputs/closing-round.md`, Q1
2026-12-25 · question rounds · none sent · the old rounds answer the outcome; the two open points do not block the shape and are in the closing round
2026-12-25 · measures · 61 files, 607 scenarios, 185 manual by tag, 107 with a `Proved by` comment, at `c0b43434` · the commands of D-3 were run once at planning; nothing was sorted
2026-12-25 · spec deltas · none; `skip_specs: true` is set and means "no requirement changes", not "the PLAN waits" · the change writes evidence only
2026-12-25 · parents · the two decisions of `own-code-repository-tools` are cited by commit and question, not by id · that change is not on `develop`, so the lint cannot resolve its ids, and its re-shape may renumber them
2026-12-25 · attack · inline; five counterexamples, each fixed in the PLAN: `behave` matched "behaviour" in A-2's command (now a whole-word match on the dependency files); the diff against a base commit showed `develop`'s own changes after a branch update (now `origin/develop...HEAD`, and the branch takes no later commit); a tag after an `Examples` table (LIST handles it, tested); a hand-typed table (CHECK-3); sorting 61 files in one task (split into 1.3 and 1.4)
2026-12-25 · budget · proposal, design and tasks are 20.7 KB against the SMALL budget of 14.3 KB · the commands that replace a script are in `design.md` (about 2 KB), and the sorting rule needs its examples; cutting either moves the doubt to delivery (rule P-0018)
2026-12-25 · gate · run 1 at 8.9, three gaps; gap check three of three closed, pass; inline · `evidence/clarity-gate.md`
2026-12-25 · roadmap · the initiative block `own-code-standard` is added with this EPIC's row only · the block is not on `develop` yet; the pull request of `own-code-gate` adds the same block, so the second to land rebases
2026-12-25 · closing round · written to `inputs/closing-round.md`, not answered · the planner does not decide it
2026-12-25 · closing round · answered · the owner, through the coordinator: every question takes its recommended option (Q1 A kind `general`, Q2 A the figure "of which proved", Q3 A the nine-in-ten second reading, Q4 A a table of one commit, Q5 A unclear scenarios count as `agent`); the PLAN held these options already
2026-12-25 · roadmap · `develop` merged in after `own-code-gate` and `own-code-architecture` landed; the initiative block is `develop`'s, with this EPIC's row added last; the copied block of this branch is dropped · the block is on `develop` now
2026-12-25 · A-1 · cites `own-code-gate` DEC-7 at its path on `develop`, not on its branch · the change is on `develop` and the id resolves; the citation of `own-code-repository-tools` stays by commit and question, since that change is not on `develop`
2026-12-25 · gate · change check of the two changed parts (A-1's citation, Open Questions): sound, inline · `evidence/clarity-gate.md`
2026-12-25 · measures · after the merge of `develop` the count is 63 feature files and 623 scenarios; the figures of the proposal and the design stay as dated baselines of `c0b43434`, and the roadmap row names no number · D-1: task 1.1 records the count it finds, and a count other than 607 is no failure

## Delivery decisions

2026-12-26 · base · `8eaaa586`, 63 feature files, 623 scenarios; A-1 to A-3 hold · task 1.1; the count differs from the 607 of planning because `develop` was merged in before delivery (D-1: no failure)
2026-12-26 · D-2 as applied · a scenario whose `When` names an agent, a session, a model or a person who runs a command or writes a file, and whose `Then` is a hook's or a command's answer, is `agent`: rule 2 fits first · about 57 scenarios by the sorter's hand count, not by a command, mainly in `workflow-engine`, `navigator-follows-the-work`, `merge-policy`, `stage-automation`, `wait-hook` and `builder-heavy-lanes`; a runner could drive them with a simulated tool call, so a rule that looked at the `Then` only would move them to `code`. The rule is the planner's and is not changed here
2026-12-26 · D-2 as applied · a passive `When` with no actor is `code` when it reads or writes a file or is plainly a program run ("the status is shown", "the bundles are generated", "affected is run"), and `agent` when it is an act of a person or an agent ("the prompt is submitted", "requirements are elicited", "the work is shaped") · the doubt rule of D-2
2026-12-26 · review · one pass, correctness and design, critical=0 · the Major (bdd-question.md gives no size for the 57 scenarios a Then-only reading would move) and four Minors are rejected under the floor; the 57 and its hand-count caveat stay in this log and the owner reads both at the acceptance report (D-5 allows no figure outside the table)
2026-12-26 · BDD question · answered B by recommendation, not executable scenarios · the owner's standing words of 2026-12-25 "i trut your recommendations and complele the epics asap"; the owner can overturn it with `reject` on the close PR
2026-12-26 · acceptance report · written, close PR opened · it waits for `accept own-code-scenario-count`
