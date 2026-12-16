# Spike L-1 to L-5 (task 1.1, D-1)

Run 2026-12-16, in skillery, from `.worktrees/roadmap-lead`, by the lead's worker. Orca 1.4.310
(`orca-ide --version`). One scratch bot automation (`skillery-lead`, prompt "reply ok and stop", plus
one line that wrote the session's pid chain to a scratch file, the only addition), disabled at
creation, then set to a one-minute cron to get a scheduled run in minutes; it ran twice. Removed
afterwards: the automation, the scratch worktree and its branch, the scratch files.

| Id | Result | Command and evidence |
|---|---|---|
| L-1 | **refuted** | `orca worktree create --repo id:2d95d0c9-… --name spike-scratch --base-branch develop --setup skip --json` made `/home/lps/orca/workspaces/agent-skills/spike-scratch` on branch `costezki/spike-scratch`, not `<repo>/.worktrees/spike-scratch`; `git worktree list` showed the same path. The owner's setting was not in effect for `orca worktree create` (the existing `.worktrees/*` worktrees were made another way). |
| L-2 | **verified** | `orca automations create --name spike-scratch --bot skillery-lead --trigger hourly …` saved `"rrule": "FREQ=HOURLY;BYMINUTE=0"`, `nextRunAt` the next full hour. A bot automation takes an hourly schedule. |
| L-3 | **verified, with one gap** | Precheck `/tmp/spike/precheck.sh` exited 0 once, then 1. `orca automations runs --id <id>`: run 1 `completed`, "precheck: exit 0"; run 2 `skipped_precheck`, "precheck: exit 1". Gap: the run record does not name the precheck's working directory; the precheck's own log did: `/home/lps/.orca/bots/skillery-lead`. The prompt, not the record, must carry what it needs. |
| L-4 | **refuted** | `orca automations create --bot skillery-lead --on "github.pr_merged base=develop" …` → `invalid_argument: Unknown filter "base=develop" … Use in=, project=, contains=, subject=, from=, except=, on=mine, label= or run=`. `pr_merged` has no base-branch filter; the precheck alone guards. |
| L-5 | **partly verified** | In the scheduled bot session `ORCA_HOOK_AGENT_PID` was `unset`; its pid chain was `sh → bash → claude (2548234) → orca-provider-e → orca-agents`, so the `claude` ancestor is found. The same holds in this worker session (`ORCA_HOOK_AGENT_PID` unset, `claude` ancestor 2542209), and an unrelated `sh -c "kill -0 2542209"` saw it alive. Not shown: a precheck seeing a bot session's pid alive during a run (the scratch session ended in seconds). |

## What follows
- **L-1 refuted:** task 7.4 amends P-0012 to one place per tool (Orca's folder for Orca, `.worktrees/`
  for the rest, the worktree named `<id>` either way), or the owner re-checks the Worktree Location
  setting and the spike is repeated; the owner decides.
- **L-4 refuted:** task 7.1's `pr_merged` rule cannot filter on the base; the precheck reads the base.
- **L-5:** claims take the pid from the first `claude` ancestor; `ORCA_HOOK_AGENT_PID` is not set.
- Stage 2 does not depend on L-1 to L-4; its claim uses the `claude` ancestor (L-5).
