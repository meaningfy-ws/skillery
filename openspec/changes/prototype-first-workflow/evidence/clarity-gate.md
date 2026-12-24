# Clarity gate

run 1, 2026-12-24, 9.2/10, pass

run 2, 2026-12-24, 9.1/10, pass

Run 2 gates the PLAN revised for the owner's answers (the diagram, the words file, the order before
the go, the 5.2.0 baseline). Inline (MEDIUM). Actionability 9, specificity 9, consistency 9,
structure 9.5, disambiguation 9, reference clarity 9. Item 10's invariants clause holds for INV-1 and
INV-2. Noted, not fixed: some references name a file or a decision id with no anchor; where the
diagram renders is an open choice of the owner, and the PLAN builds the recommended one.

## Plan attacks (inline)

| Counterexample | Result |
|---|---|
| An invented field marked `identifier: true` dodges the check | only `id` is exempt (D-3) |
| An existing slot attached to another class adds an unsaid field | slot use is an element (D-3) |
| Example values are invented; the check reads only the schema | RISK-1 |
| A repository with no `architecture/` folder is never exercised | manual scenario |
| The story file holds the agent's read-back, so a quote of it is self-sourced | a words file with only what the user typed (D-2) |
| Nothing may be written before the go, yet the diagram needs a model file | scratch folder until the go (D-1) |
| A corrected permissible value does not show in the diagram | said in the message; the example changed to an attribute |
| A change of screen medium replaces `prototype/` and the model with it | the model folder is kept (error matrix) |
