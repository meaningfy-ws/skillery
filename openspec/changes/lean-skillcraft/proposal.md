# EPIC: Lean skillcraft, one change in one pull request

**Parents:** `catalogue-governance`, `skill-crafting-method`
**Starts after:** none
**Extends:** the direct pull request path of `docs/modules/ROOT/pages/development/index.adoc` §3

## Why

Changing a skill in skillery costs more process than change. `retire-vault-assistant` added 133 lines
of skill text and documentation and 1,450 lines of planning and records, in six pull requests. A fix to
one script took 9 minutes to build and 31 minutes to close. Of the last 400 merged pull requests, 92
(23%) only close an EPIC.

The extra steps are not what protects users. Independent review, tests and a run of the changed skill in
real sessions caught the defects; the acceptance reports, archive pull requests and cost records caught
almost none. 16 of the 31 defects reported since 16 December are in `epic-delivery`, the process
machinery itself. The numbers and their limits are in `inputs/evidence.md`.

## Appetite

`MEDIUM`: the method pages, two living specs, a few rules and checks change; no skill changes its job.

## Kind

`general`: method text and the checks that hold it.

## Three shapes

| | A. One pull request (recommended) | B. Same EPICs, fewer papers | C. No EPICs |
|---|---|---|---|
| Idea | Every change is one pull request. An EPIC note is the exception | What is an EPIC today stays one, planned in its first pull request and closed in its last | Issues and pull requests only |
| Dropped | Plan, acceptance, documentation and archive pull requests; scored gate; acceptance report, hand-over, cost and docs records | Closing pull requests; scored gate; three of the records | All of `openspec/changes/`, the roadmap, the lead bot |
| Stays | Review, tests, full gate, a trial run before the merge; an attack on the note for breaking work | The same, and design, tasks, spec deltas and a decisions log | Review, tests, full gate, trial run |
| Risk | A large change is squeezed into one pull request; less rehearsal of our own shipped method | Little is gained for small work; "unsure: EPIC" keeps pulling work in | Nobody attacks a breaking change before it is built |
| A small script fix: today 3 pull requests, 11 files | 1, no file | 1, about 5 files | 1, no file |
| `one-config-file`: today 7 pull requests, 20 files | about 3, 1 file of at most two pages | about 3, about 8 files | about 3, one issue |

The costs under A, B and C are estimates; today's are measured. A deletes the most while keeping a
planning step where a mistake breaks users.

## Solution outline (shape A)

1. **The default.** One change is one pull request. Its description holds the goal or the failure case,
   what changed, how it was proven, and what the review found. This covers a new, renamed or retired
   skill too. Living specs and documentation change in the same pull request.
2. **The proof fits the change.** A test for logic; probes for a description; for text that changes what
   an agent does, a run in fresh sessions before the merge, with the old text and the new; for
   an upgrade step, the step followed once in a throwaway project.
3. **Four things never drop:** one independent review, tests for logic that can break, the full local
   gate, and the owner's yes for a release, a breaking public interface or an irreversible step.
4. **The exception.** An EPIC note, one `proposal.md` of at most two pages with its list of pull
   requests. An independent reader attacks it when the work breaks or migrates something. The last pull
   request archives it. No other file is required.
5. **The heavy text goes.** The EPIC parts of the method pages, the rules and the checks that hold them are
   deleted, not moved. "Unsure: EPIC" becomes "unsure: one pull request".

## Success measure

From git and GitHub, over the 30 days after the merge, by the method of `inputs/evidence.md`:

| Measure | Today | Target |
|---|---|---|
| Merged pull requests that only close an EPIC | 23% (92 of 400) | under 5% |
| Words of method: `AGENTS.md`, `CONTRIBUTING.md`, `docs/rules/` and seven method pages | 14,953 | under 11,000 |
| Defects reported against skills other than `epic-delivery`, in 15 days | 15 of 31 | not more |

Not to be used to reach them: closing work under other titles, method text moved outside the count, fewer
defects reported. The third measure is a guard only: it varies with the volume of work.

## Demo

The owner asks for a small change to a skill and sees one pull request, with its proof and its review, and
no change folder.

## Key decisions

Proposals until the owner answers the round in `inputs/evidence.md` §5.

- **DEC-1** Process outweighs change. Shape A. Because: it cuts the most and keeps what caught defects.
- **DEC-2** The exception must not grow back. An EPIC note only for work that breaks installed users or cannot be one reviewable pull request.
- **DEC-3** A wrong install offer passed its stage's review; real sessions found it at acceptance, when the text was already on `develop`. The trial run moves before the merge.
- **DEC-4** Many approvals slow work. The owner approves releases, breaking changes and irreversible steps. Because: nothing reaches users before a release.
- **DEC-5** Skillery would no longer rehearse the method it ships. Accepted: a change to that method gets one trial in a throwaway project before a release.
- **DEC-6** The lead bot and the roadmap serve many staged EPICs. Both stop for skillery once the open EPICs close; issues are the list of work, and the shipped skills keep both.

## No-gos

- No change to the engineering method shipped to products, except one sentence each in `epic-planning` and
  `epic-delivery`: the repository's own change path decides whether they apply.
- No new lane, template, tool, agent or page.
- No weaker gate and no test removed, except those that hold deleted method text.
- No rewriting of archived changes or of living specs beyond those named below.
- No EPIC in flight is converted; each finishes on the path it started.

---

## What Changes

- `AGENTS.md`, `CONTRIBUTING.md` and the pages `index`, `spine`, `lessons-loop`, `workflows` and
  `epic-change-memory-mapping` under `docs/modules/ROOT/pages/development/`: the lean path; the EPIC text deleted
- `docs/rules/`: P-0006, P-0010, P-0011, P-0015 to P-0018 and P-0021 retired or narrowed, by the owner's approval
- `tools/repo_lint`, the roadmap check and `tests/test_behaviour_case_rule_text.py`: follow the new text

## Capabilities

### Modified Capabilities

- `catalogue-governance`: the repository work loop
- `skill-crafting-method`: the change path and the proportionate proof
- `programming-partner-and-team-lead`: when a direct pull request is enough, if its use case covers skillery

## Impact

Contributors and agents working in skillery. Nothing changes for people who install it.
