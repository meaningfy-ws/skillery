# Acceptance report: workflow-contract

Repository meaningfy-ws/skillery, change `openspec/changes/workflow-contract`. Written 2026-12-16.
Terms: a *workflow file* is a JSON file in a skill that lists the phases of an activity (for example
"shape an EPIC", where an EPIC is a planned piece of work); a *bundle* is a group of skills installed
together; *core* is the bundle `meaningfy-core`; *navigator* is the tool that enforces a workflow
inside a session; a *lint check* is an automatic repository check run by `make lint`.

## 1. In short

Before this EPIC, no phase of any workflow said what it needs to read, who challenges its output,
which model runs it or what starts the next session, and nothing checked that a skill a phase names
is actually installed. Now the workflow format is defined once as a JSON Schema in core, navigator is
pinned to it, and all 9 default workflow files (50 phases) carry `loads`, `proponent`, `opponent`,
`model` and `next` per phase and a `decisions` policy per workflow. Five lint checks enforce this and
now block a merge. For someone installing skillery: installing a bundle now also installs core and
the bundles it requires, so what a workflow loads is present.

## 2. What was done

- **Stage 1, [PR 573](https://github.com/meaningfy-ws/skillery/pull/573):** the schema, and
  navigator accepts and checks the new keys; a shared case file keeps the two in agreement.
- **Stage 2, [PR 640](https://github.com/meaningfy-ws/skillery/pull/640):** five lint checks (advisory
  at first), a rule that a phase may load only skills its bundle can reach, the stricter rule for
  partial overrides, and the bundle generator writing `dependencies` into each installed manifest.
- **Stage 3, [PR 644](https://github.com/meaningfy-ws/skillery/pull/644):** the 9 default workflow
  files migrated to the new keys.
- **Stage 4, [PR 645](https://github.com/meaningfy-ws/skillery/pull/645):** the five checks became
  blocking; the development docs and the CHANGELOG describe the schema, the phase contract and the
  install change.

## 3. How it was done

Four stages, each a pull request into `develop`, tests first, with `make validate` green and a
review before every merge. The plan was gated before delivery. Because the owner was away, the plan's
decisions and the delivery decisions were taken by recommendation (section 4).

## 4. Decisions to vet

- **DEC-2 to DEC-17 (plan):** taken by recommendation while the owner was away; DEC-2, 11, 14, 15 are
  already the owner's. Consequence: schema shape, `loads`, `next` and check levels stand on my
  recommendation. Recommendation: accept.
- **DEC-18 to DEC-23 (the 2026-12-16 re-shape):** the bundle-reach rule, rendering `dependencies`,
  the `extends` rule, and the placeholder opponent ids. Consequence: installs change (below).
  Recommendation: accept.
- **DEC-24:** appetite raised to VERY LARGE (the owner chose it). No vetting needed.
- **Delivery D-9 to D-20 (decisions log):** a name-only override loads as an override of that name; the
  review findings under the floor go to issues 574 and 641 unfixed; advisory deadlines of 2026-12-30
  (now moot, the rows are blocking); stage 3 continued an earlier session's edits. Recommendation:
  accept; fix the two issues later.
- **Opponent lists (OQ-6):** 34 of 50 phases name `none_yet` placeholders (`phase-opponents`,
  `commercial-opponents`) because no real opponent exists yet. Consequence: the field is present but
  the challenge is not. Recommendation: accept now, fill them in their own EPICs.

## 5. Demo and assessment

The EPIC changes the install use case, so I ran its two local @manual scenarios (the third is
desktop-only, OQ-8) against the success measure: the five checks pass on the catalogue, and an
install brings in the bundles a workflow loads.

- `claude plugin validate` on all 9 bundles: all pass; 8 print one warning that symlinks in the
  bundle folder are not read. None mentions `dependencies`, so the key is kept.
- Throw-away install of `meaningfy-sales@meaningfy-skillery` into an empty configuration: the CLI
  reported "+ 2 dependencies" and `claude plugin list` showed `meaningfy-sales`, `meaningfy-core` and
  `meaningfy-consulting`, all enabled.
- `make lint`: exit 0 with the five checks blocking.

Verdict: the scenarios hold. The symlink warning is new information for OQ-8: a copy that is
synced rather than read in place may not follow them.

## 6. Measurements

No measure defined.

## 7. Left open

- **OQ-8:** the @manual scenario "A synced copy keeps the bundle enabled" needs the owner on the
  desktop app before the next release; this also decides whether the symlink warning matters.
- **Install change (RISK-7):** every non-core bundle now pulls in core; the owner approves before release.
- OQ-1 (`loads` replacing `expect`/`allow` in navigator), OQ-4, OQ-6, OQ-7 (vetting, section 4).
- Issues 574 (items 2 to 7) and 641: review findings under the floor; two `todo` attack tests.
- A test fails with `TMPDIR` on `/home` (a git message differs across filesystems); not a regression.

## 8. Your answer

Reply `accept workflow-contract` or `reject workflow-contract: <what is wrong>`.
