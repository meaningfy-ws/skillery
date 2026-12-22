# Acceptance report: mutation on changed code

2026-12-22. The change lives in `openspec/changes/mutation-on-changed-code`.

## 1. In short

Nothing showed whether the tests written for a piece of work would notice a wrong line of code:
coverage counts the lines that run, not the lines that are checked. A new project made from our
template now has a command, `make mutate-changed`, which deliberately alters the changed lines one
at a time and lists each alteration that no test fails on (a *survivor*). In projects of the
highest assurance level, *Critical*, the team member who attacks the work with extra tests (the
*tester*) runs it and ends each survivor as killed by a new test, equivalent (no change in
behaviour, with a reason) or open. It never blocks a build or a merge.

## 2. What was done

1. **The command** ([pull request 843](https://github.com/meaningfy-ws/skillery/pull/843)): the
   command and its script in the project template, the pinned mutation tool (fermut 0.10.0), and
   an optional command that checks types while the tests run (beartype).
2. **The method** ([pull request 845](https://github.com/meaningfy-ws/skillery/pull/845)): when the
   tester runs it, what the report holds, how to read a run, and the matching policy line.
3. **The scenario** ([pull request 846](https://github.com/meaningfy-ws/skillery/pull/846)): a
   ready-made test case, with its scoring script, for checking an agent's tester report. It has
   not been run with an agent.

## 3. How it was done

A trial compared three mutation tools; fermut was chosen because it alters only the changed lines.
The command was built test-first. Each of the three stages was reviewed and merged on the local
checks (`make validate`), because the repository's automated build on GitHub is switched off.

## 4. Decisions to vet

"D-" numbers are entries in `evidence/decisions-log.md`; "DEC-" numbers are the proposal's key
decisions.

| Decision | Consequence | Lead's recommendation |
|---|---|---|
| The planned second analysis tool, CrossHair (a checker of code contracts), was cut without asking you (DEC-7) | Projects get no command for it; no success measure needed it | Keep it cut |
| The optional type check was kept (D-9) | One more command and one brief line in Critical projects | Keep it |
| Review findings below Critical were not fixed (D-8, D-11, D-16) | Known weaknesses remain, listed in [issue 844](https://github.com/meaningfy-ws/skillery/issues/844) | Accept; fix in a later change |
| The scenario uses a trimmed sample project, marked as large work so that the tester must run the command (D-13, D-16) | It is smaller than a full generated project | Accept |
| No paid agent run of the scenario was made (D-14) | The tester's behaviour is unproven, see section 7 | Accept until a Critical project exists |
| This repository's test settings now skip the scenario's sample project (D-15) | Its tests do not run with ours | Accept |
| The third pull request was merged with administrator rights, without waiting for GitHub checks (D-17) | The merge rests on local checks only | Accept; to undo, revert the merge |

## 5. Demo and assessment

**Run on 2026-12-22.** A throwaway copy of the scenario's sample Critical project: one commit for
the starting state, and one that changes two functions, one tested too weakly and one tested on
its value. Then `make install` and `make mutate-changed BASE=HEAD~1` (compare with the previous
commit).

**Seen:** 13 survivors, all on lines 6 and 7 (the weakly tested function), none on the well tested
one. Summary line: `1 changed files, 5 killed, 13 survived, 0 undecided; untested: none`. No
tracked file changed; the only new files were the demo's own output logs.

**Also run:** the change's own tests (`tests/test_mutate_changed.py` and
`tests/test_mutation_text.py`): 32 passed, none skipped.

**Verdict against the success measure: pass.** The demo is optional at this size of work
(*Medium*); you may rely on the above or repeat it.

## 6. Measurements

| Target | Measured | Result |
|---|---|---|
| Every survivor on the weakly tested lines, none on the well tested line | 13 on the weak lines, 0 on the strong line | Met |
| A run on the sample takes at most 2 minutes | 4.2 seconds, on this machine with the tool already downloaded (assumed; the download cache was not cleared) | Met |
| No assurance level runs either new command in its standard checks or automated build | The test for all three levels passes | Met |
| Builder, reviewer and checker instructions unchanged; tester instructions grow by at most 4 lines; no new prose in the project-template skill | No builder, reviewer or checker template changed; 4 new tester lines (152 to 199 characters), plus one sentence for the lead on an existing line; no prose file of that skill changed | Met |

## 7. Left open

- **The paid scenario was never run.** It has no approval row, which the scenario runner requires
  (D-14). That a tester really runs the command and reports each survivor is checked only by tests
  on the instruction text.
- **No Critical project exists yet**, so nothing has been tried on real code; the timing is the
  sample's only.
- **Issue 844** holds the unfixed findings. The one to fix first (assumed priority): a crafted
  end-of-range value given to the script can empty a file.
- **The GitHub build is switched off**, so the new tests have not run there.
- **The proposal still names fermut 0.9.3**; 0.10.0, released during the work and re-checked
  against every criterion, is what shipped.
- After acceptance: decide which documentation is owed, archive the change, close the branch.

## 8. Your answer

Reply `accept mutation-on-changed-code` or `reject mutation-on-changed-code: <what is wrong>`.
