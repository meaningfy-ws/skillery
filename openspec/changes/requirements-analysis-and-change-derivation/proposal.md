# EPIC: Requirements analysis and change derivation

**Status: pseudo-EPIC.** It delivers no capability itself. It holds requirements and idea
specification files as input, analyses them, and derives new EPICs from them, in this repository
or in another one.

## Why

Requirements and ideas arrive as files before anyone knows which repository or EPIC they belong to.
They need one place to rest, and a traceable path from each requirement to the EPIC that carries it.

## Appetite

**Open.** It stays open while inputs arrive and derivations are made. Which derived EPICs go to this
repository and which to another is not decided yet; the first analysis decides it, with the owner.

## Solution outline

- Inputs rest in `inputs/`, unedited.
- Analysis records, per requirement, the target (this repository or another) and the derived EPIC.
- Each derived EPIC cites this change as its parent.

## Not in scope

Implementing any requirement here. Each derived EPIC does that.
