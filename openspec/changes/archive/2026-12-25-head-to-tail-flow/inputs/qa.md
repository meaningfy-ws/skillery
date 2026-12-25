# Q&A record: head-to-tail-flow

fit: 4 · development shape · consulted: DR-2, DR-8, DR-16, ADR-0020, ADR-0028

## Round 1 (answered, 2026-12-24)

The owner, 2026-12-24, relayed by the lead: "Accept all seven". Q1 to Q5 are answered A; the
invariants of Q6 and the risks of Q7 stand as written, with no correction.

**Recommendation in one line:** one EPIC that first walks the chain from a story to a built product,
writes down where it breaks, and fixes only those breaks.

```
story → discovery → promotion → requirements → schema → shape and plan → build → records current
          │             │              └── may repeat discovery ──┘                  │
          └─────────────┴──── low-code: discovery → platform → re-assessment ────────┘
```

### Q1 How large is this? (scope)

- **A (recommended)** One `LARGE` EPIC: walk the chain, then fix what the walk records. Because
  nothing is recorded as broken yet, and three separate EPICs would be planned on guesses.
- B An initiative of three EPICs now: hand-over at a promotion and status; architecture kept current;
  practices carried between styles.
- C One `VERY LARGE` EPIC that builds every candidate below.

- Answer: A (owner, 2026-12-24)
- → DEC-1

### Q2 Which chains must this EPIC walk and prove?

- **A (recommended)** One walk: `prototype-first`, through the promotion, to a built and running
  product. Its second half is the `engineered` path, and `low-code` has its own trial in
  `low-code-realisation`.
- B A second walk for `engineered` from an architect's start. Adds one more build.
- C All three styles again. Repeats the low-code trial.

- Answer: A (owner, 2026-12-24)
- → DEC-2

### Q3 What do the styles learn from each other?

| Candidate | From → to |
|---|---|
| A short first-use page per style | low-code → others |
| Time and operations measured per cycle | low-code → others |
| A check at session start that architecture records match what is built | low-code → others |
| A second reader for a platform change | engineered → low-code |
| A decision record for each lasting platform choice | engineered → low-code |
| Requirements read back to the business user before the plan | prototype-first → engineered |

- **A (recommended)** Only those where the walk or the low-code trial records a failure; the rest are
  listed as not done, with the reason. Because of your minimum-necessary rule and because no skill
  changes without a recorded failure.
- B Some are wanted whatever the walk shows: name them.
- C All of them.

- Answer: A (owner, 2026-12-24)
- → DEC-3

### Q4 When must the architecture records be current?

- **A (recommended)** After each delivered change: the records change in the same pull request or
  at its archive, in every style that keeps them. Engineered work already has this rule; the gap to
  close is what a promotion and the platform phases leave behind.
- B The same, plus a check at each session start.
- C At each release only.

- Answer: A (owner, 2026-12-24)
- → DEC-4

### Q5 How do we know it became smoother?

- **A (recommended)** One small invented application, walked once before any change and once after:
  the questions that ask again for something already told (target none), elapsed time, number of
  operations (tool calls plus your messages and approvals), and record rows that do not match the
  built product.
- B The same measures on a real application that you name.

- Answer: A (owner, 2026-12-24)
- → DEC-5

### Q6 What must always hold? (correct only what is wrong)

1. **INV-1** Nothing the person has already told is asked again by a later phase.
2. **INV-2** A promotion loses nothing: each approved need, use case and screen is named in the EPIC
   that builds it, or is listed as left out.
3. **INV-3** After each delivered change, no architecture record claims what is not built, and
   nothing built that the records cover is missing from them.

- Answer: accepted as written (owner, 2026-12-24)
- → DEC-7

### Q7 What could go wrong? (correct only what is wrong)

1. **RISK-1** The walk costs more than the fixes: the trial application is kept to one data set, a
   list and a detail screen.
2. **RISK-2** The two open EPICs change what the walk would find: it runs on the release that holds
   both.
3. **RISK-3** A fix adds a step and slows the flow: a fix that raises the number of operations on the
   walk is reworked or dropped.
4. **RISK-4** The walk finds nothing worth fixing: the EPIC closes with the measurement and no change.

- Answer: accepted as written (owner, 2026-12-24)
- → DEC-1 (RISK-4), DEC-8
