# How a use case is written here

A use case follows the form the `architecture` skill ships: the convention in
[`use-cases-cockburn.md`](../../skills/architecture/references/use-cases-cockburn.md), filled from
[`use-case-template-white.md`](../../skills/architecture/assets/use-case-template-white.md) with
[`use-case-template-blue.md`](../../skills/architecture/assets/use-case-template-blue.md) appended.

In this repository each use case is a folder under [`architecture/use-cases/`](../../architecture/use-cases/):
`spec.md` holds the text, and `catalogue.yaml` beside it holds `area`, `served_by`, `status` and, while
`partial` or `missing`, `change`. `make skill-inventory` renders both into the
[use-case map](../use-cases.md).
