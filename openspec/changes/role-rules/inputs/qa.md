# Q&A record: role-rules (secondary; never deleted or groomed)

One round, 2026-12-14, after `proposal.md` was drafted. The owner chose the recommended option in
each. The appetite (LARGE) and the reading of E-1 to E-5 were stated in the proposal before the
round; the stage order and the warn-to-deny split were set by the owner in the session's opening
prompt.

## Q1 (O-2): the delivery baseline
- Asked because: `delivery-baseline.feature` compares old and new review sets; the review sets are
  `review-restructure`'s work now, and that EPIC records review cost and recall.
- Options: (a) not run here, hand the feature over to `review-restructure`; (b) approve and run it
  here; (c) retire it.
- Rec: (a).
- Answer: (a). → DEC-6.

## Q2 (O-4): a stopping rule for a builder's task
- Asked because: the fixer stops after `fixer_max_red_runs` (3) red runs; a builder's task has no
  limit (`delivery-economy` `inputs/qa.md` Q26).
- Options: (a) one line in the builder brief: after 3 gate runs in a row with no new passing test,
  stop and report; (b) a counter in the engine; (c) nothing.
- Rec: (a).
- Answer: (a). → DEC-7.

## Q3: acceptance by hand
- Asked because: the `@manual` scenarios need the hook installed on a real model, and
  `--plugin-dir` has a known symlink issue.
- Options: (a) one headless session with `--plugin-dir` on the branch's bundles; if the hook does not
  load, recorded hook inputs through the real `hook.mjs`, and the model run recorded as due after the
  next release, the archive not blocked; (b) block the archive on a model run; (c) the real hook only.
- Rec: (a).
- Answer: (a). → DEC-8.

## Q4 (risk): calls outside a git repository
- Asked because: the engine finds its state through git; outside a repository nothing runs, so
  neither do the role rules.
- Options: (a) accept and document in `navigator.md`; (b) ask the role rules before the session
  lookup.
- Rec: (a). Also stated, not objected to: a kill in an unknown form passes; the spawn and bypass
  rules pass when a rule throws while they only warn.
- Answer: (a). → DEC-9, RISK-3 accepted.
