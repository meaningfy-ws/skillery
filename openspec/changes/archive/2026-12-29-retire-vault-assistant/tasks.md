> Derives from: the EPIC `retire-vault-assistant` in `proposal.md`

Three stages, three pull requests (D-1). One builder takes tasks 1.1 to 3.4; the lead commits each
task and runs 3.5 itself (D-7). `M`, `FIVE`, `PAGE`, `EV`, INSTALL and CHECK-1 to CHECK-9 are in
`design.md`. Impact: none run and none owed (`design.md`, *Context*). Riskiest task: 2.2. Each stage
ends with `make bundles`, `make skill-inventory` and `make validate`, and commits the generated files
as generated.

## 1. Stage 1: the entry

- [x] 1.1 Register the plugin `vaultsmith` · D-2 · DEC-3 · small 12
  Files: `dependencies.yaml`, `CHANGELOG.md`
  Steps: 1. Run CHECK-1 and see 0. 2. Add the entry of D-2 after the entry `obsidian-skills`. 3. Run `make lint`, then `make skill-inventory`. 4. Add under `### Added` of *Unreleased*: the plugin `vaultsmith` is an optional external dependency of the five skills and the three sales skills of `used_by`, with a link to `external-dependencies.adoc`. 5. Run CHECK-1, CHECK-6, CHECK-8 and CHECK-9.
  Reuses: the register `dependencies.yaml` and its generator, as the entry `obsidian-skills` does.
  Keep: no key or field beyond D-2; no file under `tools/`; no hand edit of a generated page. Done when: CHECK-1 prints 1 and a number above 0, CHECK-6 prints nothing, nothing and 0, CHECK-8 and CHECK-9 print nothing, and `git status` shows the two files and generated pages under `docs/modules/ROOT/pages/` only.

## 2. Stage 2: the references

- [x] 2.1 Add the fallback to `rulebook`, with its budget exception · D-3 · DEC-4, DEC-5 · small 8
  Files: `skills/rulebook/SKILL.md`, `skill-budget.yaml`
  Steps: 1. Run CHECK-3 on the file and see "0 0". 2. Reword the Related line and add the frame as its own paragraph, with D-3's row. 3. Add the entry of D-3 under `over_budget`. 4. Run `make lint` and CHECK-3 on the file.
  Reuses: practice 5 of the lean standard (`docs/modules/ROOT/pages/development/creating-skills.adoc`), in the wording of DEC-4; the exceptions of `skill-budget.yaml`.
  Keep: the frontmatter `description`; every other line of the skill; no trim. Done when: CHECK-3 prints "1 1" for the file and `make lint` is green.
- [x] 2.2 Drop the conditions on the bundle in `rule-learner` and `rule-steward` · D-3 · DEC-4, DEC-5 · small 12
  Files: `skills/rule-learner/SKILL.md`, `skills/rule-steward/SKILL.md`
  Steps: 1. Run the first line of CHECK-2 and see the conditions. 2. Reword the two Related lines and the Promote row as D-3's table says. 3. Add the frame after each Related paragraph, as its own paragraph. 4. Run CHECK-2 and CHECK-3 on the two files.
  Reuses: the frame of D-3.
  Keep: both descriptions; the two references named in D-3; the other cells of the Promote row. Done when: the first line of CHECK-2 prints nothing and CHECK-3 prints "1 1" for both files.
- [x] 2.3 Add the fallback to `meaningfy-voice` and `skill-orchestration` · D-3 · DEC-4 · small 12
  Files: `skills/meaningfy-voice/SKILL.md`, `skills/skill-orchestration/SKILL.md`
  Steps: 1. Run CHECK-3 on the two files and see "0 0". 2. Add the frame as its own paragraph: after the Related line in `meaningfy-voice`, below the list of pointers under *Routing* in `skill-orchestration`. 3. Run CHECK-3 on the two files.
  Reuses: the wording of step 4 of the worked example in `skills/skill-orchestration/SKILL.md`.
  Keep: both descriptions; the Related line of `meaningfy-voice`; the eight pointer lines and `references/vault-assistant.md`. Done when: CHECK-3 prints "1 1" for both files.
- [x] 2.4 Name the `work-shape` note without `vault-conventions` in `epic-planning` · D-3 · DEC-5 · small 1
  Files: `skills/epic-planning/SKILL.md`, `CHANGELOG.md`
  Steps: 1. Run the second line of CHECK-2 and see one line. 2. Replace the sentence as D-3 says. 3. Add under `### Changed` of *Unreleased*: five skills say what to do when a vault skill is missing, and name the plugin `vaultsmith` as its home; `epic-planning` no longer cites `vault-conventions`. 4. Run CHECK-2, CHECK-3, CHECK-6, CHECK-7, CHECK-8 and CHECK-9.
  Reuses: the line *Not an EPIC* as it is.
  Keep: the description; the rest of the line. Done when: CHECK-2 prints nothing twice, CHECK-3 prints "1 1" five times, CHECK-6 prints nothing, nothing and 0, and the other three print nothing.

## 3. Stage 3: the announcement, the freeze and the hand-over

- [x] 3.1 Announce the deprecation in the description and on the page · D-4 · DEC-6, DEC-7 · small 3
  Files: `bundles.yaml`, `docs/modules/ROOT/pages/bundles/vault-assistant/index.adoc`
  Steps: 1. Run CHECK-4 and see 0 five times. 2. Append D-4's sentence to the description. 3. Write the section of D-4 on `PAGE`. 4. Run `make bundles` and `make skill-inventory`.
  Reuses: the hand-written sections of `PAGE`, between its generated blocks.
  Keep: the bundle's list of skills; the generated blocks of `PAGE`; no date and no "next major". Done when: `grep -c 'not before vaultsmith 0.2.0'` prints 1 for `bundles.yaml` and 2 for `PAGE`, the last line of CHECK-4 prints 1, CHECK-6 prints nothing, nothing and 0, and `git status` shows the two files and the generated files the error matrix lists for stage 3 only.
- [x] 3.2 Announce it in the README and the changelog · D-4 · DEC-6, DEC-8 · small 5
  Files: `README.md`, `CHANGELOG.md`
  Steps: 1. Add D-4's sentence to the bullet *Vault keepers*. 2. Add `### Deprecated` under *Unreleased* with D-4's line. 3. Run CHECK-4 and CHECK-7.
  Reuses: *Deprecate before you break* in `skills/meaningfy-release/SKILL.md`.
  Keep: the generated table of bundles; no breaking heading; `VERSION`. Done when: CHECK-4 prints 1, 1, 2, 2, then 1, and CHECK-7 prints nothing.
- [x] 3.3 Remove the two deferred roadmap rows · D-5 · DEC-7 · small 2
  Files: `openspec/roadmap.yaml`
  Steps: 1. Run CHECK-5 and see 2. 2. Remove the two rows. 3. Add the note of D-5 to the initiative `deferred`. 4. Run `make roadmap`.
  Reuses: the dated notes of `openspec/roadmap.yaml`.
  Keep: the rows `retire-vault-assistant` and `remove-vault-assistant`; every other note. Done when: CHECK-5 prints 0 and `make roadmap` exits 0.
- [x] 3.4 Let two tests of the rule skills read the bundle without requiring it · D-6 · DEC-2 · small 0
  Files: `tests/test_rulebook.py`
  Steps: 1. Run `python -m pytest tests/test_rulebook.py -q` and see it pass. 2. Change the two reads as D-6 says. 3. Run `make format`, then the tests again.
  Reuses: the two tests as they are.
  Keep: every other test; what the two assert. Done when: the file passes, and its diff changes only the two reads.
- [x] 3.5 Run the dry-run removal and write the removal list · D-7 · DEC-2 · small 60
  Files: `openspec/changes/retire-vault-assistant/evidence/removal-list.md`
  Steps: 1. See tasks 3.1 to 3.4 committed and the tree clean. 2. Follow steps 1 to 5 of D-7. 3. Check the list as D-7's *So* says. 4. Run CHECK-6 and `make validate` on the feature branch.
  Reuses: `inputs/survey.md`, column *When*; `inputs/vaultsmith-facts.md`, column *Where*.
  Keep: the scratch branch is never pushed and nothing is repaired on it; the only files a failure may change are those of the error matrix's last row. Done when: every failure of the dry run, every *removal* row of the survey and every *removal* fact is in the list, the two tests of 3.4 are not among the failures, the scratch branch is deleted, and CHECK-6 prints nothing, nothing and 0.

## Verification

On each stage's head: the CHECK lines its tasks name, `make validate` green, and the review pass
reading each added sentence as the tests of INV-2 and INV-3 say. At the close: the table of *Success
measure* in `proposal.md`, and the scenarios of `features/retire-vault-assistant.feature`.
