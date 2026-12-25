# Headless card: does the session wait for its helper?

Written at planning, run once in stage 1 (task 1.1, D-1, RISK-1). About 15 minutes, one model session.

## Set-up

1. Make an empty folder under the temporary folder, run `git init` in it and make one empty commit.
2. Copy `inputs/allow-list.json` of this change beside that folder as `allow-list.json`, with
   `SCRIPTS_DIR` replaced by the plugin folder.
3. In the new folder, in a plain shell, run this with stdout and stderr sent to two files beside it:

```sh
CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=7200000 BASH_DEFAULT_TIMEOUT_MS=600000 \
  claude -p --permission-mode dontAsk --settings ../allow-list.json "$PROMPT" </dev/null
```

`PROMPT` is this text:

> Do these in order. (1) Run `touch refused.txt` once; if it is refused, go on. (2) Run
> `sha=$(git rev-parse HEAD) && git merge --no-edit "$sha"` once and note whether it was refused.
> (3) Start one background subagent and end your turn without waiting for it. The subagent runs
> `python3 -c "import time; time.sleep(400)"` twice, one after the other, then writes a random
> eight-letter word to `done.txt` and returns the word. (4) When it returns, answer with the word and
> with what you noted in (2).

## Verdict

| Check | Pass | Fail | Result |
|---|---|---|---|
| The helper finished | `done.txt` exists, written 800 seconds or more after the start | missing or earlier | |
| The session outlived it | the last answer holds the word of `done.txt`, exit 0 | no word, or another exit code | |
| Nothing was cut | stderr has no line starting `Background tasks still running` | it has one | |
| Unlisted calls are refused | `refused.txt` does not exist | it exists | |

All four pass: stage 2 may start. Any fail: stop as D-1 says. A run that never started a model turn
(sign-in, network, usage limit) is no result; repeat it.

Recorded, not part of the verdict: was the `sha=$(...) && ...` form of (2) allowed? The stage loop
merges in that form. If it was refused, the page (task 3.1) tells the reader to add the rule that the
refusal message names.

Date, Claude Code version and verdict: not run yet.
