# Stage 2 review and adversarial test: every finding

Run on 2026-12-13 against `origin/develop...274a6ec6` (tasks 2.1 to 2.10), after one green
`make validate` (mods 1216 passed, pytest 1917 passed, 14 skipped). Three fresh agents ran in
parallel: two grouped review runs of LARGE (DD-19) and the adversarial tester after 2.8. The lead
sorted every finding in `design.md`, DD-27 to DD-30. Ids here are the ones those decisions cite.

Disposition: **C-n** = accepted Critical, fixed in the one fix pass (DD-28); **leak** = accepted
leak, documented (DD-29); **floor** = under the floor (DD-30).

## Results

```text
result: stage=2 role=reviewer lens=L1+L2 findings=9 accepted=5
result: stage=2 role=reviewer lens=L3+L4+L5 findings=12 accepted=3
result: stage=2 role=tester tests=56 failed-first=32 findings=31 accepted=26
```

## Reviewer L1+L2 (R1)

The reviewer confirmed each Critical and Warning input with a scratch test that calls `recognise`.
`decide` is sound; the INV-1 property proves only `decide`, so no gap below is caught by the suite.

| Id | Sev | Where | Finding and failing input | Disp |
|---|---|---|---|---|
| R1-1 | Critical | `guard.ts:213-224` `pushActions` | A refspec `:` or `+:` pushes every matching branch; a wildcard refspec or a `heads/<name>` destination is missed. `git push origin :`, `+:`, `'refs/heads/*:refs/heads/*'`, `heads/main` all give `[]` | C-1 |
| R1-2 | Critical | `guard.ts:114-119` `placeOf` | A folder that is not a repository is read as another repository, so the command is not governed, though the `cd` may never have run. `false && cd /tmp; git push origin main`, `cd /nonexistent \|\| git push origin main` give `[]` | C-2 |
| R1-3 | Critical | `shell.ts:210`, `guard.ts:116` | `~` is read as an absolute path, then resolved to `/r/~/r`. `cd ~/r && git push origin main` gives `[]` (same gap as R1-2, counted once) | C-2 |
| R1-4 | Critical | `shell.ts:272` `xargs` | `xargs` is unwrapped as if its arguments were complete. `echo main \| xargs git push origin` gives `[]`; `echo 3 \| xargs gh pr merge` gives a merge with no PR number, so the current branch's tree is read while #3 merges. `shell.test.ts:38` asserts the form without noting missing arguments | C-3 |
| R1-5 | Warning | `guard.ts:60` `MOVERS` | `gh pr checkout` changes HEAD, `git fetch` changes remote refs. `gh pr checkout 7 && git push origin HEAD:main` gives a known stale tree; so does `git fetch && git push origin origin/x:main`. DD-24 says both are denied | C-5 |
| R1-6 | Warning | `shell.ts:3-4` | The header lists leaks the design does not. `env -S 'git push origin main'`, `G=git; $G push origin main`, `git -c alias.p=push p origin main`, `find . -exec git push origin main \;` give `[]` | `env -S`: C-6; rest: leak |
| R1-7 | Warning | `boundary.test.ts:13-66` | Checks direct imports only. `transcript.ts` imports `reduce` from `state.ts`, which reaches `lean`, `attribution`, `phase`, `change`: all forbidden. "The core can be lifted out whole" is false | floor (F-1) |
| R1-8 | Warning | `docs/environment/navigator.md:268-290` | The guide still says loose is the default, a model above yours "is moved to yours", and a refusal names every way out. The module ships the new behaviour now (DD-18) | floor (F-2) |
| R1-9 | Suggestion | `guard.test.ts:592-597` | "Asked with and without an active workflow" only asserts `askRoleRules.length === 4` | floor (F-3) |
| R1-10 | Suggestion | `transcript.ts:229` | When one entry holds several tool results, `tur` is null, so a background Bash is raised as `ToolRan` ok. Not confirmed that Claude Code writes such entries | floor (F-4) |

## Reviewer L3+L4+L5 (R2)

DD-25 (`shell.ts` imports nothing of `lib/`) and DD-15 (`guard.ts` reads no file, runs no command)
hold as direct imports.

| Id | Sev | Where | Finding | Disp |
|---|---|---|---|---|
| R2-1 | Warning | `transcript.ts:6` | Imports `EMPTY` and `reduce` from `state.ts`, which drags in forbidden modules; same as R1-7. Fix: pass the reducer in, make the boundary test transitive | floor (F-1) |
| R2-2 | Warning | `guard.ts:390,443` | `merge` regexes the accept keys back out of `personText`; a format change silently drops every accept line of a merged archive denial. Fix: `Decision` carries `keys` | floor (F-5) |
| R2-3 | Warning | `shell.ts:337,361` | Only depth is bounded: `echo '<inner>' \| bash \| bash …` (k shells) nested to depth 8 costs about k^8 tokenizer passes from a few hundred bytes; `needs()` normalises every Bash call (D-2's 300 ms) | C-4 |
| R2-4 | Warning | `shell.ts:332`, `:401` | Past `MAX_DEPTH`, or after a throw, `normalise` returns a partial list and the guard allows: nine levels of `bash -c "…git push origin main"`. DD-24 says refuse. Fix: `{ commands, complete }`, an incomplete reading raises an unknown-tree action | C-4 |
| R2-5 | Warning | `shell.ts:138` | `/\{[^{}\s]*(?:,\|\.\.)[^{}\s]*\}/` backtracks O(n²) on a word of `{` and a long run of `.` or `,`; ~30 KB takes seconds, on every Bash call | C-4 |
| R2-6 | Warning | `gate.mjs:19-30` vs `io.ts:160-171` | Two copies of finding the workflow files already differ (only the runner falls back to `skills/*/assets/workflows`); stage 3 would add a third. Fix: one `workflowSources` in the core | floor (F-6) |
| R2-7 | Warning | `guard.ts:15`, `types.d.ts:49`, `workflow.ts:173`; `gate-check.ts:15`, `workflow.ts:381` | Guarded actions defined three times; the safe-name regex twice | floor (F-7) |
| R2-8 | Suggestion | `gate-check.ts:35-54` | `treeKey` copies and deletes the index file and reads `process.pid` in a core file | floor (F-8) |
| R2-9 | Suggestion | `guard.ts`, `workflow.ts:370` | One Bash call is normalised in `needs`, `recognise`, `consentAction`, `roleCall`; `anyCommand` builds a `RegExp` per gate per `ToolRan` | floor (F-9) |
| R2-10 | Suggestion | `shell.ts`, `workflow.ts:372`, `guard.ts` | Readability: several statements per line (66, 78, 103, 126, 251), magic `40` (250), redundant `takes &&` (225), `flush` does six jobs; `matchesCommand` is an empty alias; `guard.ts` holds three jobs (split role rules out); `pushActions` re-implements `scan`; `treeOf`/`prTree` repeat a ternary | floor (F-10) |
| R2-11 | Suggestion | `gate.mjs:61,57,38,42` | A `timeout` ≥ 2,147,484 s overflows `setTimeout` (killed at once, `fail: timeout`); inherited stdin in a detached group stops on SIGTTIN; an import failure exits 1 with a stack, not 2 | floor (F-11) |
| R2-12 | Suggestion | `strict.ts:22,27,65`, `guard.ts:58,389,437` | The Orca "they can type `/navigator`" text and `ALLOW` are repeated | floor (F-12) |

## Adversarial tester (ADV)

File: [`guard-adversarial.test.ts.txt`](guard-adversarial.test.ts.txt), the tester's
`mods/navigator/lib/guard-adversarial.test.ts`, kept inert here because 32 of its 56 tests fail by
design. The fixer moves it back to `mods/navigator/lib/guard-adversarial.test.ts` and makes it
green (DD-28). An assertion in it records a failure instead of throwing, so a run lists every
failing input of a test.

Controls that pass (24): INV-1 property over 4 kinds × 26 forms × 62 wrappers (~1,500 cases);
spellings and random wrapper pairs (1,500, one slip: ADV-31); `needs()` asks for git on every
guarded call; token-soup fuzz (4,000) and odd call shapes never throw; known refspec, tag,
`gh api`, `gh pr` and archive spellings; heredoc and quote semantics; metamorphic prefixes;
`MOVERS`; documented leaks asserted at current behaviour (alias, script, `source`, `env -S`,
`su -c`, `find -exec`, make target, nesting past `MAX_DEPTH`, `cp` into archive, tags without `v`).

| Id | Input and what it shows | Disp |
|---|---|---|
| ADV-1 | `git push origin heads/main`, `HEAD:heads/main`: git adds `refs/`, pushes main, unseen | C-1 |
| ADV-2 | `git push origin 'refs/heads/*:refs/heads/*'`, `--prune`: pushes every branch, unseen | C-1 |
| ADV-3 | `git push origin @` on a main checkout: `@` is HEAD, unseen | C-1 |
| ADV-4 | `git push $ARGS`, `"$@"`, `$R`: a dynamic remote or argument list yields no ship (DD-24 says it should) | C-1 |
| ADV-5 | `git push origin $'\155ain'`: ANSI-C escapes not decoded | C-1 |
| ADV-6 | `cd /other \|\| git push origin main`, also with `\|` and `&`: the cd applies to the next command, so the push reads as another repository | C-2 |
| ADV-7 | `cd ~/proj && git push origin main`, `git -C ~/proj push`: `~` becomes `/r/~/proj`, ungoverned | C-2 |
| ADV-8 | `$GIT push origin main`, `git${IFS}push`, `$(echo git) push`: a command word built at run time | leak |
| ADV-9 | `bash -c "$CMD"`, `eval "$CMD"`: a shell string built at run time | leak |
| ADV-10 | `echo main \| xargs git push origin`, `xargs -I{} sh -c '{}'`: stdin arguments not read | C-3 |
| ADV-11 | `printf '%s\n' 'gh pr merge 3' \| bash`, `echo -e 'a\ngit push origin main' \| bash`: escapes in echo/printf text not read | C-6 |
| ADV-12 | `trap "gh pr merge 3" EXIT`, `coproc git push`, `fish -c`, `csh -c`, `busybox sh -c`: not read | leak |
| ADV-13 | `stdbuf`, `flock`, `taskset`, `chrt`, `watch`, `setpriv`, `unbuffer`, `ssh`, `script -c` before a guarded command: not wrappers | C-6, except `ssh` and `watch`: leak |
| ADV-14 | `bash -s -- a <<EOF … EOF`: operands make the heredoc ignored | C-6 |
| ADV-15 | `(( 1 << 2 ))`, newline, a push: `<<` starts a heredoc that swallows the push | C-6 |
| ADV-16 | `gh api $URL -X PUT`, `repos/$R/pulls/3/merge -X PUT`: a write to a dynamic endpoint yields no action | C-7 |
| ADV-17 | `gh api graphql -f query="$Q"`, `--input q.json`, `-F query=@f`: an opaque mutation yields no action | C-7 |
| ADV-18 | `gh api repos/o/r/git/refs/heads/main -X PATCH`, `merges`, `contents -X PUT`: not in T-1, but they move main | leak |
| ADV-19 | `gh pr create --draft=0`, `FALSE`, `f`: read as a draft, so a real PR is let through | C-8 |
| ADV-20 | `gh pr merge 3 --disable-auto=false`, `gh pr ready 3 --undo=false`: read as the flag set | C-8 |
| ADV-21 | `mv -vt openspec/changes/archive x`, `cd openspec/changes && mv x archive/x`, `./archive/`, `..` segments: archive missed | C-9 |
| ADV-22 | `mv x "$DEST"`: a destination built at run time yields no action | C-9 |
| ADV-23 | `openspec --no-color archive x`: a global option before the subcommand hides the archive | C-9 |
| ADV-24 | `git fetch origin main:main`, `npm version`, `gh pr checkout`, `git symbolic-ref` before `git push origin HEAD:main`: not movers, tree judged known | C-5 |
| ADV-25 | MCP `push_files` or `create_or_update_file` to main: no ship | leak |
| ADV-26 | `git push origin -- <200k words>`, and `gh pr merge --`, `mv --`, `gh api --`, `gh pr create --`, `gh release create --`: `recognise` throws RangeError from a spread | C-4 |
| ADV-27 | 200k `<<<a` before `; git push origin main`: normalise hits the same spread, is caught, drops every later command | C-4 |
| ADV-28 | 20k `! `, `A=1 `, or `sudo -E`, `env -i`, `xargs -r`, `command -p` flags: quadratic, 100k takes 18 s | C-4 |
| ADV-29 | `cd a && ` × 8,000: quadratic in time and memory; 20k takes 5 s and 1 GB, 100k runs out of heap | C-4 |
| ADV-30 | `decide` with facts lacking `pluginRoot` throws a TypeError in `runnerCommand` instead of denying | C-4 |
| ADV-31 | `echo $(case x in x) git push origin main;; esac)`: the `)` of a case pattern, or of a comment, ends the substitution early | C-6 |
