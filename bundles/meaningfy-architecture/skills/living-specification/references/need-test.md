# Need test

Before an EPIC is written, answer four questions from the repository itself (search, and the code
index where there is one), never from memory:

1. Is it already implemented, here or in a dependency? Where?
2. Is it really needed: by whom, and where is it used?
3. Is there an abstraction, helper, pattern or check to extend or align with? Its path.
4. What is the smallest change that serves the need, and what is left out on purpose?

Record `need: implemented <path> | no · needed by <who> at <where> | no · extends <path> | new,
because <reason> · smallest: <change>; left out: <what>` in `inputs/qa.md`. "Already implemented" or
"not needed" ends the EPIC, or cuts it to the part that is neither; tell the owner. The abstraction
to extend goes in the proposal's `**Extends:**` line with its path.
