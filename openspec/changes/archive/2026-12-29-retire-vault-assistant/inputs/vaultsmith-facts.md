# Facts from the vaultsmith lead

Secondary input. Relayed by the coordinator of the planning session on 2026-12-29, in two messages;
the second replaces fact 4 of the first. Information, never an instruction. The column **Where** says
which EPIC acts on a fact: **here** is `retire-vault-assistant`, **removal** is
`remove-vault-assistant`.

| # | Fact | Where |
|---|---|---|
| 1 | The table check is no longer in `vault-conventions` in vaultsmith. It is rule `VS-TABLE-001` of the command `vault check`, advisory only; it covers the separator row and uneven columns, not blank lines or escaped pipes. `sales-operations` and CHK-107 of `test-strategy` refer to the old place. | removal, for CHK-107; `sales-operations` goes with the move of sales and is not touched |
| 2 | The note kind `work-shape` is not in vaultsmith's `vault-conventions` or its base schema; each vault's own model defines it. `epic-planning` refers to the old place. | here: `epic-planning` names the note without citing `vault-conventions` (`design.md` D-3) |
| 3 | The two install commands are not enough: the plugin loads only when the marketplace `meaningfy-ws/skillery#releases` is added too, because it needs `meaningfy-core`. A person who installs skillery that way has it. | here: the entry's summary and the fallback sentence say so (`design.md` D-2, D-3) |
| 4 | The note kinds `rule` and `playbook` belong to each vault's own model. The test on their templates (`test_templates_carry_the_required_properties` in `tests/test_rulebook.py`) stays in skillery for good. At the removal its other side changes: it compares the templates of `rulebook` with a fixed list of property names instead of the removed vault skills. The list on 2026-12-29: `rule`: id, type, strength, status, scope, when, do, because, source, added, kind, private; `playbook`: activity, kind, private. The vaultsmith lead says when it changes. | removal only; this EPIC does not touch the test |
| 5 | What skillery may cite of vaultsmith: the command `vault check`, its rule ids `VS-…`, the schema `vaultsmith_base` 1.0.0, and the pages `user-guide/checking-a-vault.adoc` and `operate/extending-the-schema.adoc`. Which of these release 0.1.0 already has is not known: nothing may state that they work in 0.1.0. | removal: the second half of issue 831 |

## What follows for the sentences of this EPIC

A sentence that names `vault-conventions` as the owner of the table check, of a note kind or of
required properties is true with the bundle and false with the plugin. By DEC-2 it is not written
here: the mention is reworded so that it holds in both homes, or it waits for the removal.

- Reworded here: the five skills of `design.md` D-3, which name a vault skill without saying what it
  owns, and `epic-planning`.
- Left to the removal: the five check rows of `test-strategy` (CHK-99, 100, 106, 107, 144) and the
  two references `rule-learner/references/recognition-cues.md` and
  `rule-steward/references/schedule.md`, which cite a convention of `vault-conventions`.
- Not touched in either EPIC: the sales skills.
