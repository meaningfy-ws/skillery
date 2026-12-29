> Derives from: the EPIC `retire-vault-assistant` in `proposal.md`

## Records touched

Read, none changed: the spec `lean-skill-standard` (scenario *A skill names an external dependency*),
ADR-0036 and ADR-0037, `inputs/survey.md`, `inputs/vaultsmith-facts.md`. Changed: the register
`dependencies.yaml`.

## Context

Measured on develop at `6784e568` (2026-12-29); each trial was run on the worktree and reverted.

- No spec delta: the scenario of `lean-skill-standard` already asks for one sentence on "when that
  skill is not installed", which DEC-4 follows. `.openspec.yaml` keeps `skip_specs: true`.
- A trial entry for `vaultsmith` passes `make lint`. `make skill-inventory` then changes generated
  pages only under `docs/modules/ROOT/pages/`: `development/external-dependencies.adoc`,
  `bundles/index.adoc` and the `index.adoc` of each bundle that holds a skill of `used_by`.
- A trial of the fallback sentence in `rulebook`, as its own paragraph, fails one check:
  `prose_budget`, 24906 bytes against 24576. The catalogue map does not change.
- Prose left under the budget: `rulebook` 1 byte, `epic-planning` 3, `skill-orchestration` 5216,
  `rule-steward` 8368, `rule-learner` 8852, `meaningfy-voice` 13638.
- The check `orchestration_coverage` requires each file of `skill-orchestration/references/` to
  carry a bundle's name, so `references/vault-assistant.md` keeps its name while the bundle exists.
- A trial removal of the two roadmap rows passes `make roadmap`, `make lint`, `make check-records` and
  the 904 tests that name the roadmap, use cases or records.
- Conditions on the bundle outside the vault and sales skills: 4, at `skills/rulebook/SKILL.md:128`,
  `skills/rule-learner/SKILL.md:130`, `skills/rule-steward/SKILL.md:108` and `:140`.
- Four vault skills (`vault-setup`, `vault-daily`, `vault-promote`, `vault-tidy`) are typed by the
  person and never in an agent's list of skills; the other five are listed.
- The description in `bundles.yaml` is rendered by the generators into eight files: the README's
  table of bundles, the first block of the bundle's page, and the six others that the error matrix
  lists for stage 3.
- `external-dependencies.adoc` prints an entry's name, summary, `used_by` and install commands, and
  not its `optional` field; the bundle pages print "(optional)".
- Issue 690 is merged (`ca15067e`). This PLAN edits no file under `tools/`.
- Delivery: kind `general`, SMALL: one builder for the tasks, one review pass per stage with the
  correctness and design lenses, no checker. The lead commits each task and runs task 3.5 itself.
  The only code edited is two test functions, which the code index does not hold and nothing calls:
  no `impact` run is owed.

Names used below: `FIVE` is the `SKILL.md` of `rulebook`, `rule-learner`, `rule-steward`,
`meaningfy-voice` and `skill-orchestration`; `PAGE` is the bundle's page; `EV` is this change's
`evidence/` folder; `M` is the commit where the stage branch left develop. The code block under
*Algorithm* assigns them.

## Decisions

### D-1 Three stages, three pull requests

The EPIC outlines five steps, each a pull request. Five pull requests cost five lead sessions for
about 60 hand-written lines. The PLAN cuts three stages:

| Stage | Steps of the EPIC | Why it stands alone |
|---|---|---|
| 1 | 1, the entry | DEC-3: nothing may cite an unregistered plugin |
| 2 | 2, the references | it holds the riskiest task, 2.2, so the method lets no stage join it |
| 3 | 3, 4 and 5: announcement, freeze, hand-over | together under 150 added lines outside `tests/` and `docs/` |

Because: the order of DEC-3 is kept; develop is fit for an ordinary release after each merge, since
each stage writes only sentences true in both states (DEC-2) and its own changelog line; the dry run
needs the finished text, so it is last. So: each stage ends with `make bundles`,
`make skill-inventory` and `make validate`. Trap: no stage waits for vaultsmith 0.2.0, and none
states a date for the removal.

### D-2 The entry, as written

The lint refuses an unknown key or a missing field, and the pages are generated from the entry, so
its text is fixed here (DEC-3). Placed after the entry `obsidian-skills`:

```yaml
- name: vaultsmith
  optional: true
  kind: plugin
  summary: the nine `vault-*` skills; loads only with `meaningfy-core` from the marketplace `meaningfy-ws/skillery#releases`
  source: meaningfy-ws/vaultsmith
  pin: v0.1.0
  provenance: Meaningfy
  used_by: '`rulebook`, `rule-learner`, `rule-steward`, `meaningfy-voice`, `skill-orchestration`, `sales-operations`, `sales-pipeline-custody`, `sales-qualification`'
  claude_install: '`/plugin marketplace add meaningfy-ws/vaultsmith#main` + `/plugin install vaultsmith@vaultsmith`'
```

The summary carries fact 3 of `inputs/vaultsmith-facts.md`, because the generator prints the summary
beside the commands on every page. Because `used_by` names three sales skills (DEC-3), the generator
adds an optional dependency row to the page of `meaningfy-sales`. That row is the generator's output
of DEC-3, not an edit of a sales page: the no-go covers the sales skills and hand-written text. So:
the builder commits the generated pages as generated. Trap: no hand edit of a generated page, and no
change under `tools/` to alter how a row is rendered.

### D-3 One fallback sentence in each of five skills, and one mention reworded

The sentence of DEC-4 has a fixed frame; only the skill tested, the subject and the loss differ.
INSTALL is
`` `/plugin marketplace add meaningfy-ws/vaultsmith#main`, then `/plugin install vaultsmith@vaultsmith` ``.
The frame:

> If TESTED is not among your available skills, SUBJECT not installed: it ships in the plugin
> `vaultsmith`, which needs `meaningfy-core` from the marketplace `meaningfy-ws/skillery#releases`.
> Offer its install (INSTALL); if the person declines or cannot reach the plugin, go on without it
> and say what is lost: LOSS.

| Skill | The mention becomes | TESTED | SUBJECT | LOSS |
|---|---|---|---|---|
| `rulebook` | the Related line ends "`rule-steward`, `vault-conventions` and `vault-setup`." | `` `vault-conventions` `` | it is | the vault's conventions for where a note goes |
| `rule-learner` | the Related line ends "`rule-steward`, `vault-capture` (filing the session's facts into a project) and `vault-conventions`." | `` `vault-capture` `` | it is | filing the session's facts into a project |
| `rule-steward` | the Related line ends "`rule-learner`, `vault-planning` (the weekly review that calls this step) and `vault-conventions`."; the bracket of the Promote row becomes "(when `vault-conventions` is not among your available skills, give the owner the note's text to file by hand)" | `` `vault-planning` `` | it is | the weekly review that calls this step |
| `meaningfy-voice` | the Related line is not changed | `` `vault-conventions` `` | `` `vault-daily` `` is | the morning note, which this skill does not write |
| `skill-orchestration` | the pointer line and `references/vault-assistant.md` are not changed | `` `vault-conventions` `` | the vault skills are | routing for a vault goal |

For `skill-orchestration` the frame reads "…, the vault skills are not installed: they ship in …".

Three rules decide the table:

1. TESTED is one of the five listed vault skills. A test on a skill the person types is true for a
   person who has the bundle, and would offer a second copy.
2. No bracket says what `vault-conventions` owns (kinds, required properties, staging, a note kind):
   that is true with the bundle and not with the plugin (`inputs/vaultsmith-facts.md`, facts 1, 2
   and 4). A bracket that says what this skill hands over stays.
3. The frame is its own paragraph, after a blank line: the generator reads every backticked name of
   the Related paragraph as a related skill.

`epic-planning` gets no frame. Its line becomes "**Not an EPIC:** a team's `work-shape` note in its
vault; it may feed one." The skill then names no vault skill, which is true in both homes (fact 2),
and it is not in `used_by`.

`rulebook` has one byte left under the prose budget, and the frame adds 330. Its entry in
`skill-budget.yaml`, under `over_budget`: "the fallback sentence for the plugin `vaultsmith`
(`retire-vault-assistant` D-3), about 330 bytes over; a trim remains open". Because: an exception
with its reason is what rule P-0003 allows; a trim of 330 bytes means cutting a rule of a skill
loaded in every session, which is not this EPIC's to choose.

Because: the frame tests a listed skill and not its home, so it is true with the bundle, with the
plugin and with neither; one frame makes five sentences checkable by one search; each loss is that
skill's own hand-over. So: the sentence follows the paragraph of the mention, in `SKILL.md`, once per
skill. The references `rule-learner/references/recognition-cues.md` and
`rule-steward/references/schedule.md` stay as they are and are rows of the removal list. Trap: no
word on what the plugin holds beyond the skill names (DEC-5), no change to a frontmatter
`description`, and no sentence in a reference.

### D-4 The announcement, in four places

A user must read the same facts wherever the bundle is named (DEC-6), and none may promise a date.
Every place holds the phrase "not before vaultsmith 0.2.0".

| Place | Text |
|---|---|
| `bundles.yaml`, the description of `vault-assistant` | appended, after a full stop: "Deprecated: the nine skills move to the plugin vaultsmith, and this bundle leaves skillery in a major release, not before vaultsmith 0.2.0" |
| `PAGE` | a hand-written section `== Deprecated: the skills move to vaultsmith`, placed after the first generated block. It holds facts 1 to 4 of DEC-6 as a list, fact 3 of `inputs/vaultsmith-facts.md` beside the install commands, and the freeze of DEC-7 in one sentence; the phrase stands in it once. The release to pin is written "the last release that holds the bundle, which the migration note of the removal names" |
| `README.md` | the bullet *Vault keepers* gains: "The bundle `vault-assistant` is deprecated: its skills move to the plugin `vaultsmith`, and it leaves in a major release, not before vaultsmith 0.2.0", then a link with the text "what to do" to `PAGE`, by its path from the repository root. The row of the table follows the description by the generator |
| `CHANGELOG.md` | under `### Deprecated` of *Unreleased*: the bundle, the phrase once, and a link to `PAGE` |

Because: one phrase in four places is one search; the page alone holds the steps, so the other three
point to it and cannot drift; fact 5 of DEC-6 instructs the removal and is written nowhere here.
So: the changelog gets `### Added` (stage 1), a line under `### Changed` (stage 2) and
`### Deprecated` (stage 3), never a breaking heading (DEC-8). Trap: "the next major release", a date,
or a reason for the wait is never written (RISK-4).

### D-5 Two roadmap rows leave, with one note

DEC-7 removes the rows `add-vault-local-config` and `vault-lifecycle-method` from
`openspec/roadmap.yaml`. The initiative `deferred` gets one note, dated with the day of the commit:
"(owner's direction of 2026-12-29, `retire-vault-assistant` DEC-7): `add-vault-local-config` and
`vault-lifecycle-method` leave the roadmap; new vault work belongs to the plugin `vaultsmith`. The
nine `vault-*` skills are frozen here, a fix that blocks a release excepted." Because: the trial of
*Context* shows no check depends on the rows; the note is where a planner looks. So: `make roadmap`
follows. Trap: `architecture/use-cases/vault-work` and `use-case-gap-map.adoc` still name
`add-vault-local-config`; they are rows of the removal list, not edited here (DEC-2).

### D-6 Two tests read the bundle without requiring it

`tests/test_rulebook.py` proves that the rule skills ship in `meaningfy-core` and not in
`vault-assistant`; at the removal two tests would fail on a missing key, not on what they prove.
`test_t1_the_three_skills_ship_in_meaningfy_core` reads `bundles.get("vault-assistant", [])`, and
`test_user_docs_name_the_move` reads `rows.get("vault-assistant", "")`. Because: both then assert the
same with the bundle present and hold when it is absent. So: `make format` follows, since one line
passes 100 characters; nothing else in the file changes.
`test_templates_carry_the_required_properties` is not touched: fact 4 of
`inputs/vaultsmith-facts.md` gives it to the removal. Lane: `make test`, which `make validate` runs.

### D-7 The dry run and the removal list

`remove-vault-assistant` must start from a complete list (DEC-2), and only a real deletion shows what
breaks. The lead runs it, because it commits. After tasks 3.1 to 3.4 are committed, on a clean tree:

1. `T=$(mktemp -d)`; `git switch -c scratch/remove-vault-assistant-dry-run`.
2. `git rm -r -q skills/vault-*`; with the edit tool, remove the entry `vault-assistant` from
   `bundles.yaml`.
3. Run `make bundles > $T/bundles.log 2>&1`, then `make skill-inventory > $T/inventory.log 2>&1`,
   then `make -k validate > $T/validate.log 2>&1`. A command that fails is a failure to record; go
   on to the next.
4. `git add -A`, `git commit -m "chore: dry run, never pushed"`,
   `git switch feature/retire-vault-assistant`, `git branch -D scratch/remove-vault-assistant-dry-run`.
5. On the feature branch, write `EV/removal-list.md` from the three logs and commit it.

`EV/removal-list.md` holds the base commit and two tables. The first,
`| Place | What fails or is left | Found by |`, has one row per failing lint check, test id,
collection error, generator or `make` target of step 3 (*Found by*: the target and its message,
shortened), and one row per place marked *removal* in `inputs/survey.md` that no failure names
(*Found by*: `survey`). The second, *Facts for the removal*, repeats the rows of
`inputs/vaultsmith-facts.md` marked *removal*, each with its number.

Because: a failure and a survey row are the two sources the EPIC names; `-k` runs every target of
`validate` after a failing one; the scratch commit keeps the tree clean without discarding a file.
So: the list is complete when every line of
`grep -ohE '(FAILED|ERROR) tests/[^ ]+' $T/validate.log | sort -u`, every lint line of
`grep -E '^  - ' $T/validate.log`, every failed target of `grep -hE '^make.*\*\*\*' $T/*.log` and a
failing generator's last line each match a row. A failed target with no test or lint line of its
own (`check-own-code`, `mods`, `build-docs`, `check-records`, `check-specs`) gets one row per file
its message names, or one row for the target when it names none. Trap:
nothing is repaired on the scratch branch; the branch is never pushed; `make validate-spine` is not
run there.

## Algorithm / approach

Stage 1 registers the plugin, stage 2 rewrites the mentions, stage 3 announces, freezes and hands
over. Every command is safe to repeat; the dry run starts again from step 1 after deleting the
scratch branch. Worked example, `rulebook`: the Related line ends "`rule-steward`,
`vault-conventions` and `vault-setup`.", and the next paragraph reads "If `vault-conventions` is not
among your available skills, it is not installed: it ships in the plugin `vaultsmith`, which needs
`meaningfy-core` from the marketplace `meaningfy-ws/skillery#releases`. Offer its install (INSTALL,
written out); if the person declines or cannot reach the plugin, go on without it and say what is
lost: the vault's conventions for where a note goes." With the bundle or the plugin installed the
test is false and nothing is offered; with neither, the install is offered once.

The checks, run in bash from the repository root. Those that compare with `M` read the worktree, so
they see work not yet committed:

```sh
M=$(git merge-base origin/develop HEAD)
FIVE="skills/rulebook/SKILL.md skills/rule-learner/SKILL.md skills/rule-steward/SKILL.md skills/meaningfy-voice/SKILL.md skills/skill-orchestration/SKILL.md"
PAGE=docs/modules/ROOT/pages/bundles/vault-assistant/index.adoc
# CHECK-1 prints 1, then a number above 0
grep -c '^- name: vaultsmith$' dependencies.yaml
grep -c 'vaultsmith' docs/modules/ROOT/pages/development/external-dependencies.adoc
# CHECK-2 prints nothing (baseline: 4 lines), then nothing (baseline: 1 line)
grep -rn 'vault-assistant bundle' skills --include='*.md' | grep -vE '^skills/(vault|sales)-'
grep -n 'vault-conventions' skills/epic-planning/SKILL.md
# CHECK-3 prints "1 1" for each of FIVE: the frame once, the install command once
for f in $FIVE; do t=$(tr '\n' ' ' < $f | tr -s ' ');
  echo $(grep -oE 'not installed: (it|they) ships? in the plugin `vaultsmith`, which needs `meaningfy-core`' <<<"$t" | wc -l) \
       $(grep -o 'plugin install vaultsmith@vaultsmith`); if the person declines or cannot reach the plugin' <<<"$t" | wc -l); done
# CHECK-4 prints 1, 1, 2, 2, then 1
for f in CHANGELOG.md bundles.yaml README.md $PAGE; do grep -c 'not before vaultsmith 0.2.0' $f; done
grep -c '^== Deprecated: the skills move to vaultsmith$' $PAGE
# CHECK-5 prints 0
grep -cE 'id: (add-vault-local-config|vault-lifecycle-method)$' openspec/roadmap.yaml
# CHECK-6 (INV-1) prints nothing, nothing, then 0
git diff --name-only $M -- 'skills/vault-*'
git status --short -- 'skills/vault-*'
git diff -U0 $M -- bundles.yaml | grep -E '^[+-] ' | grep -vc 'for people who keep a personal Obsidian vault'
# CHECK-7 (INV-2) and CHECK-8 (INV-3) print nothing
git diff $M -- skills docs README.md CHANGELOG.md bundles.yaml dependencies.yaml openspec/roadmap.yaml | grep '^+' \
  | grep -niE 'was removed|has been removed|no longer ships|next major|vault-assistant bundle is installed'
git diff $M -- . ':!openspec/changes' | grep '^+' | grep -niE 'vault check|base schema|vaultsmith_base|VS-[A-Z]|v5-plugin|v0-plugin'
# CHECK-9 (INV-4) prints nothing
git diff --name-only $M -- skills/proposal-writing skills/estimation 'skills/sales-*' \
  skills/semantic-consulting-coach skills/decision-package skills/contract-practice
```

## Invariants

The four rows come from `inputs/qa.md`, set by the planner under the task of the shaping session and
accepted by the lead with the shaping. This PLAN rewords three, and the closing round accepts the
rewording (`evidence/decisions-log.md`); none is still proposed. INV-1 is measured on each stage
branch against `M`, which a builder can run. INV-2 covers the skills and the register; the
announcement is true until the removal, which rewrites it in the past tense (DEC-6). INV-3 also
allows the nine skill names, which skillery already holds, that the plugin is private (DEC-6) and
the marketplace it needs (`inputs/vaultsmith-facts.md`, fact 3): none is content of the plugin.

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | No stage branch changes a file under `skills/vault-*`, and `bundles.yaml` changes only in the description of `vault-assistant` | history | holds: CHECK-6 prints nothing, nothing, 0; breaks: the dry-run deletion is committed on the feature branch | create: a file added to a vault skill; update: an edit of a vault skill, an edit of the bundle's skill list; replace: none; delete: step 2 of D-7 outside the scratch branch; bulk or import: none; internal: `make skill-inventory` or `make bundles` writing into a vault skill | service: the stage branch | the builder, then the review pass: CHECK-6, one property over the four paths |
| INV-2 | Every sentence a stage adds to a skill or to `dependencies.yaml` is true with the bundle installed and with it removed; every sentence of the announcement (D-4, D-5 and the changelog) is true until the removal and states no date | state | holds: "If `vault-capture` is not among your available skills …", "not before vaultsmith 0.2.0"; breaks: "the bundle was removed", "leaves in the next major release" | create: a sentence of D-3 or D-4, the note of D-5, a changelog line; update: a mention reworded; replace: none; delete: none; bulk or import: none; internal: the generated files, which repeat the entry and the description | service: the text of the six skills, the entry and the four places of D-4 | the builder, then the review pass: CHECK-7, each added sentence of a skill and of the entry read once against both states, and each sentence of the announcement read once for a date; one property over the three paths |
| INV-3 | Outside this change's folder, the repository holds of `vaultsmith` only its name, a version, its two install commands, the nine skill names, that it is private, and that it needs `meaningfy-core` from the skillery marketplace | state | holds: the entry of D-2; breaks: a rule id of the plugin's check in a skill | create: the entry, a sentence naming the plugin; update: the same reworded; replace: none; delete: none; bulk or import: none; internal: the generated files, which repeat the entry and the description | service: the stage branch | the builder, then the review pass: CHECK-8, which reads the generated files too, and each added line that names `vaultsmith` read once; one property over the three paths |
| INV-4 | No file of a skill of `meaningfy-sales`, `meaningfy-consulting` or `meaningfy-legal` changes | history | holds: CHECK-9 prints nothing; breaks: a fallback sentence added to `sales-operations` | create: a file added to such a skill; update: an edit of one; replace: none; delete: none; bulk or import: none; internal: none | service: the stage branch | the builder, then the review pass: CHECK-9, one property over the two paths |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| The lint refuses the entry | `make lint` names `dependencies.yaml: 'vaultsmith'` | correct the field to D-2's text; never a placeholder pin, never a new key |
| The generators change a file outside those expected. Stages 1 and 2: pages under `docs/modules/ROOT/pages/`. Stage 3, where the description is rendered: also `README.md`, `architecture/modules/architecture/pages/catalogue-map.adoc`, `architecture/modules/architecture/examples/components.csv`, `.claude-plugin/marketplace.json`, `bundles/vault-assistant/.claude-plugin/plugin.json` and `docs/development/roadmap.html` | `git status` after `make bundles`, `make skill-inventory` and `make roadmap` | commit the expected files as generated; for any other file, stop and report to the lead |
| develop has reworded one of the mentions | the text of D-3's column *The mention becomes* cannot be reached from the text found | apply D-3's three rules to the text found; if the vault skill is no longer named, skip that skill, log a delivery decision, and CHECK-3 counts one fewer |
| `prose_budget` fails for a skill other than `rulebook` | `make lint` names the skill and its bytes | stop and report to the lead: *Context* measured room for each |
| `make lint` or a test refuses the longer bundle description | the message names `vault-assistant` | use "Deprecated: its skills move to the plugin vaultsmith; it leaves in a major release, not before vaultsmith 0.2.0" |
| `CHANGELOG.md` conflicts with develop | the merge of `origin/develop` | keep both lines |
| A generator fails in the dry run | a command of step 3 of D-7 exits non-zero | record it as a row and run the next command |
| The dry-run deletion is on the feature branch | CHECK-6 prints a path, or `git branch --show-current` before step 4's commit is not the scratch branch | stop, push nothing, report to the lead; the branch is repaired by `git revert` of that commit, never by a forced push |
| vaultsmith 0.2.0 is released during delivery | a new release of `meaningfy-ws/vaultsmith` | nothing changes: the pin stays `v0.1.0` and the removal raises it (DEC-3) |
| The dry run fails in a file this EPIC edits | a row of `EV/removal-list.md` names one of FIVE, `skills/epic-planning/SKILL.md`, or a test of `tests/test_rulebook.py` other than `test_templates_carry_the_required_properties` | it is a defect of this EPIC: fix it in stage 3 so that it holds in both states, and run the dry run again |

## Risks / Trade-offs

- **RISK-1** vaultsmith 0.2.0 renames a skill or changes its install commands. Low, medium. Accepted:
  both sit in one entry and one frame, and the removal checks them.
- **RISK-2** Someone edits a vault skill here during the wait. Medium, low. Mitigated: the freeze is
  on `PAGE` and in the roadmap note (D-4, D-5).
- **RISK-3** A user without access is offered an install that fails. Medium, low. Mitigated: the
  frame's "or cannot reach the plugin", and fact 4 of DEC-6 on `PAGE`.
- **RISK-4** A major skillery release is cut for another reason before 0.2.0. Medium, medium.
  Mitigated: the phrase of D-4, never "the next major".
- **RISK-5** The sales skills still name `vault-conventions` without a fallback at the removal.
  Medium, medium. Accepted: `used_by` records them and the removal settles it.
- **RISK-6** Scope trap: the builder repairs a place the survey marks *removal* because the dry run
  shows it failing. Possible, medium. Cut: D-7's trap, and the last row of the error matrix names the
  only files a dry-run failure may change.
- **RISK-7** vaultsmith 0.2.0 changes which vault skills an agent lists, so a tested skill is
  missing although the plugin is installed. Low, low: one install offer the person declines.
  Accepted: the removal checks the five sentences against the release it follows.
- **RISK-8** `rulebook` stays about 330 bytes over the prose budget, by a recorded exception.
  Certain, low. Accepted in the closing round; the owner may ask for a trim instead.

## Open Questions

None for delivery. The closing round was taken by recommendation
(`evidence/decisions-log.md`, `closing round · answered`).
