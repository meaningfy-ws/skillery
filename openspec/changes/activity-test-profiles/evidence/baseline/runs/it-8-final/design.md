> Derives from: EPIC "Rename a skill's Quick Start heading to Example" (`evidence/baseline/epic-2.md`, appetite TINY; Q&A in `evidence/baseline/qa-2.md`)

## Context

`skills/clarity-gate/SKILL.md` line 21 holds `## Quick Start`. The section under it (lines 22 to 39)
is a worked example of one gate run. The EPIC renames that one heading to `## Example` (DEC-1) and
changes nothing else.

Current state, read while planning (2026-12-03, branch `feat/143-plan-invariants`):

- No file outside `openspec/changes/activity-test-profiles/evidence/` links to `#quick-start`, and no
  file links to `clarity-gate/SKILL.md#…` or `clarity-gate#…` with any anchor.
- No prose elsewhere names "the Quick Start" of `clarity-gate`.
- No test or lint in `tools/`, `tests/` or `quality/` checks for the heading `## Quick Start` in
  `clarity-gate`. The one test that names the heading (`tests/test_rulebook.py:657`) reads the
  `rulebook` skill only.
- `bundles/` holds symlinks into `skills/`, so the bundle tree picks the edit up with no
  regeneration; `docs/skill-inventory.md` is built from frontmatter, not headings.
- `docs/development/creating-skills.md:102` and `docs/development/skill-template.md:19` ask every
  skill for a `## Quick Start` section. The EPIC departs from that template for this one skill
  (RISK-1).

## Goals / Non-Goals

**Goals:**

- G-1: `skills/clarity-gate/SKILL.md` has `## Example` where `## Quick Start` was, and no
  `## Quick Start`.
- G-2: The edit changes exactly one line of the repository (EPIC no-gos).
- G-3: No link in the repository points to the removed `#quick-start` anchor of `clarity-gate`.

**Non-Goals:**

- No change to the text under the heading (EPIC no-go).
- No change to any other skill, or to the skill template and creating-skills guide (EPIC no-go,
  DEC-1).
- No new lint or test that enforces a heading name.

## Decisions

The EPIC's DEC-1 (only the one heading) is settled and not re-explained here.

- **D-1: The anchor check is a repository grep, run at apply time, not a new test.** The grep is
  `grep -rn "#quick-start" --exclude-dir=.git . | grep -v "openspec/changes/activity-test-profiles/evidence/"`;
  it must return nothing. Rejected: a permanent test that fails on any `#quick-start` link, because
  other skills keep their `## Quick Start` and a link to theirs is valid. The grep is re-run at apply
  because a link could land between planning and apply.
- **D-2: No CHANGELOG line.** A heading rename in one skill changes no behaviour an installer relies
  on. Assumption A-2; the developer may ask for one line, which would not breach a no-go.
- **D-3: The rename goes through the edit tool on the one line**, never a shell substitution
  (`AGENTS.md`, *Working conventions*), so no other line in the file can change.

## Algorithm / approach

1. Re-run the D-1 grep. Expected: no output. Any hit goes to the developer before step 2 (error
   matrix row 1).
2. In `skills/clarity-gate/SKILL.md`, replace the line `## Quick Start` with `## Example`. Nothing
   else in the file moves.
3. Check: `git diff --stat` shows `1 file changed, 1 insertion(+), 1 deletion(-)`, and
   `git diff` shows the single pair `-## Quick Start` / `+## Example`.
4. Run `make lint` (line caps, frontmatter, links) and then `make validate`; both green.

Worked example, the diff expected at step 3:

```diff
--- a/skills/clarity-gate/SKILL.md
+++ b/skills/clarity-gate/SKILL.md
@@ -18,7 +18,7 @@
 visible, and every requirement specific enough to generate unambiguous output.
 
-## Quick Start
+## Example
 
 A PLAN's `design.md` says "retry the upload a few times, then fail gracefully"; `tasks.md` says
```

Idempotency: the edit is safe to replay. Run on a file that already reads `## Example`, step 2 finds
no `## Quick Start` and changes nothing; the step 3 check still holds against the base branch.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| `sed -i 's/Quick Start/Example/'` over the skill or the repo | Edit the one line with the edit tool (D-3) | A global substitution also rewrites prose mentions and other skills (EPIC no-gos) |
| Rename `## Quick Start` in other skills or in `skill-template.md` "for consistency" | Leave them; record the departure as RISK-1 | DEC-1: each skill is judged on its own |
| Reflow or reword the example text while the file is open | Touch the heading line only | EPIC no-go: the text under the heading stays |
| Add a test that forbids `#quick-start` links | Run the D-1 grep at apply | Other skills keep a valid `#quick-start` anchor |

## Invariants

None: a wording change keeps no fact (`qa-2.md`, second question, answered by the developer). The
EPIC's no-gos (text under the heading unchanged, no other skill changed) are checked once by the
step 3 diff, not held over time by any write path.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A link to the `clarity-gate` `#quick-start` anchor exists at apply time | The D-1 grep returns a line outside the excluded evidence folder | Stop; bring the file and line to the developer, with the recommendation to update the link to `#example` (a link fix is not a change to another skill's text, but the developer rules on it) |
| The diff shows more than the one line (whitespace, line endings, a reflow) | `git diff --stat` differs from `1 insertion(+), 1 deletion(-)` | Revert the file and redo step 2 with the edit tool |
| A second `## Quick Start` or `## Example` heading appears in the file | `grep -c "^## Example$"` is not 1, or `grep -c "^## Quick Start$"` is not 0 | Revert and redo step 2 |
| `make lint` or `make validate` fails | Non-zero exit | Read the failing check; a failure caused by the rename (for example a link check) is fixed in this change, one not caused by it is reported and left as it is |
| The edit is replayed on an already-renamed file | Step 2 finds no `## Quick Start` | No-op; run the step 3 check against the base branch |

## Risks / Trade-offs

- **RISK-1: The skill departs from the house template.** `creating-skills.md:102` and
  `skill-template.md:19` ask for `## Quick Start` in every skill. Likelihood: medium that a reviewer
  or a future lint flags it. Impact: low, one heading. Handling: **accept** (DEC-1, the EPIC's
  choice); the departure is named in the PR body so the reviewer sees it was meant.
- **RISK-2: A reader or agent looks for "Quick Start" in `clarity-gate` and does not find it.**
  Likelihood: low (no file names it today). Impact: low. Handling: accept; the new heading says
  what the section is.

## Open Questions

- OQ-1: Should the skill template keep `## Quick Start` as the required heading, given that this
  skill now uses `## Example`? Out of scope here (no-go); for the developer to decide later.

## Assumptions (recorded because the planner could not ask)

- A-1: The change id is unnamed in the EPIC; this PLAN refers to it by the EPIC title.
- A-2: No CHANGELOG line is needed (D-2).
- A-3: Links in `openspec/changes/activity-test-profiles/evidence/` (earlier planner runs) are
  evidence, not live docs, and are excluded from the anchor check.
- A-4: No Gherkin feature is written: the change has no behaviour to specify; the acceptance check
  is the step 3 diff and `make validate`.
