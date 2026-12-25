---
name: session-retrospective
description: "Use this skill after an EPIC is archived, or before a decision about delivery cost or process (for example how much testing a stage deserves), to review where agent-session time and money actually went: run the digest and report scripts over the CLI's local transcripts, then read the signals and the rounds table instead of guessing. Owns running and reading that review, and the Langfuse usage report of sessions. The mark line is defined by epic-delivery; the Langfuse usage report of rules is rule-steward."
license: Apache 2.0
disable-model-invocation: true
metadata:
  purpose: software-development
  area: coding
  subject: spec-driven
  type: methodology
  stage: any
  maturity: experimental
---

# Session retrospective

After an EPIC people say "the reviews cost too much" or "stage 2 dragged". Memory favours the
loud moments and forgets the quiet hours. This skill replaces the guess with a count: how long each
session ran, what it cost, in which phase and stage, and how many review rounds each stage took.

## Quick Start

Worked example: review the last two weeks. Write the digest outside every repository (private text
lives in it), then report on it.

```bash
python3 <this skill's folder>/scripts/session_digest.py --days 14 --out ~/retro/2026-11-15
python3 <this skill's folder>/scripts/epic_report.py ~/retro/2026-11-15
```

1. `session_digest.py` reads the CLI's local transcripts (read-only) and writes `sessions.jsonl`,
   `agents.jsonl` and `events.jsonl`. Without `--out` it writes to the script's default
   folder, `~/.cache/session-retrospective/<date>`. It refuses any folder inside a git working tree
   (exit 2, nothing written), the default included when the home folder is kept in git; the
   report refuses such a folder too. The folder is made readable by you only.
2. `epic_report.py` reads that folder and writes `epics.tsv`, `phases.tsv`, `rounds.tsv`,
   `review-cost.tsv`, `signals.txt` and `time.tsv`: hours per epic, phase with role, and stage
   (summed hours, overlapping calls counted each; this machine's sessions only).
3. Read `signals.txt` first: the totals, cost by phase, the guessed share of cost and review rounds
   by role. `epics.tsv` is per epic; `phases.tsv` is per phase and stage. Then open `rounds.tsv`, one row per review round
   (`repo, epic, session, stage, role, lens, round, findings, accepted, verdict`), to see which
   stage took three rounds and whether the findings were accepted.
   `agent_audit.py listing [--bundles bundles.yaml]` reads the newest main session and prints how
   many skills the platform listed with a description and how many by name only, with the
   listing's character total; counts and skill names, never text.
   `agent_audit.py agents --inventory <path>` prints one row per agent type for the last 7 days
   (`--days n` or `--session id` to change it): runs and models, writes by Bash against Edit, Write
   and Serena, sandbox bypasses, whether the rules came at the start, in the brief or not at all,
   warnings per rule, and each Opus run outside its role. The last line gives the `spawn-model` and
   `sandbox-bypass` warnings as a share of the spawns; other markers are listed, not counted. The inventory is `skills/guardrails/assets/role-inventory.json` in this
   repository, or the same file in the installed `meaningfy-core`; without it the Opus column
   prints `n/a`. Counts and names only, never text.
4. Warnings on stderr (`unknown records`, `no usage`, `no cost-state`) mean the transcript format
   moved: the numbers are lower bounds until the script is updated.

## Rules

- **Phase and stage come from the lead's mark line**, whose form `epic-delivery` defines. Before the
  first mark, and for archive and release, the script guesses from the skills loaded; those rows
  are labelled `guessed:` and their share is printed. Treat a guessed row as a hint.
- **Cost per epic is an estimate.** Each session's recorded cost is shared out over its
  calls by weighted tokens (model prices are ignored), and a call is filed under the epic it served:
  by the lead's marks, or by path when unmarked.
- **Rounds come from result lines** (`result:` forms in `epic-delivery`). No line, no round: a
  stage with no lines is unmeasured, not free.
- **Count Langfuse by `tool_id`, never by spans.** It holds about a third fewer events than the
  transcripts and may repeat a long turn; the scripts read the transcripts for that reason.
- Read `references/langfuse-report.md` when you write a usage report from Langfuse or take an
  inventory of installed skills: it adds the nine queries with their arguments, the pinned fields,
  the gates-passed count, the per-stage proxies and the inventory steps.
- **Never commit a digest.** It holds prompts, reports and commands. Keep it outside the repository
  and share numbers only, never text. Findings belong in the EPIC's notes, not in this skill.
- **One run, one question.** State what you want to learn (which phase costs most; do reviews
  find what testers miss) before opening the files, and stop when it is answered.

### Common mistakes

| Mistake | Instead |
|---|---|
| Quote a cost per epic as exact | Say "about", and name the guessed share |
| Read a stage with no result lines as cheap | Report it as unmeasured |
| Run with `--out` inside the repository | Use a folder outside any git tree; the script refuses it |
| Ignore a format warning | Fix or flag the script before trusting the totals |
| Compare Langfuse spans with the report | Count distinct `tool_id`, or use the report |
| Paste a digest or a prompt into an issue or PR | Paste counts only |

## Review cost

The lead runs this before each archive:

```bash
python3 <this skill's folder>/scripts/epic_report.py <digest> \
  --evidence <change>/evidence/review-cost.md <change>/evidence/acceptance.md
```

- **What it adds.** `review-cost.tsv` has, per epic, stage, role, lens and risk flag, the runs,
  units, cost, findings, accepted and critical. `signals.txt` gains a `REVIEW COST` block: recall
  per lens, then a `RECALL MISS` line for a late Critical in `correctness` or `design` in a stage
  that had a run naming that lens, and a `SKIP MISS` line for one in a stage that had no run.
  A `NO COUNT` line names a run the report matched to no lead count (none in the transcript, or one
  equal to an earlier round's), and a `NO COST` line one with tokens and no recorded cost: read
  their 0 as unknown.
- **Old ids.** Lines that name L1 to L5 are reported under the new lens ids.
- **Evidence lines.** A `result:` line in an evidence file counts only when no transcript round has
  the same epic, stage, role, lens and source.
- **The record.** The lead copies the epic's rows into `evidence/review-cost.md`: counts, never
  text. An `after-merge` find counts only until the archive.
- **What a miss asks of the lead:** a `RECALL MISS`
  becomes a `D-n` under `## Delivery decisions` in `evidence/decisions-log.md` that gives the EPIC's remaining stages two runs,
  `correctness` and `design`; a `SKIP MISS` becomes a `D-n` "no small-stage skip for the remaining
  stages". The lead reads the lines at each stage's note and before the archive. The shared default
  does not change.

## Triggers

- After an EPIC is archived: review its sessions, stages and rounds.
- Before a cost or process decision, such as `test-suite-care` or how many reviewer lenses a stage
  gets: look at what the last EPICs really spent.
- When the report warns of format drift: update the scripts, then run again.

## Boundary & Related Skills

**Owns:** running the two scripts, reading `signals.txt` and `rounds.tsv`, the caveats on what
the numbers mean, and the Langfuse usage report and inventory of the sessions.

**Delegates:** the mark line and the result lines, and the duty to write them → `epic-delivery`
(shaping and planning cite it from `epic-planning`); the Langfuse usage report of the owner's rules
→ `rule-steward`; the decision a review informs → the EPIC that makes it.

**Related:** `epic-delivery`, `epic-planning`, `spec-stewardship`, `test-strategy`, `rule-steward`.
