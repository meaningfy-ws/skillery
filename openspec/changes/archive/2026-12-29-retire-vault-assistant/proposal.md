# EPIC: Skillery names the vault skills at their new home and announces that the bundle leaves

**Parents:** issues 830, 831 and 832; issue 688 for its announcement, not its removal; the owner's decisions of 2026-12-25 and 2026-12-29 (`inputs/seeds/owner-decisions.md`); spec `lean-skill-standard` (the fallback for a named external dependency); answers `inputs/qa.md`; survey `inputs/survey.md`
**Starts after:** none
**Extends:** the register `dependencies.yaml`, as for `obsidian-skills`; practice 5 of the lean standard in `docs/modules/ROOT/pages/development/creating-skills.adoc`; the wording of step 4 in `skills/skill-orchestration/SKILL.md` ("not in your list of available skills"); *Deprecate before you break* in `skills/meaningfy-release/SKILL.md`

## Why

The nine `vault-*` skills have two homes: the bundle `vault-assistant` here and the plugin
`vaultsmith`, released as 0.1.0. The owner decided that the copies here are removed only after
vaultsmith 0.2.0, which has no date, and that the clean-up starts now.

Three things are wrong today, whichever home a person uses:

- Skillery does not know the plugin. `dependencies.yaml` has no entry for it, so no skill can give
  its install command.
- Three skills (`rulebook`, `rule-learner`, `rule-steward`) hand over to a vault skill only "when
  the vault-assistant bundle is installed", in four places. A person who has the plugin and not
  the bundle has the skill and fails the condition.
- No skill that names a vault skill says what to do when it is missing. Once the bundle is removed,
  six skills would point at nothing.

A removal done in one piece would also hold all of this back until 0.2.0, and leave an EPIC open for
a wait of unknown length. So the work is cut in two, and this EPIC is the part that does not wait.

## Appetite

**SMALL.** One register entry, one sentence in each of five skills, one mention reworded in a
sixth, an announcement in four places and two roadmap rows. Existing structure is reused as it is.
Nothing is deleted, no skill description changes and no check is added. Work that only the deletion makes
necessary is not pulled in to fill the appetite: it belongs to `remove-vault-assistant`.

## Kind

general: a change to skill text, the dependency register and user documentation. No use case, model,
contract or code path changes.

## Solution outline

Two EPICs (DEC-1). This one closes before vaultsmith 0.2.0 and leaves develop fit for an ordinary
release after each of its pull requests. The other, `remove-vault-assistant`, deletes the bundle and
is not shaped here.

One rule divides them (DEC-2): this EPIC writes only sentences that are true with the bundle present
and with it absent, and it changes nothing that only the deletion breaks.

In this order, each step a pull request that can be released alone:

1. **The dependency entry** (issue 830). `dependencies.yaml` registers the plugin `vaultsmith` as
   optional, with the release that is out, the two install commands and the marketplace it needs
   (DEC-3). The generated pages follow.
2. **The references** (issues 831 and 832). The five skills of `meaningfy-core` that hand over to
   a vault skill name it as a skill of the plugin, drop the condition on the bundle, and carry the
   fallback sentence once; `epic-planning` names the `work-shape` note without a vault skill
   (DEC-4, DEC-5).
3. **The announcement.** The bundle is deprecated in the changelog, in its description, on its page
   and in the README: it leaves in a major release, not before vaultsmith 0.2.0, and this is what a
   user will do then (DEC-6).
4. **The freeze and the roadmap.** The nine skills are not changed here any more, and the two
   deferred roadmap rows for new vault work leave the roadmap (DEC-7).
5. **The hand-over to the removal.** A dry run on a scratch branch that is never pushed deletes the
   bundle and runs `make validate`. Its failures, with the rows marked *removal* in
   `inputs/survey.md`, are written to `evidence/removal-list.md`, the seed of
   `remove-vault-assistant`.

## Success measure

Measured on develop at the commit that closes the EPIC, against develop at `6784e568` (2026-12-29),
with a search of the repository and `make validate`.

| Measure | Baseline | At the close |
|---|---|---|
| Entries for `vaultsmith` in `dependencies.yaml` | 0 | 1, and `external-dependencies.adoc` lists it |
| Places outside the bundle and outside the sales skills that make a hand-over depend on "the vault-assistant bundle" | 4, in 3 skills | 0 |
| Skills outside the bundle and outside the sales skills that hand over to a vault skill and carry the fallback sentence | 0 of 6 | 5 of 5; `epic-planning` names no vault skill |
| Places where a user reads that the bundle leaves and what to do | 0 | 4: `CHANGELOG.md`, the bundle's description, its page, `README.md` |
| Deferred roadmap rows for new vault work in skillery | 2 | 0 |
| The nine `skills/vault-*` folders, and the list of skills in the bundle | as at the baseline | byte-identical, the same list |
| `make validate` on develop after each pull request | green | green |
| Failures of the dry-run removal that `evidence/removal-list.md` does not name | not measured | 0 |

Must not be used to reach it: a deleted file or row of the bundle; a changed skill description; a
sentence that is false while the bundle is installed; a word of vaultsmith's content beyond its
name, its version, its install commands and the marketplace it needs; an edit in a sales, consulting or legal skill.

## Demo

The owner reads three things: the entry in `external-dependencies.adoc`, the section on the move on
the bundle's page, and `evidence/removal-list.md`. Then, in a session that has `meaningfy-core` and
no vault skill, the owner asks `rulebook` where a rule note goes: it offers the install of
`vaultsmith` once and, when the owner declines, goes on and says what is lost. In a session that has
the bundle, the same question brings no offer.

## Key decisions

All are decided by recommendation, as the task of the shaping session asks; none went to the owner.

- **DEC-1** The removal waits for vaultsmith 0.2.0, which has no date, and an open EPIC that waits
  on an outside release blocks its own close and lets its PLAN go stale. Two EPICs:
  `retire-vault-assistant` (this one) and `remove-vault-assistant`, which starts after this one is
  archived and vaultsmith 0.2.0 is released. Because: a hold in the hand-over note can only name a
  change of this repository, so a stage held for a release would read as blocked every day; and the
  two parts differ in kind of release, one minor and one major. So: the builder deletes nothing; the
  roadmap carries `remove-vault-assistant` as a deferred row, not shaped. Not: one EPIC with a held
  last stage, because it stays open for the whole wait.
- **DEC-2** Without a rule, each mention is argued one by one, and work drifts into the part that
  waits. This EPIC changes a mention when the new sentence is true with the bundle present and with
  it absent; it leaves to the removal whatever only the deletion breaks (a link into
  `skills/vault-*`, a row of the bundle, a check owned by a vault skill). Because: every state of
  develop is then true as written, and a broken link or a missing row fails `make validate` at the
  removal, so nothing left for it can be forgotten. So: the builder uses the column *When* of
  `inputs/survey.md`, and adds no case without this test.
- **DEC-3** The order must leave nothing that cites an unregistered plugin. The entry comes first,
  then the references, then the announcement; the removal is last and is the other EPIC. The entry
  is `name: vaultsmith`, `kind: plugin`, `optional: true`, `source: meaningfy-ws/vaultsmith`,
  `pin: v0.1.0`, `provenance: Meaningfy`, and `claude_install` the two commands of issue 830:
  `/plugin marketplace add meaningfy-ws/vaultsmith#main`, then `/plugin install vaultsmith@vaultsmith`.
  Its `summary` says that the plugin loads only with `meaningfy-core` from the marketplace
  `meaningfy-ws/skillery#releases`. `used_by` names the skills that hand over to a vault skill:
  `rulebook`, `rule-learner`, `rule-steward`, `meaningfy-voice`, `skill-orchestration`, and the
  three sales skills, which use it though their text is not touched. Because: the pin is the
  release that exists, so the entry is true today; the removal raises it to the release it follows;
  the two commands alone do not load the plugin (`inputs/vaultsmith-facts.md`, fact 3). So: the
  builder writes no placeholder pin and leaves out of `used_by` both `test-strategy`, which names a
  vault skill only as the owner of a check, and `epic-planning`, which names none after DEC-5.
- **DEC-4** A skill that names a vault skill must say what to do when it is missing, and "the plugin
  is not installed" is the wrong test while the bundle still provides the skill: it would offer a
  second copy. The fallback sentence is: "If `<a vault skill an agent lists>` is not among your
  available skills, it is not installed: it ships in the plugin `vaultsmith`, which needs
  `meaningfy-core` from the marketplace `meaningfy-ws/skillery#releases`. Offer its install (`<the
  commands dependencies.yaml records>`); if the person declines or cannot reach the plugin, go on
  without it and say what is lost: `<the one thing this skill hands over>`." Because: it tests the
  skill and not its home, so it is right before and after the removal and is written once; it
  follows practice 5 of the lean standard and adds the case of a person without access. The skill
  tested is one an agent lists: four vault skills are only typed by the person, and a test on one
  of them would be true for a person who has the bundle. So: the builder writes it once in each of
  the five skills that keep naming a vault skill, in `SKILL.md`, covering that skill's references,
  with one concrete loss taken from that skill's own hand-over. Not: offering the bundle until the
  removal, because every file would be edited a second time.
- **DEC-5** Issues 831 and 832 also ask that facts move to "the vaultsmith base schema" and
  `vault check`. Skillery cannot check what the released plugin holds, and may not copy it. The
  references say only: the skill's name, that it is a skill of the plugin `vaultsmith`, and the
  fallback. Because: a name and a home are true in both states; a statement about the plugin's
  insides is true at the earliest with the release that ships it. So: the builder removes "when the
  vault-assistant bundle is installed" and "needs the vault-assistant bundle", writes no sentence
  about schema, kinds or commands of the plugin, and drops a bracket that says what
  `vault-conventions` owns, since that differs between the two homes
  (`inputs/vaultsmith-facts.md`). `epic-planning` names the `work-shape` note as a note of the
  team's vault, without `vault-conventions`. `skills/skill-orchestration/references/vault-assistant.md`
  keeps its name while the bundle exists, because a check ties it to the bundle's name. The rename
  and that half of issue 831 go to `remove-vault-assistant`.
- **DEC-6** A removal with no warning breaks users, and the release method asks for a deprecation in
  a minor release before a removal in a major one. The bundle is announced as deprecated now, in
  `CHANGELOG.md` (under *Deprecated*), in the bundle's description in `bundles.yaml`, in a
  hand-written section of its page and in one line of `README.md`. Because: the announcement is
  true today and costs the user nothing; the removal itself is published only after vaultsmith
  0.2.0. So: the builder writes these facts, which the migration note of the removal repeats in the
  past tense:
  1. The nine skills, by name, move to the plugin `vaultsmith`; the bundle leaves skillery in a
     major release, not before vaultsmith 0.2.0. Until then there is nothing to do.
  2. At the removal, in this order: uninstall the bundle
     (`claude plugin uninstall vault-assistant@meaningfy-skillery`), then run the two install
     commands of DEC-3. Never keep both: each skill would be listed twice.
  3. The skill names stay the same, and the notes of the vault are not touched by either step.
  4. The repository of `vaultsmith` is private. A user without access loses the nine skills and
     their updates at the removal; the other skillery skills go on, and five skills of
     `meaningfy-core` say what is missing, the sales skills do not (D-26). Such a user can stay on
     the last release that holds the bundle by pinning the marketplace to its tag (`#vX.Y.Z`),
     which also holds every other bundle at that release. The note offers no access to the
     repository (the owner, 2026-12-29, D-30).
  5. The migration note names the vaultsmith release that `dependencies.yaml` pins on that day.
- **DEC-7** While two copies exist, an edit here makes them drift, and planned vault work would
  land in the home that is leaving. From this EPIC on, the nine `skills/vault-*` folders are not
  changed here, a fix that blocks a release excepted; the deferred rows `add-vault-local-config`
  and `vault-lifecycle-method` leave `openspec/roadmap.yaml`, with a dated note that vault work
  belongs to `vaultsmith`. Because: the owner's direction of 2026-12-29 keeps skillery to building
  and development. So: the builder removes the two rows and adds the note; filing them in
  `vaultsmith` is the owner's and is not done here.
- **DEC-8** The removal makes every user of the bundle act, which the release method counts as a
  major version. This EPIC is a minor change; the major belongs to `remove-vault-assistant`.
  Because: here nothing a user has installed changes or disappears. So: the builder writes the
  changelog lines under *Added*, *Changed* and *Deprecated*, never under a breaking heading, and
  cuts no release; a release needs the owner's yes and is in neither EPIC.

## No-gos

- No deletion: the bundle's entry, its nine skills, its specs, probes, pages, use cases and tests
  stay. All of it is `remove-vault-assistant`.
- No edit of a sales, consulting or legal skill or page. Issue 833 goes with the move of sales.
- No change in `vaultsmith`, and nothing copied from it.
- No callable lint, probes or evaluation runner for other repositories (issue 690).
- No changed skill description, so no new trigger probe; no new check or lint.
- No statement about what vaultsmith 0.2.0 holds, and no reason for its date.
- No release, and no change of `VERSION`.
- No decision on the vault use cases, ADR-0036 or ADR-0037: their status changes with the removal.

---

## What Changes

- `dependencies.yaml`: one entry, `vaultsmith`; generated: `external-dependencies.adoc`,
  `bundles/index.adoc` and the pages of the bundles that hold a skill of `used_by`.
- `skills/rulebook/SKILL.md`, `skills/rule-learner/SKILL.md`, `skills/rule-steward/SKILL.md`,
  `skills/meaningfy-voice/SKILL.md`, `skills/skill-orchestration/SKILL.md`: the vault skills named
  at the plugin, the fallback sentence. `skill-budget.yaml`: an exception for `rulebook`.
  `meaningfy-voice` and `skill-orchestration` also say that the skills only the person can start are
  installed whenever `vault-conventions` is listed (D-24).
- `skills/epic-planning/SKILL.md`: the `work-shape` note named without a vault skill.
- `bundles.yaml` (the description of `vault-assistant`), the bundle's page, `README.md`,
  `CHANGELOG.md`: the deprecation.
- `openspec/roadmap.yaml`: two deferred rows removed, a dated note.
- `tests/test_rulebook.py`: the tests that read the bundle keep what they prove without it.
- `evidence/removal-list.md`: the hand-over to `remove-vault-assistant`.

## Capabilities

### New Capabilities

None.

### Modified Capabilities

None: no requirement of a living spec changes. The specs that name the bundle change with the
removal.

## Impact

Users of `vault-assistant` read a deprecation and need not act. Users of `meaningfy-core` and
`meaningfy-sales` see `vaultsmith` as an optional dependency. `remove-vault-assistant` starts
from `evidence/removal-list.md`.
