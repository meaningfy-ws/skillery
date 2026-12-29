# Q&A record: retire-vault-assistant

Secondary input; the EPIC (`proposal.md`) is the primary truth.

need: implemented no (`dependencies.yaml` has no entry for `vaultsmith`; no skill carries a fallback for a vault skill) · needed by a person who has the plugin and not the bundle, at the Related lines of `rulebook`, `rule-learner` and `rule-steward`, and by `remove-vault-assistant`, which would otherwise leave six skills pointing at nothing · extends `dependencies.yaml` and practice 5 of the lean standard (`docs/modules/ROOT/pages/development/creating-skills.adoc`) · smallest: one entry, one sentence in six skills, an announcement; left out: every deletion

fit: 4 · general shape (skill text, a register entry and user documentation; no contract or code path) · consulted: ADR-0036, ADR-0037

## What was read

- Issues 688, 830, 831 and 832 with all their comments (`seeds/`), and for context issues 689
  (closed, duplicate of 830), 690 and 833.
- The owner's decisions and the coordinator's additions (`seeds/owner-decisions.md`).
- develop at `6784e568`: every file that names a vault skill or the bundle (`survey.md`);
  `dependencies.yaml`, `bundles.yaml`, `openspec/roadmap.yaml`; the lean standard and the spec
  `lean-skill-standard`; `releasing.adoc` and `meaningfy-release` on what counts as major; the
  checks of the register in `tools/repo_lint/checks/catalogue.py`; `tests/test_rulebook.py`;
  the retirement precedent `2026-11-29-retire-opencode-distribution`.
- The releases of `meaningfy-ws/vaultsmith`: 0.1.0 only. Nothing of its content was read into this
  change.
- The rules of `docs/rules/` for planning and skill authoring: P-0003, P-0004, P-0005, P-0017,
  P-0019, P-0020.

## Rounds

No round was sent to the owner. The task of the shaping session says: decide by recommendation and
record it; bring only a scope change or something irreversible. Nothing here is either: every
decision can be rewritten before the PLAN, and this EPIC deletes nothing. The cap for SMALL is two
rounds; none was used. The answers below are the planner's, each open to the owner's correction.

## Q1: One EPIC or two?
- Asked because: the removal waits for vaultsmith 0.2.0, which has no date, and develop must stay
  fit for a release for the whole wait
- Options: A one EPIC whose last stage is held · B two EPICs, the first closing before 0.2.0
- Answer: B, by recommendation. The hand-over note can hold a stage only for a change of this
  repository (`roadmap-lead.md`, *A stop for the owner*); a stage held for an outside release reads
  as blocked each day. The two parts also differ in release: one minor, one major.
- → DEC-1

## Q2: Which mentions change now, which at the removal?
- Asked because: 77 files outside the bundle name a vault skill or the bundle, and issues 831, 832
  and 833 name 16 of them
- Answer: now, when the new sentence is true with the bundle present and absent; at the removal,
  whatever only the deletion breaks. `survey.md` applies it row by row.
- → DEC-2

## Q3: The order, and what may be merged before vaultsmith 0.2.0?
- Asked because: done in the wrong order, a skill cites a plugin that is not registered, or points
  at nothing (issue 688, the assessment)
- Answer: the entry (830), then the references (831, 832), then the announcement: all three before
  0.2.0, each releasable alone. The removal (688) after 0.2.0, as `remove-vault-assistant`.
- → DEC-3

## Q4: Which pin does the entry carry before 0.2.0?
- Asked because: issue 830 asks for "the first release that ships v5-plugin" and its comment
  proposes `v0.1.0`; the lint refuses an entry without a pin
- Options: A `v0.1.0` now, raised at the removal · B no entry until 0.2.0
- Answer: A. It is the release that exists, so the entry is true; B would hold the references back.
- → DEC-3

## Q5: The fallback sentence?
- Asked because: issue 831 gives the lean standard's sentence, "If `vaultsmith` is not installed,
  offer …", and during the wait the bundle provides the skill without the plugin
- Answer: test the skill, not the plugin; add the case of a person who cannot reach the plugin. The
  sentence is in DEC-4.
- → DEC-4

## Q6: Do the references state that kinds and properties are the vaultsmith schema's?
- Asked because: issues 831, 832 and 833 ask for it and name `vault check`
- Answer: no, not here. Skillery cannot check it and may not copy it; it is true at the earliest
  with the release that ships it. That half of 831 goes to `remove-vault-assistant`.
- → DEC-5

## Q7: Is the bundle announced as leaving before the removal, and what does a user read?
- Asked because: the removal is published only after 0.2.0, and the release method asks for a
  deprecation before a breaking removal
- Answer: yes, as a deprecation with nothing to do yet. The five facts of DEC-6 are also what the
  migration note of the removal must tell, a user without access included.
- → DEC-6

## Q8: What happens to the nine skills and to planned vault work during the wait?
- Asked because: the copies here already differ from tag `v4.1.3` (13 lines added, 22 removed), and
  two deferred roadmap rows plan new vault work in skillery
- Answer: the nine skills are frozen here; the two rows leave the roadmap with a dated note.
- → DEC-7

## Q9: Which version does each part need?
- Asked because: `releasing.adoc` says "MAJOR when users must act"
- Answer: this EPIC is minor; the removal is major and belongs to the other EPIC. Neither cuts the
  release, which needs the owner's yes.
- → DEC-8

## What the EPIC must prove (the test-scenario interview, answered by the planner)

1. A session with the plugin and without the bundle: `rulebook`, `rule-learner` and `rule-steward`
   hand over to the vault skill, with no word about a missing bundle.
2. A session with the bundle and without the plugin: the same hand-over, and no install offer.
3. A session with neither: the skill offers the install once; on a refusal it goes on and names the
   one thing lost.
4. A person who cannot reach the plugin's repository: the same as a refusal.
5. `make validate` is green after each pull request, and `external-dependencies.adoc` lists
   `vaultsmith` as optional.
6. The dry-run removal fails only where `evidence/removal-list.md` says (`@manual`: a scratch
   branch, never pushed).

Scenarios 1 to 4 are read from the text of each skill; no skill description changes, so no trigger
probe is owed.

## Facts that must stay true (invariants, proposed by the planner)

| Id | Fact | Holds | Breaks |
|---|---|---|---|
| INV-1 | The nine `skills/vault-*` folders are byte-identical to the baseline, and the bundle lists the same nine skills | `git diff 6784e568 -- skills/vault-*` is empty | a facet is edited in `vault-daily` |
| INV-2 | Every sentence this EPIC writes is true with the bundle installed and with it removed | "If `vault-capture` is not among your available skills …" | "the bundle was removed" |
| INV-3 | Of `vaultsmith`, skillery holds only the name, a version and the install commands | the entry of DEC-3 | a list of the plugin's commands or schema kinds |
| INV-4 | No file of a sales, consulting or legal skill changes | `git diff` names none | a fallback sentence added to `sales-operations` |

## Risks (the risk question, answered by the planner)

| Id | Risk | Likely | Bad | What we do |
|---|---|---|---|---|
| RISK-1 | vaultsmith 0.2.0 renames a skill or changes its install commands | low | medium: six sentences and one entry are wrong | accept; the names and commands sit in one entry and one sentence form, and the removal checks them against 0.2.0 |
| RISK-2 | The wait is long and someone edits a vault skill here | medium | low: the copies drift further | mitigate: the freeze of DEC-7, stated in the announcement and the roadmap note |
| RISK-3 | A user without access is offered an install that fails | medium, skillery is public | low while the bundle is here | mitigate: the sentence has that case; the bundle's page says what such a user can do |
| RISK-4 | A major skillery release is cut for another reason before 0.2.0 | medium, since whole plugins are to move | medium: a reader expects the bundle gone | mitigate: the announcement says "a major release, not before vaultsmith 0.2.0", never "the next major" |
| RISK-5 | The sales skills still name `vault-conventions` without a fallback when the removal comes | medium | medium: three skills point at nothing | accept here (the owner's decision on sales); `used_by` records them, and the removal settles it |

## Left for the shaping of `remove-vault-assistant`

- What becomes of the five vault use cases and their specs, and of ADR-0036 and ADR-0037.
- The sales mentions, if sales has not moved by then (RISK-5).
- `tests/test_rulebook.py` compares the templates of `rulebook` with files of `vault-conventions`
  and `vault-setup`; after the removal nothing checks that the two homes agree.
- Whether the references then cite the plugin's schema and `vault check` (issue 831, second half).
- The pin, and the migration note in the past tense with the release it names.
