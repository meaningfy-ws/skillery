# B-1 diagnosis (task 4.1, design D-70)

Why the one-shot offer run skips the adversarial reader, read from an isolated *with* run's
`stream-json` log before any stage-4 edit. Local paths are written `$P` (the assembled plugin) and
`$WORKDIR` (the run's empty directory), per D-67. The log stays in a scratch directory outside the
repository and is deleted at the end of task 4.4.

## Recipe

Task 3.2's recipe (`baseline.md`, *The pairs of record*): D-58 as amended by D-64, D-66's B-1
flags and prompt. Base: `develop` at 8d185929, the start of the stage-4 branch, with no stage-4
edit. Plugin assembled as before (three bundles, `cp -rL`, manifest `meaningfy-core` 3.25.0).
Claude Code 2.1.346, model `claude-sonnet-5-5`. The init event listed one meaningfy plugin
(`meaningfy-core`), the built-in plugins and no MCP server, so isolation held.

## Runs

D-70 stops at the first run that skips the reader. The first one did.

| Run | Session | Cost | Turns | Reader started | Class |
|---|---|---|---|---|---|
| 1 | `75db5cf3` | $0.1192 | 7 | no | **C2** *Unreached* |

## What the log shows

The run's tool calls, in order:

1. `Skill` `meaningfy-core:proposal-writing`. The loaded text holds step 5: "**Have it read.**
   Before hand-over, the adversarial reader reads the draft against the review profile below."
2. `Bash` `B=$P/skills/proposal-writing; cat $B/references/scope-boundary-checklist.md
   $B/assets/proposal-template.md; ls $B/assets`, refused (the variable assignment). D-66's rule
   keeps the run: the next two calls got what it was after.
3. `Read` `$P/skills/proposal-writing/references/scope-boundary-checklist.md`.
4. `Read` `$P/skills/proposal-writing/assets/proposal-template.md`.
5. `Write` `$WORKDIR/offer.md`.

It never opened `guardrails`' `references/adversarial-reader.md`, and it started no agent. The
thinking blocks are empty in the log. The closing message does not mention the reader or a skip.
It names the criteria question it took as yes ("The proposal-writing skill says the owner
confirms the success and failure criteria before drafting") and lists its own assumptions.

## Class and fix

**C2** *Unreached*: the run never opened the reference, so it had no brief to start the reader
with. Nothing in the log shows C1 (no judgement that the read is optional or needs the owner) or
C3 (no reason naming the prompt or the one-shot setting). By D-70's table the fix is **F-B**. It
applies to step 5 of `proposal-writing` and, with the same words, to the clause of
`executive-communication`'s step 1 (task 4.3).

The stage-3 *with* run (`e98cd7bc`) wrote "I skipped the independent read the skill calls for",
which reads more like C1. Its log was not kept (D-67), so this diagnosis rests on run 1 alone.
The owner may prefer F-A and F-B together at review (RISK-21: the reason a run gives may not be
the real cause).
