# Shaping record: use-case-requirements (2026-12-20)

Secondary input, never groomed. Shaped by a planner subagent, which cannot ask the owner: round 1
goes to the main session, which asks the owner and returns the answers.

## Input set

- `seeds/handover-living-specification.md` (pointer; sections listed there), `seeds/handover-modelling-architecture.md`
  (pointer), `seeds/session-brief.md` (verbatim).
- Method: `epic-planning` and its `seed-intake.md`, `plan-shapes.md` (kinds); `clarity-gate`; `bdd-gherkin`;
  `live-conversation`; `AGENTS.md`.
- The behaviour written today: `skills/architecture/references/use-cases-cockburn.md`,
  `skills/architecture/assets/use-case-template-white.adoc` and `-blue.adoc`, `skills/architecture/SKILL.md`
  (use case lines), `skills/bdd-gherkin/SKILL.md`, `skills/spec-stewardship/SKILL.md`,
  `skills/project-setup/assets/templates/docs/modules/ROOT/pages/requirements/index.adoc`.
- Spine: `skills/project-setup/assets/openspec-schema/meaningfy/schema.yaml` and `templates/spec.md`,
  `openspec/config.yaml`, `openspec/openspec-version.txt`, `openspec/schemas/roadmap-schema.yaml`
  (`starts_after` is a list), `skills/project-setup/scripts/scaffold.sh` (`OPENSPEC_PIN`),
  `skills/project-setup/assets/templates/root/Makefile.tmpl` (`OPENSPEC_VERSION`).
- Guard: `openspec/changes/integrity-guard/proposal.md` (worktree copy read only), the delivered
  `skills/project-setup/assets/templates/quality/check_test_integrity.py` on `develop`.
- OpenSpec 1.4.1 (`~/.npm/_npx/a153eccf7d0798e7/.../@fission-ai/openspec`): `dist/core/specs-apply.js`,
  `dist/core/archive.js`, `dist/core/validation/constants.js`, `dist/core/parsers/markdown-parser.js`.
  OpenSpec 2.4.1 (the global install): `dist/core/archive.js` lines 1085 to 1104.
- Precedent: `openspec/changes/archive/2026-12-20-shape-kinds/` (`inputs/qa.md`, the pointer form).
- Prose budget: `tools/repo_lint/lint.py` (`PROSE_BUDGET`), `skill-budget.yaml`.

## Facts found while reading (they correct or complete the brief)

- **F-1 The global `openspec` is 2.4.1, not 1.4.1.** `/home/lps/.npm-global/bin/openspec --version`
  prints 2.4.1. The pin is 1.4.1 (`openspec/openspec-version.txt`, `scaffold.sh` `OPENSPEC_PIN`,
  `Makefile.tmpl` `OPENSPEC_VERSION`), run through `npx`; its cached copy is in `~/.npm/_npx/a153eccf7d0798e7`.
- **F-2 The symlink comment is 2.4.1's only.** 1.4.1's `archive.js` (317 lines) has no symlink
  handling: it reaches `openspec/specs` by path and Node follows the link. 2.4.1 states that
  `openspec/`, `changes/` and `specs/` may be project-owned links and checks them
  (`assertPathWithinAllowingLinkedLeaf`); `archive/` may not leave `changes/`.
- **F-3 The merge unit is the requirement block.** `specs-apply.js` matches `### Requirement:` headers by
  name; MODIFIED replaces the whole block, scenarios included. Text outside `## Requirements`
  (the `## Purpose`) is never touched by a delta.
- **F-4 Every `####` heading inside a requirement is a scenario.** A `#### Main Success Scenario`
  section heading was counted as a seventh scenario (spike). Use case sections must be bold labels,
  not `####` headings.
- **F-5 Requirement length.** 1.4.1 reads only the first line as the requirement text (SHALL or MUST
  required there). 2.4.1 reads the whole body before the first scenario and, under `--strict`, fails
  a body over 500 characters.
- **F-6 OpenSpec files are Markdown named `spec.md`, one folder per capability.** The use case
  templates are AsciiDoc (`.adoc`) and the scaffold's site is Antora, which renders AsciiDoc only.
- **F-7 The guard misses files reached through the link.** Git records the real path, so a merged use
  case appears as `<use case folder>/<capability>/spec.md`, which `K4_GLOBS`
  (`*.feature`, `openspec/specs/*`, `openspec/changes/*/specs/*`) does not match. Delta files in a
  change still match.
- **F-8 Prose budget headroom** (body plus references, measured 2026-12-20, to be confirmed by
  `make lint`): `architecture` 41 bytes; `project-setup` 111; `epic-planning` 152; `bdd-gherkin` 19,469;
  `spec-stewardship` 18,611.
- **F-9 No test runs OpenSpec today.** `make validate-spine` runs the pinned `validate --all --strict`
  on the repository's own `openspec/` only; fixtures under `tests/fixtures/` are not validated.
- **F-10 `starts_after` is a list** in `roadmap-schema.yaml`, so an EPIC may start after two.

## Spike (run in phase A, 2026-12-20)

Scratch folders `/tmp/uc-spike`, `/tmp/uc-spike2`, `/tmp/uc-spike3`, outside the repository; no spike
code kept. `openspec/specs` is a link to `../architecture/use-cases`; one capability folder holds a
White use case (`UC-W1`) and, after the change, a Blue one (`UC-B1.1`), each a `### Requirement:`
whose first line is its guarantee as a SHALL statement; the main success scenario and each extension
are `#### Scenario:` blocks named with an identifier (`UC-W1.MS`, `UC-W1.E2a`).

| Probe | 1.4.1 (pin) | 2.4.1 |
|---|---|---|
| `validate --specs --strict`, use case sections in the requirement body | pass | fail: body over 500 characters |
| same, use case sections in `## Purpose`, requirement body one line | pass | pass |
| `list --specs` through the link | 1, then 2 requirements | 2 requirements |
| `validate <change> --strict`, delta MODIFIED UC-W1 (adds extension 1a) and ADDED UC-B1.1 | valid | valid |
| `archive -y` through the link | merged into `architecture/use-cases/.../spec.md`; link kept | same |
| a `####` section heading in a requirement | counted as a scenario | not run |

The archive also drops a few blank lines of the merged file (whitespace only).

A generated spec delta (option projection) would need: a parser of the AsciiDoc template; a diff of
each use case by identifier between the merge base and the branch, rendered as ADDED, MODIFIED,
REMOVED and RENAMED; a regeneration of `openspec/specs/` after each archive; a freshness check; and
the use cases edited directly on the change's branch, which is the edit the archive exists to avoid.
Not built: the one-file probes passed, so the projection was costed, not run.

## Round 1 (sent 2026-12-20)

Answers returned by the main session on 2026-12-20. Every answer below is a main session default,
shown to the owner; none is an owner answer.

| Q | Answer (main session default, shown to the owner) | Recorded as |
|---|---|---|
| Q0 appetite | MEDIUM | Appetite |
| Q1 one file or projection | A, one file. Its three costs (Markdown use cases, both templates rewritten, no use cases in the Antora site until `generated-views`) stated in plain words; listed for the owner at the close | DEC-1 |
| Q2 requirement form | B, compact | DEC-2 |
| Q3 identifier | A, `<UC id>.<key>`, never reused; the renumbering risk and the rule that an inserted step takes a new key | DEC-3, RISK-7 |
| Q4 sequencing | A, starts after `living-specification` and `architecture-records` archived | DEC-5 |
| Q5 guard | A, the guard also watches the link target | DEC-6 |
| Q6 failure case | A, the three copies in the files; the owner's account is the Why | DEC-7 |
| Q7 proof | A, pytest on a fixture with the pinned OpenSpec via `npx`, skipped when `npx` is absent | DEC-8 |
| Q8 risks | The four risks accepted as listed | RISK-1 to RISK-4 |
| Q9 invariants | Both accepted | INV-1, INV-2 |
| Confirmations 1 to 5 | Confirmed as written | proposal |

Sibling facts from the main session: `living-specification` joins the `meaningfy-architecture` bundle
and its home table states today's homes only, so DEC-10 is the first statement of behaviour's new
home. `architecture-records` decides the source folder path by spike (its `inputs/qa.md` Q-1, DEC-1)
and keeps the use case's typed fields as a register row; the scenarios are this change's. This change
writes "the use case folder" and cites that DEC-1.

After the plan attack: spike probe 9 (an archive ADDING `UC-W2` in a new capability creates the
folder through the link, placeholder title and Purpose, strict validation passes).

## Invariants, 2026-12-22 (the owner's answer, passed on by the lead)

- Asked by the lead: "INV-2: every use case id has its row in the architecture records. INV-3: no
  command (specs-project, specs-absorb, check-specs) loses hand-written text; an unsafe state writes
  nothing".
- Owner, 2026-12-22: "Confirm both: INV-2 and INV-3 stand as written and each gets a named test."
- INV-1 was not in that question; its answer until then was Q9 above, a main session default. The
  INV-2 of Q9 was the link's and is gone.
- Asked by the lead: "INV-1: every scenario id (such as UC-W1.E2a) is unique and matches the use case
  it sits in. Do you confirm it?"
- Owner, 2026-12-22: "Confirm: INV-1 stands as written; gate run 2 (9.1, scored by the planner) then
  passes."
