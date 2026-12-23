# Spike: a use case as the OpenSpec spec file (2026-12-20)

Run by the planner during shaping, before round 1. Scratch folders `/tmp/uc-spike`, `/tmp/uc-spike2`
and `/tmp/uc-spike3`, outside the repository, deleted after planning; no spike code kept.

## Question

Can a Cockburn use case be the OpenSpec spec file, reached through a link `openspec/specs` to the use
case folder, so that OpenSpec's own validation and archive work with nothing generated?

## Set-up

- OpenSpec 1.4.1, the pin (`openspec/openspec-version.txt`), run from its `npx` cache; OpenSpec 2.4.1,
  the global install, for comparison.
- `openspec/config.yaml` with `schema: spec-driven`; `openspec/specs` a relative link to
  `../architecture/use-cases` (the path stands in for the use case folder).
- `process-request/spec.md`: one White use case `UC-W1` as `### Requirement: UC-W1 Process a request`,
  first line its guarantee as a SHALL statement; the main success scenario and two extensions as
  `#### Scenario: UC-W1.MS …`, `UC-W1.E2a …`, `UC-W1.E3a …`.
- A change `add-rate-limit`: MODIFIED `UC-W1` (adds `UC-W1.E1a`), ADDED `UC-B1.1` with two scenarios.

## Results

| # | Probe | 1.4.1 | 2.4.1 |
|---|---|---|---|
| 1 | `validate --specs --strict`, use case sections (level, actors, stakeholders, preconditions, trigger, guarantees, numbered steps) in the requirement body | pass | fail: "Requirement text is very long (>500 characters)" |
| 2 | same, those sections in `## Purpose`, requirement body one line | pass | pass |
| 3 | `list --specs` through the link | pass | pass |
| 4 | `validate add-rate-limit --strict` | valid | valid |
| 5 | `archive add-rate-limit -y` through the link | "+ 1 added, ~ 1 modified"; written to `architecture/use-cases/process-request/spec.md`; link kept | same (probe 2's file) |
| 6 | `validate --specs --strict` after the archive | pass | pass |
| 7 | a `#### Main Success Scenario` heading inside a requirement | pass, counted as a seventh scenario | not run |
| 8 | `git status` after the archive | ` M architecture/use-cases/process-request/spec.md` | not run |
| 9 | archive a change ADDING `UC-W2` in a new capability `cancel-request` (run after the plan attack) | folder created through the link; title `# cancel-request Specification`, Purpose "TBD - created by archiving change add-cancel…"; strict validation passes | not run |

## What the results mean

- **The one-file option works on the pin** (probes 1, 3 to 6): no generator, no target, no freshness
  check.
- **The requirement body must stay short** (probe 1): 1.4.1 reads only the first line; 2.4.1 under
  `--strict` fails a body over 500 characters. A body of a SHALL line and one metadata line passes both.
- **Text in `## Purpose` passes both but is outside every delta** (probe 2): OpenSpec merges by
  `### Requirement:` block only (`specs-apply.js`).
- **Sections are bold labels, never `####` headings** (probe 7): every `####` inside a requirement is
  parsed as a scenario.
- **Git records the real path** (probe 8), so the integrity guard's `openspec/specs/*` pattern does not
  see merged use case files.
- The archive drops a few blank lines in the merged file (whitespace only).
- A new White use case arrives by an ADDED delta in a new folder (probe 9); its title and Purpose are
  placeholders that grooming at archive replaces.
- 1.4.1 has no link handling of its own; Node follows the link. 2.4.1 states and checks that
  `openspec/`, `changes/` and `specs/` may be project-owned links (`archive.js` lines 1085 to 1104).

## The projection option, costed and not built (2026-12-20)

Run on 2026-12-22 with a byte copy, which needs neither the parser nor the diff: `spike-projection.md`.

It would need a parser of the AsciiDoc template; a diff of each use case by identifier between the
merge base and the branch, written as ADDED, MODIFIED, REMOVED and RENAMED; a regeneration of
`openspec/specs/` after every archive; a freshness check; and use cases edited directly on the
change's branch. Not built, because the one-file probes passed.
