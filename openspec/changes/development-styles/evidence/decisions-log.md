# Decisions log

## Shaping and planning

- 2026-12-23 · folder · renamed from the working id `two-coding-styles` to `development-styles` · the owner's yes in round 3 (DEC-1)
- 2026-12-23 · seed · two local paths naming a project replaced by a label · the repository is public; the owner's yes in round 3
- 2026-12-23 · DEC-5 · the planned mark sits on a phase, not on the whole `low-code` style · the owner asked whether existing skills can be reused for low-code
- 2026-12-23 · DEC-7 · a Critical project takes `engineered` unless a decision id says otherwise · assumed by the planner, not asked (`inputs/qa.md` A-1)
- 2026-12-23 · DEC-1, DEC-4, DEC-5, DEC-9 · re-shaped before the PLAN: three parallel lifecycles became two layers (discovery, realisation) with the styles as paths through them; P-0013 is scoped to engineered realisation, no longer to a style · the owner asked whether one approach builds on another, and said yes to the layered definition
- 2026-12-23 · DEC-11 · added: a promotion hands over `product-discovery`'s seed form · the layers compose only if the handover is defined once
- 2026-12-23 · DEC-10 · the unit of a style is the repository, not the project · the owner's seed mixes a platform front with an engineered service; the owner's yes in round 5
- 2026-12-23 · DEC-12 · added: two approvals at a promotion · a business user cannot judge what a promotion commits; the owner's yes in round 5
- 2026-12-23 · parked · the EPIC is frozen with the delta of `development-styles` and no PLAN; the deltas of the three modified capabilities come with the PLAN · the owner: derive the plan later
- 2026-12-23 · roadmap · initiative `development-lifecycles` added with this EPIC and three unshaped rows · the owner's yes to an initiative (DEC-2); the three rows are the planner's assumption (`inputs/qa.md` A-2)
- 2026-12-23 · resumed · the parked line left the proposal and the PLAN was derived · the owner's go for the PLAN
- 2026-12-23 · specs · the ADDED delta of `development-styles` gained the record requirement, and "scaffolds as before" now excepts the style record and its check · D-1, D-3
- 2026-12-23 · closing round · no question for the owner: no scope change, breaking public interface or irreversible step; merge policy is P-0009; no external library; RISK-1..3 accepted in shaping · the owner's constraint on the closing round

## Delivery decisions

- D-9 (stage 1) · the answers each case gets when the interview asks are fixed in `evidence/cases.md` before the baseline; the baseline is one turn per case · B's prompt says only what F-3 records, so without a fixed answer it could resolve to `engineered` · undo: drop the answers table
- D-10 (stage 1) · one builder per task, no bundle of the small tasks · rule P-0011 · undo: none needed
- D-11 (stage 1) · `origin/develop` merged into the branch, not rebased · the incoming change is large and the branch is already pushed · undo: rebase before the stage merge
- D-12 (stage 1) · the task gate is the edited test file plus `make lint`; the full gates are `make validate` and `make validate-spine` · `AGENTS.md` names no *Checks* block · undo: name them there
- D-13 (stage 1) · merge under `local-gates` with `gh pr merge --admin`, without waiting for CI · rule P-0009, which overrides "merge only on green CI" (#415) · undo: revert the merge commit
- D-14 (stage 1) · task 1.5 also adds the skill's row in `skill-orchestration` and its entry in use case UC-W18; the six facets sit in the skill's frontmatter, so `facets.yaml` is unchanged · `make lint` requires both and the PLAN named neither · undo: revert the two lines
