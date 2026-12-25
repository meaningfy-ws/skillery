# Q&A record: orca-optional-lead

Secondary: `../proposal.md` is the shaped truth. The files in `seeds/` are kept as they came; the
report is an analysis, not the owner's words, and its section 2 (other harnesses) is out of scope.

fit: 4 · development shape · consulted: ADR-0004, ADR-0011

Read: both seeds; `lead-automation.py`, `lead-precheck.py`, `stage-feed.py`, `roadmap-lead.md` and
`SKILL.md` of `epic-delivery`; the `stage-automation` and `branch-lifecycle` specs; requirement C5;
`hooks.yaml`; the three bot pages; `tests/test_lead_automation.py`; the features `roadmap-lead` and
`merge-starts-next-stage`; `rule-steward/references/schedule.md`.

## Round 1 (answered, 2026-12-25)

The owner, 2026-12-25, relayed by the lead: "Accept all, but make the trigger harness-neutral, not
Claude Code only".

- Q1 A → DEC-1, DEC-2 · Q2 A → DEC-3 · Q3 A → DEC-4 · Q4 A → DEC-5 · Q5 A → DEC-8.
- Numbered lines 1 to 8 are confirmed: 2 → DEC-6, 4 → DEC-7, 6 to 8 → I-1 to I-3.
- "harness-neutral" → DEC-9. It replaces "a headless Claude Code session" in the table below. Line 5
  stands: no other harness is ported or promised.
- Reworded by the planner to fit DEC-9: line 7 (the place of the scripts may differ between the two
  forms, because the Orca form looks in `~/.claude`) and RISK-1 (any harness, tried on Claude Code).
- Added input, secondary: `seeds/2026-12-25-harness-spike-report.md`, the evidence that other
  harnesses are not proven.

The round below is kept as it was sent. No second round was needed.

**Recommendation in one line:** an hourly cron line starts the same unattended lead on the user's own
machine; the Orca bot stays as an optional extra, unchanged.

| Step of the unattended lead | With Orca today | Without Orca, proposed |
|---|---|---|
| Something starts it | a merged pull request, or each hour | each hour, by cron |
| Decide whether work may start | the precheck script | the same script |
| Do one item and end | a bot session | a headless Claude Code session (one that runs with nobody at the screen), same prompt |
| Tell the owner it is blocked | an item in Orca | Q4 |

### Q1 What starts the lead when there is no Orca?

- **A (recommended)** cron on the user's own machine, hourly. Because the lead's worktrees, its
  one-session-at-a-time claims and its daily count all live on that machine's disk, and
  `rule-steward` is already scheduled this way. Cost: the next stage may wait up to an hour after a
  merge. The stage feed then needs no change: the lead reads the hand-over note itself.
- B GitHub Actions, on merge and hourly. Starts at once, but a hosted runner begins empty each time,
  so claims and the daily count would need a new home, and a Claude key goes into the repository's
  secrets. No longer SMALL.
- C Both.

### Q2 Must Windows have its own trigger in this change?

- **A (recommended)** No: cron only (Linux, macOS). A Windows user without Orca starts the lead by
  hand, and the page says how. Because I found no record of anyone running the lead unattended on
  Windows.
- B Yes: also a Windows Task Scheduler form. The rule then holds on every system; one more form to
  build and to try on a real Windows machine.

### Q3 What may the unattended session do without asking?

It commits, pushes and merges with nobody there to approve.

- **A (recommended)** Only what a list allows; anything else is refused, and the run ends saying so.
  The page gives a starting list, which the user reads and installs. Because a mistake then stops the
  run instead of doing harm. Cost: the first runs may stop until the list is complete.
- B Everything, with permission checks off. Works at once; nothing limits a bad run.

### Q4 How does the lead reach the owner when an EPIC is blocked?

- **A (recommended)** A comment on the EPIC's open pull request, or a new GitHub issue when it has
  none. Because GitHub is already required and it notifies the owner. The owner answers by starting a
  session with `answer <id>: <text>`, as today; the lead takes no instruction from a GitHub comment.
- B Always one GitHub issue per blocked EPIC. One place to look, but more issues to close.
- C Only the log file on the machine. Nothing to build, but the owner must go and look.

### Q5 Where do we prove it?

The proof: on a machine or account with no Orca, the cron line merges a plan marked ready, then
delivers stage 1 at the next hour, with no prompt typed.

- **A (recommended)** On a scratch repository with a one-task EPIC. Because a failed first run costs
  nothing. You run it once, at acceptance.
- B On the next real skillery EPIC. A truer proof, but a failure lands on `develop`.

### Taken from the report and the code: name only what is wrong

1. Size SMALL; kind `development`.
2. The Orca form stays supported and unchanged, and stays what the command prints when no form is
   named. The bot pages stay, labelled optional.
3. The four sentences that state Orca as the rule are reworded so that Orca is one way to do it
   (requirement C5, `epic-planning` step 4, the first requirement of the `stage-automation` spec, the
   decision channel in `roadmap-lead.md`). One new page says how to run the lead without Orca.
4. "Fix failed CI on a stage PR" gets no plain counterpart: local checks decide a merge, not CI.
5. Left out: other harnesses (Codex, Google's), any change to the navigator, removing Orca support,
   and a check that stops the word "Orca" from spreading again.

Must stay true:

6. With no Orca on the machine, every skillery script gives the same result as with it, wording
   aside. Holds: the precheck prints the same item. Breaks: a script stops because `orca` is missing.
7. For the same arguments, both forms carry the same precheck and the same prompt. Holds: a limit of
   2 a day appears in both. Breaks: the limit is in one and missing in the other.
8. At most one session works on an EPIC, even with both triggers installed. Holds: the second finds
   the claim and ends. Breaks: two sessions push to one branch.

Risks (the likelihoods are my judgement):

| Id | What could go wrong | Likely · bad | What we do |
|---|---|---|---|
| RISK-1 | A headless session may end while its helper agents still work. Not tested | medium · high | Try it first, before anything else is built; if it fails, re-shape |
| RISK-2 | cron does not find `claude` or `gh`, and the run fails unseen | medium · medium | A log file, and a "run it once by hand" step on the page |
| RISK-3 | An unattended session does something unwanted | low · high | Q3, and the existing limits: three starts a day, two EPICs at once |
