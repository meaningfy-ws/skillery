# EPIC: hook-driven-sessions

**Starts after:** stage-sessions archived (done, 2026-12-14)

Golden-thread parents: `stage-sessions` (archived; its no-go "No Orca binding, triggers or runtime
field" is the line this EPIC picks up) and the Skillery token economy handbook (*Role of Orca*,
*Iteration contract*, *Hooks: inside a session and between sessions*). The seeds and the shaping
record are in `inputs/`.

## Appetite

SMALL. One capability touched in a few places: two behaviours in the navigator and one binding page.
The structure (hand-over note, stage branch, `merge-ready.sh`, the Orca bot and its automations) is
reused as it is.

## Why

Failure case, recorded: under `stage-sessions` a stage merges and its `handover.md` is committed, but
the next session is started by hand (stage 1 of that EPIC forced a fresh session at each merge). The
next stage then waits for the developer, and a session can end with no valid hand-over because nothing
checks it at the end.

## Solution outline

Orca starts the sessions; Claude Code hooks feed each one and gate its end. Outcome: a stage session
begins from the hand-over alone, cannot end without a valid one, and the next stage starts without the
developer typing a prompt.

1. **Start (Orca, already built).** The `skillery-lead` bot's `github.pr_merged` automation starts a
   fresh coordinator when a stage PR merges. This EPIC documents that binding; it builds no hook that
   launches a session.
2. **Feed (`SessionStart`).** On a stage branch of an open change, navigator injects the hand-over's
   Prompt, Next and Open, so a fresh session starts on the right stage with nothing from a previous
   conversation.
3. **Gate (`Stop`).** On the same branch the session may not end until `handover.md` is the last
   commit and passes the hand-over check. The gate names what is missing and blocks once.
4. **Guard.** Before it starts a stage the coordinator checks that the stage has no open or merged PR.

## Key decisions

- **DEC-1** Orca starts sessions, hooks feed and gate them. No hook launches a session. Reason: the
  `pr_merged` automation already starts the next stage; rejected: a hook calling `orca agent launch`,
  a second trigger that would start the stage twice.
- **DEC-2** `SessionStart` injects the hand-over (Prompt, Next, Open) on a stage branch of an open
  change, and nothing elsewhere. Reason: `session-start-context` surfaces the EPIC but no code reads
  `handover.md`; rejected: injecting it in every session.
- **DEC-3** `Stop` gates the stage's end: `handover.md` committed last and valid, else one block that
  names the gap, never a second. Reason: the session must leave its state in the repository;
  rejected: advice only (navigator today), and an unlimited block (a possible loop).
- **DEC-4** No git hook in version 1 (owner, 2026-12-14). Reason: a git hook cannot see the GitHub
  merge, and `merge-ready.sh` already refuses a merge when more than the note changed after the gated
  commit; rejected: a `pre-push` hook (needs installing in every clone and worktree).
- **DEC-5** A merge while Orca is closed is accepted for version 1 (owner, 2026-12-14). The next stage
  starts when Orca is back, or by hand from the hand-over; rejected: a daily catch-up automation.
- **DEC-6** The coordinator checks `gh pr list` for the Next stage before it starts (bot `SOUL.md`).
  Reason: a hand-over can be stale; rejected: trusting the hand-over alone.
- **DEC-7** The binding is one page, `docs/environment/orca-bot.md`: the bot's `SOUL.md` text, its
  connectors and settings, and the two automations as commands. Reason: the setup lives outside the
  repository today and cannot be recreated; rejected: a bundle asset or a new skill (no second user yet).
- **DEC-8** Shaping ends by opening a draft PR (owner, 2026-12-14; a logged re-shape, the bet is
  unchanged). The last step of a shaping session is to commit and push `proposal.md` and `inputs/`
  and open a draft PR whose title holds `EPIC`; that PR wakes the bot's "Plan shaped EPICs"
  automation (`github.pr_opened from=me`), which starts the planning. Reason: shaping's done condition
  had no trigger for the next session, and the PR is an existing event; rejected: a scheduled check
  with a precheck (a delay, a pushed branch needed; a later option if PRs are forgotten), a webhook
  from a hook (a second trigger, DEC-1's no-go, unverified), shaping inside an Orca chat (not
  interactive).

## Rabbit-holes

- The hand-over check exists only as a test helper (`check_handover` in `tests/test_handover.py`). Reuse
  its rules in the navigator; do not write a second definition of a valid hand-over.
- Navigator's doc text on a stage merge still says it offers no fresh session; `stage-sessions` DEC-2
  changed that. Bring the page in line while touching it.
- A hook must know it is on a stage branch of an open change; navigator already follows a change from the
  branch name, so use that and add no new detection.
- Workers are Claude Code sessions and fire the same hooks. The `Stop` gate acts only in a session that
  follows an open change on a stage branch, so a worker on a child branch does not trip it.
- `docs/environment/navigator.md` and `hooks.yaml` already describe session hooks; add rows, do not
  restate their rules.

## No-gos

- No hook that launches, resumes or kills a session; no `orca` call from a hook.
- No git hook (DEC-4).
- No new automation, no catch-up schedule (DEC-5), no second CI or webhook trigger.
- No Remote Orca Server, second agent engine or off-hours run: those are later decisions.
- No change to the workflow schema, no `next` field, no skill type field, no linter extension.
- No change to the stage loop, the review set, the clarity gate or the merge policy.
- No epic state in the bot's `MEMORY.md`, and no secret (webhook URL, token) in the repository.

---

## What Changes

- `mods/navigator`: a `SessionStart` feed of the hand-over and a `Stop` gate on its validity (DEC-2,
  DEC-3), reusing the hand-over rules of `check_handover`.
- `hooks.yaml`: two entries for these behaviours, each citing its owning skill (`epic-delivery`).
- `docs/environment/navigator.md`: the two behaviours; the stage-merge paragraph corrected to the
  fresh-session advice of `stage-sessions`.
- `docs/environment/orca-bot.md`: new page, the binding (DEC-7), listing the three automations.
- `epic-planning` `SKILL.md`, step 4 and the shaping-session close: the session ends by committing,
  pushing and opening the draft PR (DEC-8). Wording only; no description change, no boundary moves.
- Tests: Gherkin scenarios under `tests/features/` for the feed and the gate; a `@manual` feature for the
  merge-to-next-session path, which only a real Orca run can show.
- CHANGELOG line for the installer.

## Capabilities

### New Capabilities

- `stage-automation`: the Orca binding of a stage session: who starts it, what it is told at the start,
  what it must leave at the end, and the guard against a stale hand-over.

### Modified Capabilities

- `session-navigation`: the `SessionStart` feed and the `Stop` gate on a stage branch.

## Impact

Navigator users on a stage branch of an open change (the `meaningfy-navigator` bundle); the Orca bot setup
of the owner's machine. No other bundle, no new dependency.

**Success measure.** On the first EPIC delivered with the bot, every stage after the first starts with no
prompt typed by the developer, and no stage session ends with a missing or invalid hand-over. Measured by
reading the bot's run history and the stage PRs; a figure, not a limit given to any session.
