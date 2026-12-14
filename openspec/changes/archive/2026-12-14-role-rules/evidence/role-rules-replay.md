# Role rules: the replay before the rules are on (task 1.7, design D-6)

Script: `role-rules-replay.mjs`, run with `node --experimental-strip-types`. It feeds each `Agent`, `Task` and bypassed `Bash`
call of the main and subagent transcripts of the last 600 sessions through `ROLE_RULES` with the shipped inventory
(`{shipped: {ok: true, value}, repo: null}`). This file holds counts and first words only.

Run date: 2026-12-13 (UTC, as the script prints it; 2026-12-14 local). Two runs: before and after the family correction.

| | before | after |
|---|---|---|
| sessions | 600 | 600 |
| transcript files read (main and subagent) | 2521 | 2522 |
| calls read | 2015 | 2016 |

The one-call growth is a session still being written; the corrected inventory is the only other change.

## Counts per rule (after)

| Rule | warn | deny |
|---|---|---|
| `spawn-model` | 401 | 0 |
| `sandbox-bypass` | 31 (before: 56) | 0 |
| `inventory-notes`, `denied-commands` | 0 | 0 |

## Counts per agent type (after; all rules together)

| Agent type | warn | deny |
|---|---|---|
| lead (no agent id) | 390 (before: 415) | 0 |
| `meaningfy-building:epic-planner` | 21 | 0 |
| `general-purpose` | 21 | 0 |

## First words of the bypass warnings

| First word | before | after |
|---|---|---|
| `git` | 34 | 8 |
| `curl` | 5 | 5 |
| `wp` | 4 | 4 |
| `uv` | 3 | 3 |
| `python3` | 2 | 2 |
| `chmod`, `check.sh`, `rm`, `pgrep`, `ls`, `mkdir`, `openspec`, one `$C` | 1 each | 1 each |
| `uptime` | 0 | 1 (a later call) |

## Family corrections

- `git-write` gains `git log`: 22 warnings before.
- `git-write` gains `git diff`: 8 warnings before.

Both are read-only git calls the lead and the builders make in their own work; `git status` was already in the family.

## Words rejected

| Word | Count | Reason |
|---|---|---|
| `curl` | 5 | network access is what the bypass warning exists to show; no role's work needs it as a family |
| `wp` | 4 | a tool of another project, not a role's work in this catalogue |
| `uv` (`uv run ...`) | 3 | a wrapper of any program; a family cannot be drawn from it |
| `python3` | 2 | runs any script; below the recurrence bar and open-ended |
| `git merge`, `git merge-tree` | 2 each | below the recurrence bar (3); `git merge` writes the tree |
| `git show`, `git branch`, `git rev-list`, `git rev-parse` | 1 each | one call each is no recurrence |
| `chmod`, `check.sh`, `rm`, `pgrep`, `ls`, `mkdir`, `openspec`, `uptime`, `$C` | 1 each | one call each is no recurrence |

A first word is taken to recur at 3 calls or more.
