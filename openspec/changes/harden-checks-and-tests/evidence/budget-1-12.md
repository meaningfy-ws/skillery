# Budget of `cosmic-python`, tasks 1.7 and 1.12 (D-47, D-52, D-61)

Measured with `tools/repo_lint/lint.py` `_prose_size` (body bytes, bytes of every file under `references/`). Limit 24,576.

| | Body | References | Total | Free |
|---|---|---|---|---|
| Before (at 4f6a978) | 7,364 | 15,233 | 22,597 | 1,979 |
| After the additions, before any cut | 7,364 | 18,606 | 25,970 | -1,394 |
| After the cut | 6,724 | 17,827 | 24,551 | 25 |

Additions: the `Checked by` column on four tables (60 values with the 21 checklist suffixes) and the `AP-SPARQL-FROM-STRINGS` row, 3,373 bytes. The cut is 1,419 bytes (25,970 to 24,551); no catalogue entry, checklist item or its meaning was dropped.

The cut, by place:
- `principles-and-anti-patterns.md`: header blockquote, `Cross-links` (three lines now one, the items `Delegates` already holds dropped), table separators, `PR-SSOT-DRY`, `PR-REUSE-COMPACT`, `PR-COMPONENT-FIRST`, `PR-CONFIG-DECOUPLED`, `BP-VALIDATE-AT-BOUNDARY`, `BP-EXCEPTIONS-MODULE`, `BP-CONSTANTS-HOME`, `BP-DOMAIN-REVEALING-NAMES` (list of banned names cites `AP-GENERIC-MODULE-NAMES`), and the Why or Fix cells of three anti-patterns.
- `testing-checklist.md`: the `The report` section (a pointer to `epic-delivery`'s brief template) and the five repeated values of items 17 to 21 written short.
- `SKILL.md`: `Before you hand over` table as one paragraph, the line on input validation (the rule stays in `BP-VALIDATE-AT-BOUNDARY`), the component-organisation and book-rule-set wording, the `Related` list (skills already named under `Delegates` are not repeated).

## After the fix pass (F-2, F-3)

Measured with `_prose_size`. Limit 24,576.

| | Body | References | Total | Free |
|---|---|---|---|---|
| Before the pass (at eba58b8) | 6,724 | 17,827 | 24,551 | 25 |
| Added (table restored, "context in") | +229 | 0 | +229 | |
| Cut | -99 | -107 | -206 | |
| After | 6,854 | 17,720 | 24,574 | 2 |

The cut, by place:
- `SKILL.md`: testing-checklist pointer, book-rule-set sentence, entrypoint composition-root clause, `Owns` line, "When not to layer", component-organisation and technology-bound DTO wording.
- `principles-and-anti-patterns.md`: header blockquote (the "new findings land here" sentence, which the Rules section of `SKILL.md` already says), `PR-SURVEY-FIRST` wording, the "a bit longer is fine; cryptic is not" sentence of `BP-DOMAIN-REVEALING-NAMES`.
- `testing-checklist.md`: the opening paragraph.
