# Seed: hand-overs from the PLAN of `architecture-coverage` (2026-12-22)

Secondary input, never groomed. The hand-over part of the planning subagent's report on
`architecture-coverage`, as given to the lead on 2026-12-22. That PLAN is not gated and not
committed; its `design.md` (D-6 to D-8 there) is the source once it lands. **Not verified by the
shaper:** the worktree of `architecture-coverage` was not read.

## Surroundings gaps (its tables D-7 and D-8)

| Gap | Closed by |
|---|---|
| The archive step in `source-changes` D-4 reads "all seven tables", so new planned node or stakeholder rows would never become present | Hand-over to `source-changes` |
| A row edited after its read-back is not detected; the integrity guard does not watch `architecture/` | `source-changes` D-1 and D-2, with no extra line here |
| A missing included table passes the site build | `generated-views` D-7 |
| `build/architecture.ttl` has no drift check, and an old file stays after a failure | Partly: `generated-views` D-10 only tells the reader to regenerate it |
| Empty `guarded_by` or `mitigated_by` cells are found only by reading | A later change in `generated-views` |
| An old schema pin with a node row gives a traceback | `product-discovery` D-3 |
| Node rows are not compared with what is really deployed; nothing checks that a `RISK-n` was carried over | Accepted (`architecture-coverage` DEC-3, DEC-6) |

The `records` row in `tiers.tsv` stays as it is: off at Script, enforced at Standard and Critical.
The hand-overs are written only in that design; the other EPICs' files are unchanged, so someone
must pass them on.

## Shared files

Any order works; the second to land rebases (`architecture-coverage` D-6).

- **High risk:** `product-discovery` modifies the same two requirements of the
  `architecture-records` spec. An archive replaces a whole requirement, so the second to land must
  merge both texts.
- **Medium:** `check_records.py` and the fixture project, shared with `source-changes`. If
  `source-changes` lands first, `architecture-coverage` gains one task.
- **Low:** `records.yaml`, `check_records.py` and `render_records.py` with `product-discovery`;
  `docs/development/architecture-records.md` with `generated-views`;
  `living-specification/SKILL.md` with `source-changes` and `product-discovery`.

## Decision it asked of the owner

`source-changes` D-6 fails a development change that edits `risks.csv`. The owner's answer 3 to
`architecture-coverage` (2026-12-22) has exactly such a change write an `RK` row at its close. The
planner recommends that the check lets `risks.csv` pass. Not yet answered.

## Other points that touch this EPIC

- The planned text leaves `skills/architecture/SKILL.md` only 60 bytes under its lint limit
  (`architecture-coverage` RISK-3).
- The homes table in `living-specification` says risks live in the PLAN; `architecture-coverage`
  task 2.8 corrects it.
- Three included tables are shipped header-only so the site build stays clean
  (`architecture-coverage` D-3).
