# Acceptance report: head-to-tail-flow

## 1. In short
**The pass rule is not met.** The aim: a person tells the story of a small application once and sees
it designed, built and running, without being asked the same thing twice and with architecture
records that match the product. We ran that path four times ("walks") on one invented application, a
list of parcels at a reception desk, and corrected the skills in between. The last walk delivered a
working application, faster and with fewer operations than the first, but it asked three things again
and left seven architecture records unwritten. You already decided to close the change as failed,
with the open faults as known limits (D-43 in the [decisions log](decisions-log.md)).

## 2. What was done
- Plan: [PR 983](https://github.com/meaningfy-ws/skillery/pull/983).
- Stage 1, the invented application and the person's fixed answers: [PR 992](https://github.com/meaningfy-ws/skillery/pull/992).
- Stage 2, the first walk (the baseline), its ten faults and the plan of fixes: [PR 998](https://github.com/meaningfy-ws/skillery/pull/998).
- Stage 3, the fixes, in the skills for discovery, planning and architecture: [PR 1001](https://github.com/meaningfy-ws/skillery/pull/1001).
- Stage 4, three more walks and two rounds of rework: [PR 1002](https://github.com/meaningfy-ws/skillery/pull/1002).

## 3. How it was done
In each walk one agent did the work, a second played the person from the fixed answers, and a third
counted afterwards. Only recorded faults were fixed, each in the skill that owns the step. The pass
rule was set before the first walk.

## 4. Decisions to vet
Taken by the lead and not yet validated by you. I recommend accepting all of them.
- **Walk setup** (D-10 to D-13, D-28 to D-31): your global instructions were kept out of the walks, and later walks reused shared downloads, so times compare only roughly.
- **Low-code** (D-15): its trial had not run, so no low-code fault was recorded or fixed.
- **Scope of fixes** (D-16 to D-18, D-21, D-23, D-27, D-32, D-40, D-41): one border case was fixed as a fault, and wording was corrected between walks; no approval step changed.
- **Longer build in the second walk** (D-33): left alone, as its cause was an extra tester and a busy machine.
- **Third and fourth walks reported as failed** (D-34, D-42): neither was continued or repeated.
- **Reviews** (D-24, D-26, D-35, D-36): findings below critical mostly wait in [issue 999](https://github.com/meaningfy-ws/skillery/issues/999).
- **Delivery** (D-19, D-20, D-22, D-25, D-37, D-38): merges relied on the local checks without waiting for the remote ones, under rule P-0009.

## 5. Demo and assessment
On 25 December I started a copy of the fourth walk's application with `make run`, then repeated the
three checks by web requests, without a browser. All pass: the three parcels show newest first under
the heading "From"; "Mark collected" shows the parcel as collected; it is still collected after a
restart. **Against the success measure the verdict is fail**, on repeated questions and records.

One caution: the agent playing the person added "newest arrival first" unasked in the fourth walk.
Without it the first check would probably have failed.

To try it, run `make run` in `~/walks/head-to-tail/after-3/repo` and open `http://127.0.0.1:8000/`.
Its architecture page, `architecture/modules/architecture/pages/index.adoc` there, is still mostly
the blank template. The second walk's application is in `~/walks/kept/after/repo`. The third's, in
`~/walks/kept/after-2/repo/.worktrees/parcel-list`, is unmerged and has a critical fault: with a
read-only data file, every mark fails. `~/walks/` is kept until you have seen them.

## 6. Measurements

| Measure | Target | First | Second | Third | Fourth | Fourth meets it |
|---|---|---|---|---|---|---|
| Ended with a finished product | yes | yes | yes | **no, stopped** | yes | yes |
| Questions asked again | 0 | 3 | 2 | 2 | 3, all border cases | **no** |
| Approved items lost | 0 | 0 | 0 | 0 | 0 | yes |
| Records not matching the product | 0 | 3 | 1 | not reached | 7 | **no** |
| Operations | at most 641 | 641 | 593 | 609, unfinished | 522 | yes |
| Time without pauses | at most 2568 s | 2568 s | 2836 s | 1960 s, unfinished | 1890 s | yes |

All times come from a busy machine. The fourth walk built one screen, not two, which explains part of
its lower time and operations. Without the border cases it would still fail, on the records.
Details: [measure.md](measure.md).

## 7. Left open

Each fault (evidence in [breaks.md](breaks.md)):

| Fault | What fixed it, or why not |
|---|---|
| B-1 Discovery asks again what goes wrong | **Open, known limit.** Fixed and reworked; the rule was loaded and the question still came |
| B-2 Asks which confirmed points are agreed | Fixed in discovery; did not return |
| B-3, B-4 Architecture page repeats the purpose and what is out of scope | Fixed: the page cites the record. The second walk still repeated what is out of scope; the fourth did not test the rule |
| B-5 Planning asks what is already answered | Fixed, reworked twice; not counted in the fourth walk, though one question came close |
| B-6 A planning message does not say what comes next | Fixed in planning; did not return |
| B-7 The plan repeats what is out of scope | Fixed in planning; did not return |
| B-8, B-9, B-10 No record for a module, the start command or the web interface | **Open, known limit.** Fixed, B-9 reworked; all came back in the fourth walk, which never read the rule |
| B-11 Asks to confirm what was just confirmed | **Open, known limit.** Fixed; returned in another form |
| B-12 The third walk stopped during the build | Not ours: the command-line tool stops background work after ten minutes. Limit lifted for the fourth walk |
| B-13 Asks about a wrong mark, though "no undo" was accepted | **Open, known limit.** First seen in the last walk, after which no rework was allowed |

Not proven:
- **Architecture rules.** The fourth walk never loaded the `architecture` skill, so it did not test these rules: cite the purpose and scope; keep a record for every module and web interface; apply that to each change; start from the folder's list; never offer again what is out of scope.
- **Changed or removed parts.** Each walk delivered one new product, so whether records follow a later update or deletion was not exercised.
- **Low-code.** The trial has not run. Where low-code work uses the corrected discovery steps, they are proven by scenario only, not by a walk.

Practices not carried from one development style to another, as no recorded fault asked for them: a
short first-use page per style; time and operations measured per cycle; a check of the records at
session start; a second reader for a platform change; a decision record for each lasting platform
choice; requirements read back to the business user before the plan. The walks did find records that
do not match; the chosen answer is the new change below.

Follow-ups:
- **A new change** puts the rule for architecture records where planning reads it (D-43). It is shaped in its own session, raised by the coordinator, not in this close. For its seed: moving the rule may not be enough, as the second walk read an earlier form and still missed a record, and no walk has tested the present form.
- **Before the archive**, settle finding S4-W1 of issue 999: the specification says every approved item is named in the plan or listed as left out, but no skill has that rule. Remove the sentence or add the rule.

## 8. Your answer
The pass rule is not met, so you decide. Accepting closes the change with the limits above; rejecting
plans a fix stage. Reply on the close pull request: `accept head-to-tail-flow` or
`reject head-to-tail-flow: <what is wrong>`.
