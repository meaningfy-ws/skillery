# Acceptance report: one-session discovery

## 1. In short

A business user who wanted to see their application used to be asked in pieces: the story, then the
model, then each screen's use case, under three skills. Each stop was a wait, and nobody could tell how
many were left. Now `product-discovery` runs the whole of it as one session: one round of questions
(grouped as story, use cases and model), one read-back of what it understood, one "go" from the person,
and then the screens, shown and corrected one at a time, each message saying where the session stands,
what comes next and the options. No record or check was removed.

## 2. What was done

- **Stage 1** ([PR 964](https://github.com/meaningfy-ws/skillery/pull/964), merged): the trial case card
  (an equipment-loans feature, written before any skill edit); the manual scenarios added to
  `tests/manual/product-discovery.feature`; `product-discovery` steps 1 and 2 turned into one round, one
  read-back and one go, and its screen loop into one screen per turn; one routing sentence in
  `development-style`; the docs row and the changelog line. Task 1.7, the trial, was left open on
  purpose (see section 4).
- **Stage 2, after you rejected the first report** ([PR 968](https://github.com/meaningfy-ws/skillery/pull/968),
  merged): the skill now says where a screen added in the session and an open item answered in it are
  written in the story file (in the same turn, the screen into the screen list, the answer beside its
  open item), and that a resumed session reads both back before showing the next screen. One manual
  scenario covers the resume. A review found one minor wording gap, which was fixed.

## 3. How it was done

The change is prose and a manual feature only: no code was touched. The trial case was fixed first so
that the later run cannot be bent to the result. The local gates ran on the stage's head commit
(`make validate`, `make validate-spine`, both exit 0) and a single review pass (correctness and design)
was made.

## 4. Decisions to vet

- **D-7, the trial is skipped for now.** You decided on 2026-12-24 to merge without it and run it after
  the release. Consequence: the change is in the repository before its claim ("faster") is measured.
  Recommendation: accept the change as built and keep 1.7 as your open todo; the claim stays unproven
  until then.
- **D-6, one review finding fixed, two left as follow-ups.** The fix: the read-back now names the
  existing records it will use. Left open: "ask only about a claim that cannot be recorded" sits
  uneasily with "ask first"; the skill body is over its lean size target. Recommendation: leave both
  until after the trial; neither can lose a record.
- **D-8, the lost-screens gap fixed** (the reason for your rejection): see stage 2 above. Recommendation:
  accept.

## 5. Demo and assessment

No demo was run. The acceptance demo is the trial itself: a person in a business or engineering role
plays the user on the trial case, first on released 5.2.0, then on this branch. That run is task 1.7 and
is not yet done, so there is nothing to pass or fail. Verdict: **not assessed**; the checks that ran
(the gates, the review) cover the prose and the manual scenarios, not the claimed speed.

## 6. Measurements

Not yet run. The target is both measures below the 5.2.0 baseline on the same case and person, exactly
one question round before the first screen, and no record or check missing.

| Measure | 5.2.0 baseline | This branch |
|---|---|---|
| Operations (messages the person sends) | not run | not run |
| Elapsed time (first message to last screen accepted) | not run | not run |
| Question rounds before the first screen | not run | not run |

## 7. Left open

- Task 1.7, the trial and the manual scenarios, is yours to run; `evidence/trial.md` is written then.
- The two remaining follow-ups of D-6 (section 4), listed in `evidence/decisions-log.md`.
- Risk: the speed claim holds for one made-up case only, and it is unmeasured until the trial.

## 8. Your answer

Reply `accept one-session-discovery` or `reject one-session-discovery: <what is wrong>`. Accepting does
not claim the speed-up; it accepts the change as built with the trial still open.
