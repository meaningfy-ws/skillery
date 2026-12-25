> Derives from: the EPIC `own-code-scenario-count` in `proposal.md`

## Records touched

`own-code-gate` DEC-7, read; the feature files under `tests/`, read. None is changed.

## Context

Measured on 2026-12-25 at `c0b43434` (`inputs/qa.md`): 61 feature files, 607 scenarios (132 of them
outlines), 185 manual by tag, 422 left to sort, 107 with a `Proved by` comment. No scenario keyword
stands in a doc string and no `Rule:` carries a tag. The session that delivers is the main session
(kind `general`); the only subagent is the second reader of D-4. `EV` is
`openspec/changes/own-code-scenario-count/evidence`. No spec delta: no requirement changes
(`skip_specs: true`). No changelog line: nothing shipped changes.

## Decisions

### D-1 The assumptions are confirmed before anything is sorted

This PLAN was written while `own-code-gate` was open, and it needs nothing that EPIC delivers. Task
1.1 checks the three assumptions; one that fails stops delivery and sends the PLAN back to the
planner. Because: a sort for a decision nobody still asks is waste. So: 1.1 runs first.

| Id | Assumption | Fails when |
|---|---|---|
| A-1 | `own-code-gate` DEC-7 (`openspec/changes/own-code-gate/proposal.md`, or the same file in its archived folder) defers the BDD decision to a sort into code and agent scenarios | the decision is gone or asks another outcome |
| A-2 | No BDD runner is a dependency, so no test executes a feature file | `grep -nwE 'pytest[-_]bdd\|behave' pyproject.toml requirements-dev.txt requirements-quality.txt` prints a line |
| A-3 | No feature file carries a class tag | `git ls-files 'tests/*.feature' \| xargs grep -lE '@(code\|agent)\b'` prints a file |

A count other than 607 is no failure: 1.1 records the count it finds. The base commit is
`git merge-base HEAD origin/develop` at task 1.1; the branch takes no later commit of `develop`
before its pull request merges.

### D-2 The rule that tells the classes apart

Two sorters must give one scenario the same class. The class comes from the first rule that fits,
read on the scenario's own steps, its `Examples` and the `Background` above it:

1. `manual`: `@manual` stands on the scenario, its `Rule:` or its `Feature:` (D-3 writes it).
2. `agent`: the actor of a `When` or `Then` step, or of an `And` or `But` under one, is an agent, a
   subagent, a model or a person (owner, developer, user, reader), and the step says what that actor
   does, says, asks, writes or decides.
3. `code`: every `When` and `Then` step is a command run, a program's output or exit code, or the
   presence or content of a file.

Because: a runner executes rule 3 and cannot execute rule 2; `Given` steps set a state and decide
nothing; an outline is one scenario. So: in doubt between 2 and 3 the class is `agent`.
A role name (lead, planner, reviewer, implementer, checker) is an agent; a tool name (the lint, the
hook, the script, the scaffold, the navigator) is a program. A step in the passive with no actor
falls under rule 3 only when what it reads or writes is a file.
Trap: never sort by folder; a file of `tests/features/agents/` may hold a `code` scenario.

| Scenario | Decides | Class |
|---|---|---|
| `tests/features/agents/implementer.feature:26` | "When the implementer works on the task" | `agent` |
| `tests/features/assurance-profile.feature:13` | "Then the scaffold exits 1 with one line" | `code` |
| `tests/features/assurance-profile.feature:8` | "When the mutation row is read": passive, a file's content | `code` |

### D-3 One line per scenario, and the table tallied from it

A bare count cannot be checked against the files (DEC-3). `EV/scenarios.tsv` holds a header and one
line per scenario: path, line, class, proved (tab-separated, in the order LIST prints).
`proved` is `yes` when a comment directly above the scenario says `Proved by` or `Proven by`; it
adds one figure to DEC-1's table, "of which proved", on which option B of D-5 rests.
Because: LIST writes three of the four columns mechanically; a line can be compared with its file;
the table is then arithmetic. So: the sorter only replaces each `?` by `agent` or `code`.

```sh
F=$(git ls-files 'tests/*.feature'); EV=openspec/changes/own-code-scenario-count/evidence
# COUNT
grep -HnE '^\s*(Scenario|Scenario Outline):' $F | cut -d: -f1,2 | sort
# LIST (the lines of scenarios.tsv under its header)
awk 'FNR==1{ft=0;rt=0;st=0;p=0} /^[[:space:]]*#/{if(tolower($0)~/prove[dn] by/)p=1;next}
 /^[[:space:]]*$/{next} /^[[:space:]]*@/{if($0~/@manual/)st=1;next}
 /^[[:space:]]*Feature:/{ft=st;st=0;p=0;next} /^[[:space:]]*Rule:/{rt=st;st=0;p=0;next}
 /^[[:space:]]*(Scenario|Scenario Outline):/{printf "%s\t%d\t%s\t%s\n",FILENAME,FNR,((ft||rt||st)?"manual":"?"),(p?"yes":"no")}
 {st=0;p=0}' $F
# CHECK-1 (prints nothing), CHECK-2 (prints only agent, code, manual)
diff <(grep -HnE '^\s*(Scenario|Scenario Outline):' $F | cut -d: -f1,2 | sort) <(tail -n +2 $EV/scenarios.tsv | cut -f1,2 | tr '\t' ':' | sort)
tail -n +2 $EV/scenarios.tsv | cut -f3 | sort -u
# ROWS, then TOTAL
tail -n +2 $EV/scenarios.tsv | awk -F'\t' '{c[$1,$3]++;if($3=="code"&&$4=="yes")p[$1]++;f[$1]++} END{for(k in f)printf "| %s | %d | %d | %d | %d | %d |\n",k,c[k,"code"],p[k],c[k,"agent"],c[k,"manual"],f[k]}' | sort
tail -n +2 $EV/scenarios.tsv | awk -F'\t' '{c[$3]++;if($3=="code"&&$4=="yes")p++} END{printf "| total | %d | %d | %d | %d | %d |\n",c["code"],p,c["agent"],c["manual"],NR}'
# CHECK-3 (prints nothing): the table's rows are what ROWS prints
diff <(ROWS) <(grep '^| tests/' $EV/feature-sorting.md)
```

`EV/feature-sorting.md` holds, in this order: the base commit with its file and scenario counts;
the rule of D-2 with its examples; the table (`| file | code | of which proved | agent | manual |
total |`) of ROWS and TOTAL; the result of D-4. The commands run in bash from the repository root on
the branch, whose `tests/` is the base commit's (INV-2), and are safe to repeat; in CHECK-3, `ROWS`
stands for the ROWS command. Trap: a sum that does not fit is corrected in `scenarios.tsv`, never in
the table.

### D-4 A second reader sorts a sample

The 422 judgements have no test, and a wrong rule shifts the count the owner decides on (RISK-1).
The sample is every 15th line of `scenarios.tsv` whose class is not `manual`
(`tail -n +2 $EV/scenarios.tsv | awk -F'\t' '$3!="manual"' | awk 'NR%15==0' | cut -f1,2`, 28 lines
today). One read-only subagent gets D-2's text and the sample's paths and lines, never the classes,
and returns `path, line, class`, saved as `EV/second-reading.tsv` without a header.
`grep -cFxf <(tail -n +2 $EV/scenarios.tsv | cut -f1-3) $EV/second-reading.tsv` counts the lines
that agree. Because: the reader who has not seen the classes measures the rule, not the sorter; the
sample is fixed by position, so nobody picks it; 28 readings cost little.

So: agreement of nine in ten or more passes (26 of 28). Below that, each disagreement gets one
example row under the rule in `EV/feature-sorting.md`, logged as a delivery decision; the sorter
reads again every scenario of the files that held a disagreement; a new reader takes the sample
`NR%15==7`. A second result below nine in ten stops delivery and goes to the planner.
`EV/second-reading.tsv` keeps the last reading; the table states both results.

### D-5 The question to the owner

DEC-2 puts one decision to the owner, who must be able to take it from one page.
`EV/bdd-question.md` holds: the totals of TOTAL in one sentence each (what `code`, `agent`, `manual`
and "of which proved" mean); two options; the session's recommendation, marked as its own, with the
figures of the table it rests on. Because: the owner decides on explained figures (rule R-0014); a
figure not in the table is invented; a third option would be a new shape.

- **A** The code scenarios become executable: a new EPIC is shaped for a runner and step
  definitions, sized from the `code` total.
- **B** No executable scenarios: feature files stay specifications, and a code scenario is tied to
  its test by a `Proved by` comment, as 107 are today.

So: the answer, in the owner's words, is logged in `evidence/decisions-log.md` at the acceptance
demo. Trap: no roadmap row and no proposal for option A is written here.

## Algorithm / approach

One stage, one pull request: confirm (1.1), list (1.2), sort (1.3, 1.4), tally (1.5), second reading
(1.6), question (1.7). Worked example: LIST prints `tests/features/assurance-profile.feature<TAB>13<TAB>?<TAB>yes`;
the sorter reads line 13, finds rule 3, writes `code`; ROWS counts it under `code` and under "of
which proved".

## Invariants

| Id | Invariant | Kind | Example (holds; breaks) | Write paths that can break it | Home | Test |
|---|---|---|---|---|---|---|
| INV-1 | Every scenario COUNT finds on the base commit is in `scenarios.tsv` exactly once with one of the three classes, and the table equals ROWS and TOTAL | state | holds: 607 lines, total 607; breaks: a line dropped while a `?` is replaced | create: LIST; update: a `?` replaced, a re-sort of D-4; replace: none; delete: a line removed; bulk or import: LIST run again over a sorted file; internal: none | service | the session, then the stage check: CHECK-1, CHECK-2 and CHECK-3; one property, "the three print nothing wrong", covers the four paths |
| INV-2 | No file under `tests/` differs from the base commit | history | holds: only `EV/` changes; breaks: a tag added to a feature file | create: a new file under `tests/`; update: an edited feature file; replace: none; delete: none; bulk or import: none; internal: none | service | the session, then the stage check: `git diff --name-only origin/develop...HEAD -- tests` prints nothing; one property covers the two paths |

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| An assumption of D-1 fails | task 1.1 | stop before 1.2; the PLAN goes back to the planner |
| A line is missing, doubled or invented | CHECK-1 prints a line | correct `scenarios.tsv` at that path and line; run the checks again |
| A `?` or another word is left as a class | CHECK-2 | sort that line by D-2 |
| The table differs from the list | CHECK-3 | paste ROWS and TOTAL again; never edit a number |
| The second reading agrees below nine in ten | D-4's count | D-4's one repeat; a second failure stops delivery |
| A feature file changes on `develop` during delivery | the pull request is behind | none: the table names its base commit; `EV/` needs no rebase. If the branch was updated all the same, CHECK-1 prints the new lines: sort them by D-2 and write the new base |
| The owner gives no answer | the acceptance demo | the EPIC waits; no option is taken for the owner |

## Risks / Trade-offs

- **RISK-1** The sorter reads the rule differently from the next reader, and the code count is off.
  Possible, medium. Mitigated: D-2's doubt rule, D-4's second reading.
- **RISK-2** The table is stale when the owner reads it, since feature files are added weekly.
  Likely, low. Accepted: the table names its commit, and the decision turns on the order of
  magnitude.
- **RISK-3** Scope trap: the sorter starts to tag, repair or rewrite scenarios it finds unclear.
  Possible, medium. Cut: INV-2 and the no-gos; an unclear scenario is `agent` and nothing more.

## Open Questions

None for the delivering session. The owner accepted the kind, the fourth figure of D-3, D-4's
second reading and RISK-1 to RISK-3 as written in the closing round (`inputs/closing-round.md`).
