# EPIC: Lean skillcraft, one change in one pull request

**Parents:** `catalogue-governance`, `skill-crafting-method`

This is the note of the change, archived in the pull request that makes it. It was shaped on the old path,
which is why it also has `inputs/evidence.md`.

## Why

Changing a skill in skillery costs more process than change. `retire-vault-assistant` added 133 lines
of skill text and documentation and 1,450 lines of planning and records, in six pull requests. A fix to
one script took 9 minutes to build and 31 minutes to close. Of the last 400 merged pull requests, 92
(23%) only close an EPIC.

The extra steps are not what protects users. Independent review, tests and a run of the changed skill in
real sessions caught the defects; the acceptance reports, archive pull requests and cost records caught
almost none. The numbers and their limits are in `inputs/evidence.md`.

## What changes

1. **One change is one pull request.** Its description holds the goal or the failure case, the proof and
   the review result. Living specs, documentation and the changelog line are in it. "Unsure: EPIC" becomes
   "unsure: one pull request".
2. **A note of at most two pages** comes with a change that breaks something for installed users and with
   every new skill or agent. It travels in the same pull request, written straight into the archive.
3. **The full EPIC method** stays for work that does not fit in one pull request.
4. **The trial moves before the merge.** Claude Desktop reads `develop`, so a merge reaches those users at
   once; the other installs wait for a release.
5. **The text shrinks.** The method pages lose what the skills or other pages already say.
6. **Two rules widen.** P-0009 (merge on local gates) and P-0010 (ask nothing while building) covered only
   the stages of an EPIC; they now cover every pull request, except where the owner's yes is needed. The
   owner approves both before this change is merged.

## Decisions of the owner, 2026-12-30

- **DEC-1** Process outweighs change. "One pull request per change, short EPIC note only for exceptions".
  Rejected: the same EPICs with fewer documents; no EPICs at all.
- **DEC-2** The exception must be named, or it grows back. "The same, and every new skill or agent": a note for what breaks
  installed users, for what is too big for one pull request, and for every new skill or agent. The
  recommendation was to leave new skills out.
- **DEC-3** Skillery would no longer test the method it ships. "No, keep running some EPICs the full way as a test".
  The recommendation was to stop.
- **DEC-4** Many approvals slow work. The owner approves "Releases, breaking changes (retired skills included), irreversible
  steps".
- **DEC-5** The lead bot and the roadmap serve staged EPICs. "No, keep both for the few EPICs that remain": the bot,
  `openspec/roadmap.yaml`, its page and their checks stay. The recommendation was to stop both.

## Decisions of the coordinating session, not of the owner

- **DEC-6** The EPICs that run the full way are those that do not fit in one pull request: they need stages
  anyway, so the method is tested where it is meant to work. No third lane, no setting.
- **DEC-7** The note is archived in the pull request of its change. No separate plan, acceptance,
  documentation or archive pull request for such work.
- **DEC-8** Someone independent attacks the note of a breaking or migrating change before the build.
- **DEC-9** A changed skill or agent is tried in a real session before the merge, in proportion; a wording
  fix needs none.
- **DEC-10** Without a note, the goal or failure case, the proof and the review result stand in the pull
  request description.

## Success measure

From git and GitHub, over the 30 days after the merge, by the method of `inputs/evidence.md`:

| Measure | Before | Target |
|---|---|---|
| Merged pull requests that only close an EPIC | 23% (92 of 400) | under 5% |
| Words of method: `AGENTS.md`, `CONTRIBUTING.md`, `docs/rules/` and seven method pages | 14,953 | under 11,000 |
| Defects reported against skills other than `epic-delivery`, in 15 days | 15 of 31 | not more |

This change brings the words to about 11,900 and misses the second target. What is left is the authoring
guide, the register of pages a check needs, and the owner's rules; cutting them for the number would lose content.

Not to be used to reach them: closing work under other titles, method text moved outside the count, fewer
defects reported. The third measure is a guard only: it varies with the volume of work.

## Left out

- The method shipped to products is unchanged, except one sentence each in `epic-planning` and
  `epic-delivery`: a repository's own change path, if it has one, says what needs an EPIC.
- No new lane, template, tool, agent or page. The local gate, the review, the tests and the owner's yes are
  not weaker, and no automated check is removed. Outside an EPIC, the scored clarity gate, the second
  checker of a stage and the acceptance report are gone; the trial and the attack on the note take their place.
- `programming-partner-and-team-lead` keeps its use case UC-W18.E1b: it describes product repositories.
- P-0021 is changed by another session. The rules about plans, stages and the lead bot (P-0006, P-0011,
  P-0015 to P-0018) stay as they are, because they apply only to an EPIC.
- An EPIC already open finishes on the path it started.

## Impact

Contributors and agents working in skillery. People who install it see two sentences in two skills, and
have nothing to do.
