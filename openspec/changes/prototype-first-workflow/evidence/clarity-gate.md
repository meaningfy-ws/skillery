# Clarity gate

run 1, 2026-12-24, 9.2/10, pass

Inline (MEDIUM). Actionability 9.5, specificity 9, consistency 9, structure 9.5, disambiguation 9,
reference clarity 9. Item 10's invariants clause holds for INV-1 and INV-2. Fixed before scoring: the
source file of an answer (D-2) and a vague phrase in task 1.1. Noted, not fixed: some references name
a file or a decision id with no anchor.

## Plan attack (inline)

| Counterexample | Result |
|---|---|
| An invented field marked `identifier: true` dodges the check | only `id` is exempt (D-3) |
| An existing slot attached to another class adds an unsaid field | slot use is an element (D-3) |
| Example values are invented; the check reads only the schema | RISK-1, accepted beyond the read-back |
| The agent rewords the user in the story, then quotes itself | RISK-1; story and answers are read back (D-2) |
| A repository with no `architecture/` folder is never exercised | manual scenario added |
