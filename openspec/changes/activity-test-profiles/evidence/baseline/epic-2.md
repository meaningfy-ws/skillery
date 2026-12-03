# EPIC: Rename a skill's Quick Start heading to Example

## Appetite

TINY.

## Why

The heading *Quick Start* in the `clarity-gate` skill promises a start-up path, but the section is a
worked example. The name should say what it is.

## Solution outline

In `skills/clarity-gate/SKILL.md`, rename the heading `## Quick Start` to `## Example`. The text under
it stays as it is. Nothing else in the skill changes.

## Key decisions

- **DEC-1**: Only the one heading is renamed. Rejected: renaming the heading in every skill, because
  each skill is judged on its own.

## Rabbit-holes

- Links that point to the old heading anchor need a check.

## No-gos

- No change to the text under the heading.
- No change to any other skill.
