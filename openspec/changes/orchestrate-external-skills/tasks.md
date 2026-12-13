# PLAN (tasks): One orchestrator, pointing to skills kept elsewhere

> Derives from: the EPIC [`proposal.md`](proposal.md) (`orchestrate-external-skills`); the how is in
> [`design.md`](design.md). Every stage is one pull request into `develop`, merged on green CI
> ([D-1](design.md#d-1)). The appetite from stage 2 on is MEDIUM (DEC-22,
> [D-37](design.md#d-37)).

Sections 1 and 2 are delivered (PR #266, PR #302) and kept as they were written; their design
steps and the second CLI they name are history, in
[`evidence/delivery-log.md`](evidence/delivery-log.md).

## 1. Stage 1a: the book sets (wave 2; unblocks the `lean-skills` pilot)

- [x] 1.1 Check the installer (design, Algorithm step 1): with `DO_NOT_TRACK=1` and `HOME`,
  `CLAUDE_CONFIG_DIR` and `XDG_CONFIG_HOME` set to scratch folders, run
  `npx skills@1.8.1 add meaningfy-ws/agent-rules-books --list` and the same for
  `meaningfy-ws/wondel-ai-skills`; confirm the 24 names of D-3; install one skill per fork with the
  full-commit ref of the Context, once with `--agent claude-code` and once with `--agent opencode`,
  and note where the files land and whether any telemetry left; record the form that installs
  several skills in one command (space-separated after one `--skill`, or `--skill` repeated). Write
  `evidence/install-check.md` with each command and its result. Done when every error-matrix row
  that task 1.1 detects has an answer there.
- [x] 1.2 Write the failing tests. In `tests/test_repo_lint_negative.py`: TC-1 an entry whose
  `bundle` names no bundle (message `dependencies.yaml: '<name>' bundle '<b>' is not a bundle of
  bundles.yaml`); TC-2 a `bundle` on a non-`skill` entry (`… 'bundle' needs kind 'skill'`); TC-3 a
  `bundle` with an empty `skills:` list (`… 'bundle' needs a non-empty 'skills' list`). In
  `tests/test_skill_inventory.py`: TC-4 the `external-skills-claude` table and TC-5 the
  `external-skills-opencode` table rendered from a synthetic register, asserting the exact row
  text, for example ``| meaningfy-core | technical-documentation | `DO_NOT_TRACK=1 npx skills@1.8.1
  add … --agent claude-code --global --yes` |``, one two-skill row (`a, b`), and a register with no
  `bundle` entries (the header line only). Run them: they fail for the right reason.
- [x] 1.3 Implement D-8 in `tools/repo_lint/lint.py` (`bundle` in `_DEP_OPTIONAL`, its three rules)
  and D-7 in `tools/skill_inventory.py` (the two tables in `_DEP_TABLES`, the first-column and
  list-cell change in `render_dependencies`, both setup docs in `DEPENDENCY_DOCS`). The tests of 1.2
  pass and the existing tables render unchanged.
- [x] 1.4 Dispatch reader A (D-5) on the 8 book sets at `893a88a6fce3a80c565bf39ac65021b43a8b2990`.
  Done when `evidence/reading/` holds 8 records. Spec: `external-dependency-register`, "read in
  full".
- [x] 1.5 Check the 8 records: each file table against `find <folder> -type f` and `wc -c` in the
  fork; the 12-word overlap script (scratchpad, not committed); no links to fork files. Done when
  every record passes.
- [x] 1.6 If any record marks a conflict "not named", ask the owner in one question round, each
  with a recommendation (override with its wording, drop, or accept). Record the answers in
  `inputs/stage-1a-conflicts-<date>.md`; a drop is a new DEC in `proposal.md` (D-6). Done when
  every such conflict has an answer, or none was found.
- [x] 1.7 Add to `dependencies.yaml` the entries `agent-rules-books/meaningfy-building`,
  `agent-rules-books/meaningfy-architecture` (D-2, D-3) and `skills-cli`, with the commands and pin
  that task 1.1 proved, for the sets read and not dropped. Spec: `external-dependency-register`, "a
  skill source per fork and bundle".
- [x] 1.8 Add the heading "External skills of your bundles (per role)" with its generated marker
  after Step 4 of `docs/environment/dual-cli/setup-claude.md` and `setup-opencode.md`, with the
  POSIX-shell note and the "run only the claude-code command if you use both" note; add the sync
  paragraph of D-4 to `docs/environment/dual-cli/compatibility.md`; run `make skill-inventory`.
- [x] 1.9 Run `make lint` and `make validate` (which runs `make mods`, the navigator's TC-16 that
  reads the new `skills:` lists, and `pytest tests/test_dep_skills_adversarial.py`); CHANGELOG line
  under `[Unreleased]` for the installer; open the pull request, merge on green CI, tick 1.1 to
  1.9; tell the `lean-skills` pilot it can start
  ([its stage table](../archive/2026-11-16-lean-skills/design.md#stages-2-to-5-outline), row "2 pilot").

## 2. Stage 1b: the wondel skills (wave 2, after 1a)

- [x] 1.10 Dispatch readers B to G (D-5) in parallel on the 16 skills at
  `c5265583b1a9740f06831e1d3e89b35bba3eb430`, top-level folders only. Done when
  `evidence/reading/` holds 16 more records.
- [x] 1.11 Check the 16 records as in 1.5; a second reader re-reads `negotiation`,
  `hundred-million-offers` and `monetizing-innovation` and adds any missed conflict. Done when every
  record passes and the additions are in.
- [x] 1.12 Ask the owner, in one question round, every conflict marked "not named", grouped by
  kind, as in 1.6; record `inputs/stage-1b-conflicts-<date>.md`. Done when every such conflict has
  an answer.
- [x] 1.13 Add the entries `wondel-ai-skills/meaningfy-sales`, `wondel-ai-skills/meaningfy-consulting`
  and `wondel-ai-skills/meaningfy-core` (D-2, D-3), for the skills read and not dropped; run
  `make skill-inventory`.
- [x] 1.14 `make lint`, `make validate` (with `make mods`); CHANGELOG line; open the pull
  request, merge on green CI, tick 1.10 to 1.14.

## 3. Stage 2: the orchestrator skill (MEDIUM; two pull requests, [D-30](design.md#d-30), [D-36](design.md#d-36))

**2a** needs nothing from `generic-task-test-profiles` (D). **2b** waits on D as
[D-30](design.md#d-30) states; that section is the one source of the dependency.

### Stage 2a: the check and the render (starts now)

- [x] 2.1 Write the failing tests ([D-11](design.md#d-11), [D-10](design.md#d-10)). In
  `tests/test_repo_lint_negative.py`, on synthetic roots: OES-TC-6 a `skills/` folder in no row;
  OES-TC-7 a row naming an unregistered external skill; OES-TC-8 an external skill in another
  bundle's reference (only the "belongs to bundle" message); OES-TC-9 a root without `skills/skill-orchestration` (the check returns
  nothing); OES-TC-10 an agent in column 2 passes; OES-TC-11 a Meaningfy name after the colon in
  column 3 is not read as external; OES-TC-13 a registered external skill in no row; OES-TC-14 a
  column-2 name that is neither a skill nor an agent; OES-TC-15 a complete synthetic root (every
  skill and registered external skill in a row of its own bundle) returns nothing; OES-TC-16 a
  name of a register entry without `bundle` (a synthetic `superpowers` with `brainstorming`) in
  column 3 of any reference passes, and its absence from every row is not reported; OES-TC-17 a
  `references/notes.md` that is not a bundle is reported. Each failing case asserts the message of
  D-11, including its row number (counted from 1 over data lines). In
  `tests/test_skill_inventory.py`: OES-TC-12 the `external-skills-install` table (columns Bundle,
  Skill, Install; a two-skill `bundle` entry gives two rows, each command with that one
  `--skill`); OES-TC-18 an install field without `--skill` raises `ValueError` naming the entry.
  Run them: they fail for the right reason.
- [x] 2.2 Implement `orchestration_coverage` in `tools/repo_lint/lint.py` and add it to
  `ALL_CHECKS`; add `external-skills-install` to `_DEP_TABLES` in `tools/skill_inventory.py`, make
  `render_dependencies` expand that table to one row per skill and raise `ValueError` on a missing
  `--skill` ([D-10](design.md#d-10)), the other tables unchanged; append `skills/skill-orchestration/assets/install.md` to `DEPENDENCY_DOCS`
  ([D-29](design.md#d-29)). The tests of 2.1 pass; `make validate` green on the real tree (no skill
  folder yet, so the check returns nothing); CHANGELOG line; open the pull request, merge on green
  CI.

Acceptance demo 2a ([D-37](design.md#d-37)): the real tree is silent (no
`skills/skill-orchestration`). On a scratch copy that adds `skills/skill-orchestration/SKILL.md`
and a one-row `references/meaningfy-core.md`, `make lint | grep orchestration_coverage` names the
skills in no row, among them a skill folder added without a row (the bare scratch skill also fails
other checks; they are not part of the demo).

### Stage 2b: the skill (drafted now; pull request on [D-30](design.md#d-30)'s signal)

- [x] 2.3 Write `skills/skill-orchestration/SKILL.md` ([D-9](design.md#d-9),
  [D-10](design.md#d-10)): body near 6 KB with the eight pointer sentences in the
  `reference_pointers` form, the overrides listed in D-10 in the skill's own words with no rule ids
  ([D-38](design.md#d-38)), the fallback rule, the no-house-rule sentence, Quick Start with one
  worked example, `## Boundary & Related Skills`, the six facets under `metadata`. A conflict found
  while writing goes to the owner ([D-6](design.md#d-6)).
- [x] 2.4 Write the eight `references/<bundle>.md` tables ([D-31](design.md#d-31)) from the
  reading records. `meaningfy-building`, `meaningfy-architecture`, `meaningfy-devops` and
  `vault-assistant` may be written now; `meaningfy-sales`, `meaningfy-consulting`, `meaningfy-core`
  and `meaningfy-legal` wait for [D-30](design.md#d-30)'s signal and name D's review profiles (I-1).
  Write `assets/install.md` with its generated marker; run `make skill-inventory`. Spec:
  `skill-orchestration`, all requirements.
- [x] 2.5 Add the probes of [D-12](design.md#d-12) to `tests/trigger_probes.yaml` and the 20-query
  set `tests/evals/triggers/skill-orchestration.json` (10 positives, 10 near-misses); write the
  `guardrails` near-miss probe against its current description (D-30 I-4).
- [x] 2.6 Add the skill to `meaningfy-core` in `bundles.yaml`; in
  `use-cases/UC-W13-negotiation-partner.md`, add `skill-orchestration` and `sales-conversations` to
  `served_by.skills`, set `status: partial` and `change: orchestrate-external-skills`; in
  `docs/future-features.md`, remove UC-W13 from the "Commercial chain" row and add the "Negotiation
  routing" row ([D-34](design.md#d-34), [D-39](design.md#d-39)). Run `make bundles`,
  `make skill-inventory`; `use_case_changes_registered` and `use_case_coverage` pass.
- [x] 2.7 Rebase on `develop` once [D-30](design.md#d-30)'s signal holds; re-check the
  `guardrails` near-miss probe against its description then (D-30 I-4). Replace the interim sentence in `docs/environment/setup-claude.md`
  and drop "(from stage 2)" from the five `used_by` cells ([D-34](design.md#d-34)). README
  "Getting started" row, CHANGELOG line; `make validate` green on the real tree, with
  `orchestration_coverage` silent now that the skill exists; open the pull request, merge on green
  CI; tell the leads of the active changes that a new skill needs a row ([D-11](design.md#d-11)).

- [x] 2.8 Before 2b's pull request, close two gaps from 2a's review ([D-40](design.md#d-40)), test
  first: OES-TC-8 also overrides `meaningfy-sales.md` so the misplaced name is the only one; a
  backticked column-3 name holding a colon (`superpowers:brainstorming`) is read whole and checked,
  not dropped. Why: the first lets a coverage regression pass, the second lets an unregistered
  plugin-style name through silently once 2b writes rows.

Acceptance demo 2b ([D-37](design.md#d-37)): ask the skill "which skill for preparing a
negotiation?" in a session with the bundles installed; it names `sales-conversations`,
`negotiation`, the no-discount override and, if `negotiation` is missing, its install command.

## 4. Stage 3: pointers and the sales cut (MEDIUM; after stage 2b, [D-30](design.md#d-30))

- [x] 3.0 Make the "is in no row" message of `orchestration_coverage` name the file to edit
  (`skills/skill-orchestration/references/<bundle>.md`, from `bundles.yaml`) and add one line on
  the row to `docs/development/creating-skills.md`, test first; why: after 2b every new skill fails
  lint on rebase and its author is not told where the fix goes (2b review L4-W1,
  [D-42](design.md#d-42)).
- [x] 3.1 Add the pointer line of [D-13](design.md#d-13) to each Meaningfy skill and agent named
  as owner in a 2b row with external help, measured after D's stage 2 (D-30 I-2). Where
  [D-33](design.md#d-33) shows no room, the same pull request pays for it: `architecture` and
  `cosmic-python` cut at least as many bytes from that skill, `sales-conversations` is paid by 3.2,
  and `agents/code-reviewer.md` merges two lines ([D-39](design.md#d-39)); if no cut is found,
  the owner decides. Spec: `skill-orchestration`, "reached from a pointer line".
- [x] 3.2 Write the list of lines cut and kept per file ([D-14](design.md#d-14)); cut only those
  lines in the three files, adding one pointer per file to `negotiation` or
  `hundred-million-offers` through `skill-orchestration`; keep every Meaningfy restriction D-14
  names. A second reader compares before and after against the list and confirms nothing of ours
  was lost. Spec: `sales-method-ownership`.
- [x] 3.3 Add a Gherkin scenario to the feature file of each agent that gained a line
  (`tests/features/agents/`), and write `tests/features/skill-orchestration.feature` with the
  routing, override and missing-skill scenarios of [D-16](design.md#d-16), plus one `@manual`
  scenario for task 3.2: the second reader compares each file before and after the cut against the
  list of lines cut and kept, and confirms no Meaningfy restriction of [D-14](design.md#d-14) was
  lost.
- [x] 3.4 Write the five missing trigger sets of [D-16](design.md#d-16) (`sales-conversations`,
  `sales-qualification`, `semantic-consulting-coach`, `technical-writing`, `cosmic-python`), 10
  positives and 10 near-misses each, seeded from the probes, fixed before any run.
- [ ] 3.5 `make bundles`, `make skill-inventory`, `make validate` ([D-1](design.md#d-1)); CHANGELOG
  line; open the pull request, merge on green CI.

Acceptance demo 3 ([D-37](design.md#d-37)): one skill and one agent with their pointer line; the
before and after of `selling-method.md` with the second reader's list; `prose_budget` green.

## 5. Stage 4: the proofs (MEDIUM; after stage 3, [D-16](design.md#d-16))

- [ ] 4.1 Show the owner the estimate of the model runs of [D-16](design.md#d-16) (routing,
  overrides, six trigger sets before and after) and get the yes.
- [ ] 4.2 Build the scratch configuration of [D-16](design.md#d-16); run the routing scenarios with
  `claude -p`; fix a failure once in the reference row and rerun once; take a second failure to the
  owner; record `evidence/proof-routing.md`.
- [ ] 4.3 Run the override scenarios ([D-16](design.md#d-16)); fix a failure once in the
  orchestrator's wording and rerun once; take a second failure to the owner; record
  `evidence/proof-overrides.md`.
- [ ] 4.4 Run the six trigger sets before and after installing the external skills
  ([D-16](design.md#d-16)); record `evidence/proof-triggers.md` with the pass rule of
  [`tests/evals/README.md`](../../../tests/evals/README.md#trigger-sets). Before the run, add a
  near-miss with the bare phrase "what should I use to" for a non-routing goal (a library or a
  tool) to `skill-orchestration.json`; if it fires, narrow the trigger to "which skill should I use
  to" (2b review L5-W1, [D-42](design.md#d-42)).
- [ ] 4.5 With the routing proof passed, set UC-W13 to `status: covered`, remove its `change:`, and
  remove the "Negotiation routing" row from `docs/future-features.md` ([D-34](design.md#d-34));
  `make validate`; open the pull request with the three proof records, merge on green CI. The
  change is then ready for `spec-stewardship` to archive.

Acceptance demo 4 ([D-37](design.md#d-37)): the owner reads one routing, one override and the
trigger before-and-after table from the three proof records.

## Roadmap

- [x] 1.1 · [x] 1.2 · [x] 1.3 · [x] 1.4 · [x] 1.5 · [x] 1.6 · [x] 1.7 · [x] 1.8 · [x] 1.9
- [x] 1.10 · [x] 1.11 · [x] 1.12 · [x] 1.13 · [x] 1.14
- 2a: [x] 2.1 · [x] 2.2
- 2b: [x] 2.3 · [x] 2.4 · [x] 2.5 · [x] 2.6 · [x] 2.7 · [x] 2.8
- [x] 3.0 · [x] 3.1 · [x] 3.2 · [x] 3.3 · [x] 3.4 · [ ] 3.5
- [ ] 4.1 · [ ] 4.2 · [ ] 4.3 · [ ] 4.4 · [ ] 4.5

In 1a, 1.1, 1.2 to 1.3 and 1.4 can run in parallel. 1.10 can start as soon as 1.1 is done; its
pull request waits for 1a's.

Now: 2a whole (2.1, 2.2) and, in parallel, the drafts of 2.3, 2.5 and the four references of 2.4
outside D-30 I-1. On [D-30](design.md#d-30)'s signal: the other four references of 2.4, 2.6 and 2.7
(2b's pull request), then stage 3, then stage 4.

## Verification

Each pull request: `make validate` green and CI green on its head. The change: the three proofs of
DEC-14 recorded in `evidence/proof-*.md` and passing.
