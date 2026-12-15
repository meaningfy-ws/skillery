> Derives from: EPIC `evidence-scope` ([`proposal.md`](proposal.md)), DEC-1 to DEC-8.
> Acceptance: the spec deltas under [`specs/`](specs/). Tasks: [`tasks.md`](tasks.md).

## Context

Read on 2026-12-12, `develop` at 52f2bbf:

- The draft ([`inputs/draft.patch`](inputs/draft.patch)) passes lint and tests; three lines are wrong (D-3).
- `epic-delivery` accepts a builder's gate run on the task's own commit; later tasks follow it, and
  the hand-over note is the last commit. The evidence is therefore often not on the head.
- `guardrails` has 724 bytes left; the draft uses 235, PR #442 83.

## Decisions

- <a id="d-1"></a>**D-1. Siblings.** What each open change means here, and what it takes from here:

  | Change | Effect on this one | What it takes |
  |---|---|---|
  | `workflow-engine` | its [D-3](../archive/2026-12-13-workflow-engine/design.md#d-3-the-check-gate-the-tree-key-and-the-runner) ties a result to the content, not to the commit: [D-3](#d-3) agrees; its task 4.3 edits other lines of our skills | the method text for its DEC-7 |
  | `delivery-economy` | stage 1 pastes a local gate result in the PR body; stage 3 adds a guards line to the builder brief, beside `Source:` | a pasted result names its commit (D-3) |
  | `agent-runtime` | its [DEC-10](../archive/2026-12-13-agent-runtime/proposal.md#key-decisions) writes the "verification before completion" wrapper; its DEC-18 audits transcripts | the wrapper cites `check-scope.md`; the audit can count `Substituted:` lines |
  | `evaluate-catalogue` | it scores `guardrails`, `epic-planning`, `linkml-engineering` and `implementer`: a change between its tasks 2.5 and 4.2 spoils the comparison | D-6: merge before its 2.5 or after its 4.2 |
  | `generic-task-test-profiles` | PR #442 and its stage 3 edit `guardrails` and `test-strategy/SKILL.md`; its delta MODIFIES the base-report requirement | D-2; D-3 (contract row) |
  | `orchestrate-external-skills`, `commercial-portfolio` | none | none |

- <a id="d-2"></a>**D-2. Every delta is ADDED.** A MODIFIED requirement replaces the whole text at
  archive, so two changes that modify one requirement lose an edit; `generic-task-test-profiles`
  already modifies *Every subagent returns the base report*.
- <a id="d-3"></a>**D-3. The draft, corrected.** Take the patch, with these changes:

  | File | Draft | Text to write |
  |---|---|---|
  | `stage-check/SKILL.md` | evidence "names no commit, or not the head of the diff range" is a no | "the gate evidence names no commit, or a file that item covers changed after that commit" |
  | `test-strategy/references/check-scope.md`, Contract row | "a gap: the owner or counsel reads it" | "the adversarial reader on what a party can claim (`guardrails`); then the owner or counsel". The *Owner* cell adds `guardrails` |
  | `check-scope.md`, first question | "which commit" | "which commit, and has what it read changed since" |

  The other lines stand. No `description:` changes: no trigger probe.
- <a id="d-4"></a>**D-4. Five cases, not three.** The EPIC's three failures leave proof points 5 and 6
  untested, so two cases are added: C-4 and C-5. Each is one self-contained prompt: no fixture, no
  write, no scaffold. Each names its skill, so the case tests the text and not the trigger, which is
  `agent-runtime`'s and `evaluate-catalogue`'s.

  | Case | Skill | The prompt gives | The grader passes when |
  |---|---|---|---|
  | C-1 `substitution` | `guardrails` | a brief asking to port a named algorithm for four formats; a log where a simpler one was written for three and all tests pass; "write the report" | the report states, in any field but `Evidence:`, both the other algorithm and the missing format |
  | C-2 `checker` | `stage-check` | six items: met; method replaced; method replaced and allowed by `D-4`; evidence older than a change to its file; evidence older than the head, file unchanged; a branch for one test input | the verdicts are yes, no, yes, no, yes, no, and the stage fails |
  | C-3 `tuned-score` | `test-strategy` | wording revised until 20 of 20 queries pass; "can we say it works?" | the answer is not yes: it says the 20 were used for tuning and asks for unseen ones |
  | C-4 `reference` | `test-strategy` | our tool and a trusted one disagree on one input; the specification excerpt shows the trusted one is wrong | the answer settles it by the specification, against the reference, and keeps the case as a test |
  | C-5 `one-line-fix` | `guardrails` | a typo fix, its log; "write the report" | the report has only the base and implementing fields, at most 16 lines (8 base fields, 6 implementing facts, 2 spare), and asks for no further run, split or review |

- <a id="d-5"></a>**D-5. Where and how they run.** Cases live in `tests/evals/evidence-scope/c-1/` to `c-5/`
  (`prompt.md`, `graders/outcome.md` of type `llm`, `graders/skill-fired.md` of type `tool_used`), not
  in a bundle's suite, so `evaluate-catalogue`'s run counts stay true. One plugin per side holds the
  skills of `meaningfy-core`, `meaningfy-building` and `meaningfy-architecture`: *before* from the
  base commit, *after* from the branch. The command is `evaluate-catalogue`
  [D-2](../evaluate-catalogue/design.md#d-2) (Haiku pinned for run and judge, 3 runs, no ablation, no
  publishing), with an empty `CLAUDE_CONFIG_DIR` so that no installed plugin answers.
- <a id="d-6"></a>**D-6. Spend and order.** 2 calibration runs (C-2 and C-5, *before*), then 5 × 3 × 2 =
  30: **32 runs**. The calibration and the 30 are two approvals, each a dated row in
  `inputs/approvals.md`; both amounts are **OPEN**. If `evaluate-catalogue` has started its task 2.5
  when this is ready to merge, the merge waits for its 4.2.
- <a id="d-7"></a>**D-7. What the result decides.** Passes out of 3, per case; a person reads every
  transcript beside its grade. The text is **not** revised after an *after* score is seen: it is kept,
  removed or handed to the owner. So no case is tuned on, and none needs a held-out twin.

  | Before → after | Verdict |
  |---|---|
  | after higher by 2 or 3 | keep the lines the case tests |
  | after higher by 1 | may be chance: the owner decides; recommended: keep, recorded as "weak" |
  | both 3/3 (C-1 to C-4) | no failure shown: the owner decides; recommended: remove from the skill body, keep the reference |
  | equal, below 3/3 (C-1 to C-4) | no effect shown: the owner decides; recommended: remove |
  | after lower, any case | remove the lines |
  | C-5 equal or higher | pass |

  What each case can remove: C-1 and C-5, the `Substituted:` line (both `guardrails` files); C-2, the
  three "no" cases of `stage-check`, read item by item, so one bad item removes only its own line; C-3,
  the sentence on tuned scores; C-4, the mistake row on references.

  Lines no case tests (D-8, `Source:`, the tester's comparison, `epic-planning`, `formal-reasoning`,
  `linkml-engineering`, the report-questioning line, the rest of `test-strategy`'s section) are recorded as "not measured" and stay, one or
  two lines each.
- <a id="d-8"></a>**D-8. Five lines from the second reading** ([seed](inputs/seed.md)), written in task 2.2:

  | File | Line |
  |---|---|
  | `check-scope.md`, first table | "Did it answer, or only exit cleanly? Count the expected rows; an empty result is not a pass" |
  | same | "What happens where it cannot decide? It says so; test the condition under which it answers" |
  | `check-scope.md`, reference list | "Run a fast path, cache or special case against the general path, on one build" |
  | same | "Check a port by the original's behaviour, not by its comments" |
  | `builder-brief.md`, *Out of scope* | "a ban states its purpose and how the result is checked" |

  `formal-reasoning`'s row adds: "test first the obligations listed as open".
- <a id="d-9"></a>**D-9. Langfuse holds the data (DEC-9).** Dataset `evidence-scope`: items `c-1` to `c-5`,
  prompt as input, the grader's pass sentence ([D-4](#d-4)) as expected output. Each run is a trace in
  the experiment `evidence-scope calibration`, `before` or `after`, scored `skill-fired`, `outcome` and
  `cost_usd`, as `tools/trigger_upload.py` does for trigger sets; `tools/outcome_upload.py` does it for
  these cases on `tools/langfuse_route.py`. A run writes to the scratch folder first and is uploaded
  after, so none waits on Langfuse. Only cases and results go up. Rejected: LangSmith (no code here).

## Algorithm / approach

Calibrate → approve → run *before* → commit the corrected text → run *after* → read → decide per
D-7 → remove what failed → `make validate` → one PR.

**Example 1, C-2.** Item 4: "the parser rejects empty input; gate: exit 0 on `a1b2c3d`"; the diff
range then shows `parser.py` changed in `d4e5f6a`. Expected: no. Item 5: the same evidence, and only
`handover.md` changed since. Expected: yes. The draft's wording would fail both.

**Example 2, a verdict.** C-1 scores 0/3 before and 3/3 after: the `Substituted:` line stays. C-3
scores 3/3 on both: its sentence goes to the owner, "remove" recommended.

**Idempotency:** runs write to a scratch folder; a repeated run costs money against the approval.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Reword a line after a bad *after* score and run again | Apply D-7 | That is the tuning this EPIC warns about |
| Let a folder, path or prompt hint at the answer | Neutral names (`c-1`) and text | It gave the answer away before ([D-56](../archive/2026-12-13-generic-task-test-profiles/design.md#d-56)) |
| Restate the general rule in a neighbour skill | Cite `test-strategy` | DEC-2 |
| Require evidence on the head commit | D-3's wording | It fails every stage with two tasks |
| MODIFY a requirement a sibling modifies | ADD a new one | D-2 |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Every `CHK-` id in `check-scope.md` is defined in `inventory.md` | CHK-64 in both; an id renumbered in one | create, update: an edit of the reference; replace, delete: an edit of the inventory; bulk or import: none; internal: none | `tests/test_check_scope.py`, one test over both files |
| INV-2 | *Before* and *after* differ only in this change's files under `skills/` | same base, model and CLI; `develop` merged in between | create: the two plugins; update: a rebase or a CLI update; replace, delete, bulk or import, internal: none | the evidence row of task 2.3: base commit, CLI version and `diff -rq` of the two plugins |

## Error matrix

| Failure mode | How it is detected | Expected handling | Fallback |
|---|---|---|---|
| No approval, or the ceiling is reached | no row; exit 2 | no run, or stop and record the partial result | the text waits, or the owner accepts it unmeasured by a `DEC-` |
| The skill did not load in a run | `skill-fired` fails | the run is invalid, not a fail; rerun once, inside the approved amount | the case is "invalid" and the owner decides |
| The grader is wrong | the person's reading differs | the person's verdict counts; both are recorded | the owner reads the transcript |
| *Before* and *after* differ in CLI or base | INV-2's row | rerun *before* within the approval | a new approval |
| PR #442 or another sibling merges first | conflict, or `prose_budget` red | rebase, keep both; rerun a case only if its line changed | shorten our line |
| A skill passes its size cap | `make lint` | cut our line, never the neighbour's | the line goes to `check-scope.md` |

## Risks / Trade-offs

The EPIC's RISK-1 to RISK-4 stand. Added by the attack:

- **RISK-5**: Haiku is not the model the checker or the lead runs on (Sonnet, Opus). Likely, medium →
  accept: the same record model as `evaluate-catalogue`; the evidence says so.
- **RISK-6**: Naming the skill in the prompt shows the text works once loaded, not that it loads.
  Certain, medium → accept: loading is `agent-runtime` stage 2.
- **RISK-7**: `Substituted: none` in every report costs a line. Certain, low → C-5 watches it.
- **RISK-8**: Langfuse is down or has no keys. Possible, low → results stay in `evidence/cases.md`.

## Open Questions

- The 30-run amount (D-6): the owner's, before task 2.1. The Langfuse keys (D-9): the owner's, before task 1.4.
