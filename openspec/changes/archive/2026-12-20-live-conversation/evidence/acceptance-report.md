# Acceptance report: live-conversation

## 1. In short

Our lead agents (the planner, the architect and the modeller) used to ask the person questions in
whatever shape came to mind: long lists of questions with invented options, no picture to correct,
and unexplained jargon for a business owner. This change adds one small skill, `live-conversation`,
that says how a lead reports, asks and confirms with a person. Three agents now load it, and three
neighbouring skills cite it instead of each keeping their own copy of the rules.

## 2. What was done

- **The plan**: the EPIC, design and tasks, [PR #710](https://github.com/meaningfy-ws/skillery/pull/710).
- **Stage 1, the failure case and the skill**: a baseline run without the skill, the skill itself
  (4,246 bytes), its trigger probes, bundle entry and user docs, then the same runs with the skill,
  [PR #717](https://github.com/meaningfy-ws/skillery/pull/717).
- **Stage 2, the neighbours cite and cut**: `epic-delivery`, `epic-planning` and the project-setup
  interview now cite the skill and lose their own question rules; the three agents preload it,
  [PR #722](https://github.com/meaningfy-ws/skillery/pull/722).

## 3. How it was done

Failure first: two scenarios (S1, a vague goal; S2, a business owner who has answered) were played by
a subagent in the architect's role without the skill, and the failed checklist items became the
failure case. The skill was written to fix exactly those items, then re-run. A tripwire in
`tests/ownership.yaml` flags any other skill that restates the question format.

## 4. Decisions to vet

- **D-8 (the S2 checklist item).** The S2 item "two decision questions with options" cannot pass
  without inventing options, which the S1 item and DEC-9 forbid; the with-skill run correctly asked
  none. Consequence: S2 scores 3 of 4, not 4 of 4. Recommendation: accept the skill as it is and
  reword the item to "decision questions only where options are known".
- **D-7.** The architect's use-case file lists the new skill, to keep a coverage check green.
  Recommendation: accept.
- **D-9, D-10.** Review depth: a medium review for stage 1; stage 2 had no critical findings and its
  minor findings were rejected under the floor (listed on PR #722). Recommendation: accept.

## 5. Demo and assessment

Run: the two scenarios, one reply each, without the skill, with it, and with it after one revision
(full replies in `evidence/baseline.md`). Seen:

| Scenario | Without | With, first | With, revised |
|---|---|---|---|
| S1, a vague goal | 2 of 4 | 3 of 4 | 4 of 4 |
| S2, a business owner | 0 of 4 | 3 of 4 | 3 of 4 (D-8) |

Result first, numbered confirmation and plain words now pass in both; invented options in S1 were
removed by the one revision. Verdict: **pass**, with the S2 item as D-8. The sample is one run per
cell (RISK-5); your own trial is the real check.

## 6. Measurements

| Target | Value | Result |
|---|---|---|
| Skill body at most 5,120 bytes | 4,246 | pass |
| `epic-planning` ends smaller than before (INV-2) | 24,948 to 24,911 bytes | pass (it stays above 24,576; `make validate` accepts it) |
| `epic-delivery` only shrinks | 68,671 to 68,519 | pass |
| One owner of the question format | no `question-format` flag | pass |
| `make validate` on the head commit | green | pass |
| `make validate-spine` | 81 of 81 | pass |
| `openspec validate live-conversation --strict` | **fails** | **fail**, see section 7 |

## 7. Left open

- **Strict validation fails.** The `epic-delivery` spec delta, "One lead talks to the developer",
  omits the existing scenario "Several open questions", so archive would refuse. It needs a fix
  before the archive; I have not made it, as it is outside this report.
- The preloaded skill adds up to 5 KB to each architect and modeller session (RISK-3, accepted).
- `shape-kinds` and `coding-contracts` also edit `epic-planning` (RISK-1, RISK-2); the second to
  land rebases.

## 8. Your answer

Reply `accept live-conversation` or `reject live-conversation: <what is wrong>`.
