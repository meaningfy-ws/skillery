# initiative-flow: acceptance report

## 1 In short
Eight EPICs were shaped and planned on one branch, but the method had no words for it: it assumed
one EPIC per session and deleted the branch at every stage merge. Now the skills say how an
initiative flows. Its EPICs are shaped and planned together on one branch, then each EPIC is
built stage by stage on its own branch, and the notes the next session needs live in files on that
branch. A pull request that touches an EPIC's folder must also name that folder, and a new
automatic check enforces it, so the bot that starts the next stage can rely on the text.

## 2 What was done
- **Stage 1, the method in the skills, docs and scenarios:** branch names in the git workflow
  skill, the shaping and delivery rules, merge commands that keep the branch, two docs, eight
  manual scenarios and a text test that pins the rules. PR https://github.com/meaningfy-ws/skillery/pull/544
  (a follow-up wording fix: #552).
- **Stage 2, a PR names its change folder:** a rule in the git workflow skill, a small checker
  (`tools/pr_trace.py`) with tests, a GitHub check (`pr-trace.yml`) that also re-runs when the PR
  body is edited, and a hand-over rule that "Open" lists only blockers.
  PR https://github.com/meaningfy-ws/skillery/pull/553 (plan amendments: #546, #550).

## 3 How it was done
Each stage was built test first, reviewed, and merged after local checks passed. Every EPIC now
uses one branch, `feature/<id>`, kept across stages. The plan itself was gated before building.

## 4 Decisions to vet
- **DEC-3 to DEC-13 (made by recommendation, never validated by you):** for example merges no
  longer delete the branch, a plan made ahead is re-read at its first stage, and no lint check
  guards the branch names. If wrong, a logged re-shape fixes it. Recommendation: accept.
- **D-11, three small known gaps in the PR check:** it may fail a release or back-merge PR that
  carries archived folders; the archive-move wording is loose; the git-reading code has no
  real-git test. Consequence: a rare false failure, never a missed one. Recommendation: accept,
  fix by a follow-up task if it bites.
- **DEC-17, the bot filter:** the "Next stage after merge" automation now wakes only on merges
  containing `openspec/changes/`. Consequence: a stage PR that fails to name its folder is
  skipped silently. Recommendation: accept; the new check makes that unlikely.

## 5 Demo and assessment
No demo. The EPIC is MEDIUM, so the demo is offered, not mandatory, and what changed is method
text for leads plus one CI check, not a use case a user runs. What I did run: the text test and
the PR-check tests, 13 passed on the merged head. The eight and two `@manual` scenarios were not
walked through; they need a real initiative. Against "a lead reading only the three skills can
name the branch, the notes' place and the pre-merge check": the text test passes; no one has
read it cold. You may skip the demo or ask for it.

## 6 Measurements
No measure defined.

## 7 Left open
- Task 2.4 is still unticked, but the automation already shows the `contains="openspec/changes/"`
  filter; I did not confirm that a filtered merge fired a run. This very merge (#553) is the first.
- Two plan follow-ups: tell `roadmap-spine` its page contradicts the new rule (OQ-2); keep
  `--delete-branch` out when later EPICs rebase (OQ-4).
- An automated cross-check of clashing plans is deferred (OQ-3).

## 8 Your answer
Reply `accept initiative-flow` or `reject initiative-flow: <what is wrong>`.

## 9 Owner's answer
**Accepted** by the owner on 2026-12-15 (answer to the report in PR 554), covering the decisions
DEC-3 to DEC-13, the three known gaps of D-11 and the bot filter of DEC-17 as listed in section 4.
No demo was run (section 5). Task 2.4 is done: the filter shows in `orca automations show`, and the
merge of the next stage PR (#563, `lint-contract`) started run 21 on 2026-12-15.
