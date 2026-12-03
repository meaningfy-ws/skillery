# Preflight, stage 2 (task 0.2 and task 2.1)

Run 2026-12-03 on branch `feat/143-plan-invariants` at `517f8fc`. `develop` is `d6404e8`, which
holds PR #420 (commit `a7630ae`, the #417 fix). Compared against `design.md#context`, written on
`0deed86`.

## Task 0.2: the Context against the files

| Check | The Context says | Found | Result |
|---|---|---|---|
| #417 fix merged | `epic-planning` steps 7 and 8 are edited by it; stage 2 writes on top | `d6404e8` contains #420 (`a7630ae`); #417 is closed. Step 7 now reads "at LARGE and above one subagent attacks ..., at TINY to MEDIUM you attack it inline"; step 8 reads "run 1 by one subagent at LARGE and above, inline at TINY to MEDIUM; run 2 always inline" | same (start condition of D-55 met) |
| `epic-planning` SKILL.md size | body 12,914 bytes | 13,012 bytes for the file (12,914 at `0deed86`, +98 from #420) | different |
| `epic-planning` references | 6,036 bytes | `golden-thread.md` 3,645 + `seed-intake.md` 2,391 = 6,036 | same |
| Steps 2 and 6 (where D-4 writes) | untouched by #417 | step 2 at lines 43-57, step 6 at lines 72-78; neither changed by #420 | same |
| Step 8 accepted-gap route | "An accepted gap is a `DEC-` in `design.md`" (D-52: step 8 is not edited) | present, lines 88-91, unchanged in wording | same |
| `clarity-gate` SKILL.md | 3,906 bytes; *Quick Start* allows "one exception: a gap the developer explicitly accepts" | 3,906 bytes; the sentence is at lines 37-39 ("The one exception: a gap the developer explicitly accepts, recorded as a decision") | same |
| Checklist | 3,324 bytes, 13 items, owner may accept from 8.8 in *Reading the score* | 3,324 bytes; 13 items (7 + 6); item 10 is "Test cases placed"; the 8.8 row is "the owner may accept a score from 8.8 as good enough; the gate never does on its own" | same |
| Design template | no `## Invariants` | headings: Context, Goals / Non-Goals, Decisions, Algorithm / approach (with `### Anti-patterns`), Error matrix, Risks / Trade-offs, Open Questions | same |
| `schema.yaml` | lists the design sections | the `design` artifact's instruction holds a "Sections:" bullet list (Derives from, Context, Goals / Non-Goals, Decisions, Algorithm / approach, ...) | same |
| `technical-writing` | body 6,409 bytes, no `references/` | 6,409 bytes; folder holds `SKILL.md` and `assets/` only | same |
| Tester's brief | "one property per invariant in the PLAN's `## Invariants` section, or per error-matrix row where it has none" | `team-and-briefs.md` lines 131-132, same words | same |
| Tester condition | at MEDIUM, stage changed code and an `## Invariants` row has a *Test* cell starting `tester` | `stage-loop.md` step 1, lines 17-20: "from MEDIUM up, the stage changed code and either a PLAN `## Invariants` row for it has a *Test* cell starting `tester`, or the lead records a `D-n` asking for it" | same (the Context omits the `D-n` alternative, which D-50 already uses) |
| Last `CHK-` id | `CHK-148` | highest in `skills/test-strategy/references/` is `CHK-148` | same |
| Facts base | `develop` at `0deed86` | `develop` at `d6404e8`; the two later commits touch the change's `design.md` and `evidence/acceptance.md` only, apart from #420 | different (base moved) |

### Proposed D-n texts (the lead numbers and records them)

- **Proposed D-n (size and base):** The preflight of 2026-12-03 found `develop` at `d6404e8`, with
  the #417 fix (PR #420) merged, so D-55's start condition for stage 2 holds. `epic-planning`
  SKILL.md is 13,012 bytes, not 12,914 (PR #420 added 98); its references stay at 6,036. Steps 2
  and 6 are untouched by #420, and step 8's accepted-gap route is unchanged, so D-4 and D-52 apply
  as written. The headroom to the 24,576 budget is counted from 13,012.
- **Proposed D-n (tester condition):** The tester condition in `stage-loop.md` step 1 also admits a
  `D-n` asking for the tester when no `## Invariants` row names it; the Context states only the row
  form. D-50 already relies on the `D-n` form, so no design text changes; the Context line gains
  "or the lead records a `D-n`".

No other difference.

## Task 2.1: stage 2's preflight (`shaping.md` and the `epic-shape` delta)

| Check | Found | Result |
|---|---|---|
| `skills/test-strategy/references/shaping.md` `ROB` gap row | line 20: `ROB` · "which invariants must hold, and how they reach the tester" · `epic-planning` · none yet · none yet · the adversary · `gap → C`. The other `ROB` row (line 19) is `exists`, `CHK-64` "Attack the PLAN" | as assumed |
| Live `openspec/specs/epic-shape/spec.md` has the requirement the delta MODIFIES | `### Requirement: The EPIC and PLAN templates speak plain language` at line 26 | present |
| MODIFIED block starts from the live text | The delta's first two sentences are the live sentences word for word, with one added clause "except that the `design` template gains the one heading `## Invariants` (activity-test-profiles DEC-5)"; the live requirement's two scenarios (*The parent citation is asked for in plain words*, *Headings are unchanged*) are kept and a third (*The design template's one new heading*) is added | yes, so the MODIFIED text carries the full live content |
| MODIFIED header is the only one | the delta has one MODIFIED requirement; its four ADDED names (*The shaping interview asks for invariants*, *The PLAN records invariants*, *Invariants reach the tester*, *The gate checks every write path*) do not exist live | as assumed |
| Live spec changed since the delta was written | last commit on the live spec is `4cfa766` (an archive); `git diff 0deed86 HEAD` shows no change to `openspec/specs/epic-shape` or `skills/test-strategy` | no change |

Result: no `D-n` is needed for task 2.1.
