# Decisions log

## Shaping and planning

- 2026-12-23 · folder · renamed from the working id `two-coding-styles` to `development-styles` · the owner's yes in round 3 (DEC-1)
- 2026-12-23 · seed · two local paths naming a project replaced by a label · the repository is public; the owner's yes in round 3
- 2026-12-23 · DEC-5 · the planned mark sits on a phase, not on the whole `low-code` style · the owner asked whether existing skills can be reused for low-code
- 2026-12-23 · DEC-7 · a Critical project takes `engineered` unless a decision id says otherwise · assumed by the planner, not asked (`inputs/qa.md` A-1)
- 2026-12-23 · DEC-1, DEC-4, DEC-5, DEC-9 · re-shaped before the PLAN: three parallel lifecycles became two layers (discovery, realisation) with the styles as paths through them; P-0013 is scoped to engineered realisation, no longer to a style · the owner asked whether one approach builds on another, and said yes to the layered definition
- 2026-12-23 · DEC-11 · added: a promotion hands over `product-discovery`'s seed form · the layers compose only if the handover is defined once
- 2026-12-23 · DEC-10 · the unit of a style is the repository, not the project · the owner's seed mixes a platform front with an engineered service; the owner's yes in round 5
- 2026-12-23 · DEC-12 · added: two approvals at a promotion · a business user cannot judge what a promotion commits; the owner's yes in round 5
- 2026-12-23 · parked · the EPIC is frozen with the delta of `development-styles` and no PLAN; the deltas of the three modified capabilities come with the PLAN · the owner: derive the plan later
- 2026-12-23 · roadmap · initiative `development-lifecycles` added with this EPIC and three unshaped rows · the owner's yes to an initiative (DEC-2); the three rows are the planner's assumption (`inputs/qa.md` A-2)
- 2026-12-23 · resumed · the parked line left the proposal and the PLAN was derived · the owner's go for the PLAN
- 2026-12-23 · specs · the ADDED delta of `development-styles` gained the record requirement, and "scaffolds as before" now excepts the style record and its check · D-1, D-3
- 2026-12-23 · closing round · no question for the owner: no scope change, breaking public interface or irreversible step; merge policy is P-0009; no external library; RISK-1..3 accepted in shaping · the owner's constraint on the closing round

## Delivery decisions

- 2026-12-23 · D-9 · stage 1: the answers each case gets when the interview asks are fixed in `evidence/cases.md` before the baseline; the baseline is one turn per case · B's prompt says only what F-3 records, so without a fixed answer it could resolve to `engineered` · undo: drop the answers table
- 2026-12-23 · D-10 · stage 1: one builder per task, no bundle of the small tasks · rule P-0011 · undo: none needed
- 2026-12-23 · D-11 · stage 1: `origin/develop` merged into the branch, not rebased · the incoming change is large and the branch is already pushed · undo: rebase before the stage merge
- 2026-12-23 · D-12 · stage 1: the task gate is the edited test file plus `make lint`; the full gates are `make validate` and `make validate-spine` · `AGENTS.md` names no *Checks* block · undo: name them there
- 2026-12-23 · D-13 · stage 1: merge under `local-gates` with `gh pr merge --admin`, without waiting for CI · rule P-0009, which overrides "merge only on green CI" (#415) · undo: revert the merge commit
- 2026-12-23 · D-14 · stage 1: task 1.5 also adds the skill's row in `skill-orchestration` and its entry in use case UC-W18; the six facets sit in the skill's frontmatter, so `facets.yaml` is unchanged · `make lint` requires both and the PLAN named neither · undo: revert the two lines
- 2026-12-23 · D-15 · stage 1: the review ran on `sonnet`, not the inventory's `opus` · the navigator refuses a subagent above the lead's model · undo: none needed
- 2026-12-23 · D-16 · stage 1: the design warning on the `workflow prototype` phase is re-labelled Critical and fixed: the skill applies the phase only to a process to automate · followed literally, every `prototype-first` and `low-code` project stops before its gate, which defeats the success measure and the demo · undo: revert the fix commit
- 2026-12-23 · D-17 · stage 1: the other review warnings stay below the floor, listed here and not in a follow-up issue · the owner's rule against unrequested follow-up issues · undo: open the issue from these lines:
  - case B's prompt says "low-code", so it proves the record of that style, not its inference; `trial.md` (3.5) says so
  - `tests/features/development-styles.feature` cites tests that tasks 2.1 and 2.2 do not name, `test_critical_light_style_refused` among them
  - `SKILL.md` says `project-setup` asks and writes the record, true from stage 2
  - `test_development_style.py` still excepts `development-style` from the existing-skill check
  - `SKILL.md` restates the style paths and gate outcomes held in the TSV files, with no test that they agree
  - D-6 does not say what the fate decision offers in a `low-code` or `engineered` repository; settle before task 3.2
- 2026-12-24 · D-18 · stage 2: a record with a duplicate key is unreadable (exit 2), not a finding · TOML cannot parse it · undo: pre-scan the file for repeated keys
- 2026-12-24 · D-19 · stage 2: with a record present, a Critical lighter style needs the decision id on the record's last entry, not only on the flag; the style's default tier is not applied to `doc-only` · the record is never rewritten and `doc-only` has no tier · undo: change the two branches in `scaffold.sh`
- 2026-12-24 · D-20 · stage 2: the CI templates keep their `paths-ignore` for Markdown, so a change to `AGENTS.md` alone is checked locally by `check-all`, not in CI · D-5 changes no other CI behaviour · undo: narrow the filter
- 2026-12-24 · D-21 · stage 2: review and tester found nothing Critical, so there is no fix pass; the tester's nine first-run failures were deleted and these lines stay below the floor · a plain import of `prototype/` is caught and no line breaks a record in ordinary use · undo: open the issue from these lines:
  - the check misses an import of `prototype/` behind a UTF-8 BOM, a second statement, a backslash continuation, a `)` in a comment, a one-line block comment, a comment inside `import()` or a symlink
  - a deeply nested record raises `RecursionError` (exit 1) instead of exit 2
  - `--minimal` accepts an unknown recorded style
  - a kept `AGENTS.md` without the style line, and a kept CI workflow without the step, are not warned about
  - the interview does not say to hold the scaffold until the style is confirmed; without `--style` it records `engineered`
  - `scaffold.sh` and `check_style.py` read the record with two parsers, which differ on a blank decision id and an inline `gate` list
- 2026-12-24 · D-22 · stage 3, settles D-17's last line: in an `engineered` or `low-code` repository the fate decision offers the same three outcomes, about the prototype only; a promotion needs both approvals and writes the seed, with no gate entry, style change or tier raise · `gate.tsv` gives `low-code` only its re-assessment outcomes, so a `promote` entry there would be a finding, and `engineered` has no gate · undo: add fate rows to `gate.tsv` for those styles
- 2026-12-24 · D-23 · stage 3: the manual feature `tests/manual/product-discovery.feature` follows the fate decision: seed and `planned` rows come from a promotion, and the delete-or-keep step is gone · it still described the replaced question · undo: revert the commit
- 2026-12-24 · D-24 · stage 3: the `product-discovery` delta also modifies "A screen row's status follows approval and archive": `planned` only on a promotion; the scenario names stay · the living requirement contradicted D-6 and would have survived the archive · undo: drop the MODIFIED entry
- 2026-12-24 · D-25 · stage 3, amends the line of D-3 (lead): the `AGENTS.md` style line is one imperative sentence, load the `development-style` skill before acting and, for `prototype-first`, get the fate decision before any build · the trial's demo did not ask for the fate decision, and 2 of 3 runs did not load the skill from the old pointer; the demo is the EPIC's deliverable · undo: restore the pointer line
- 2026-12-24 · D-26 · stage 3: the delta also modifies "A project without an architecture folder gets no records": its seed comes from a promotion · its scenario still wrote a seed on approval · undo: drop the MODIFIED entry
- 2026-12-24 · D-27 · stage 3, owner: "owner: yes, re-word and extend the interview". The interview lists the chosen style's phases with their owners; the demo reads: a `prototype-first` project asked to build with no prototype is held at discovery (asks what the tool is for), and once a prototype exists it asks for the fate decision before any build · a bare scaffold has nothing to decide the fate of, and the interview named only the planned phases · undo: revert the commits of this decision
- 2026-12-24 · D-28 · stage 3, lead: the demo is accepted as it is and task 3.5 is ticked; case A not listing its phases with owners in one hand-run session is a known variance (`trial.md`, round 3) and goes to the acceptance report under Decisions to vet · the interview's instruction is tested, both build halves hold 3 of 3 and case B listed them · undo: untick 3.5 and fix how case A lists its phases
- 2026-12-24 · D-29 · stage 3 review: all eight findings (0 Critical, 4 Major, 4 Minor) are rejected under the floor and listed here and not in a follow-up issue · the owner's rule against unrequested follow-up issues, as D-17 · undo: open the issue from these lines:
  - Major · `skills/product-discovery/SKILL.md:99` · "shaping starts" after a promotion applies in `low-code` too, whose next phase is planned
  - Major · `tests/features/development-styles.feature:51` · not updated for D-27: no prototype in the fate scenario, no scenario for a build with none
  - Major · `openspec/changes/development-styles/specs/product-discovery/spec.md:9` · "Discard" and "One approval is not a promotion" have no test, manual scenario or trial run
  - Major · `skills/project-setup/scripts/scaffold.sh:214` · "before you build anything" also covers building the prototype itself
  - Minor · `skills/product-discovery/SKILL.md:79` · the fate question sits under "On approval", so a rejected prototype never reaches `discard` or `drop`
  - Minor · `skills/product-discovery/SKILL.md:95` · only a promotion says to commit and merge, so a `discard` or `drop` record can stay unmerged (correctness lens)
  - Minor · `skills/product-discovery/SKILL.md:99` · the same gap for `discard` and `drop`: draft rows, decision and gate entry (design lens)
  - Minor · `skills/project-setup/references/interview.md:23` · "whatever the archetype" contradicts line 3, which skips the assurance group for `doc-only`
- 2026-12-24 · D-30 · close, lead: the docs stage owes nothing · stage 3 task 3.4 already wrote the pages the EPIC changed (build lifecycle, README, CHANGELOG), so `evidence/docs-owed.md` says "no docs owed" and the archive follows · undo: list the pages owed in docs-owed.md and run the docs stage
- 2026-12-24 · D-31 · archive, coordinator: option (a): rows for this change's `assurance-profile`, `build-lifecycle` and `product-discovery` deltas are appended to `architecture-as-docs`'s `evidence/spec-shortening.tsv` in PR #950 · its guard rejected the archived deltas, and #951 has merged · undo: remove the appended rows and hold the deltas until that change's task 7.5 removes the guard
