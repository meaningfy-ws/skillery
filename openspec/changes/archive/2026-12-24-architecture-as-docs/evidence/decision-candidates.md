# Decision candidates (task 3.5)

Marked by the owner on 2026-12-24: all 38 become decision records (D-34). `*` = recommended; recommended lines come first under each heading.

**Read:** 109 archived change folders, 108 of them with `DEC-` entries, about 1,300 entries. I scanned the opening line of each in `proposal.md`, `design.md` and `EPIC.md`, and read the listed ones further. Currency was checked against the repository for the main points only, not line by line.

**Left out:** superseded or reversed entries (the opencode and dual-CLI parity set, the `dist` branch, the strict-by-default navigator, the five review lenses, the CI merge gate); one-off work (renames, migrations, spikes, trials); delivery choices of one change (appetite, stages, proof, cut lines, file placement); and detail that sits inside a single skill. Some current decisions are left out only to keep the list short.

Quotes are word for word, cut at the end of a sentence, with the label and bold type removed.

## Catalogue shape and distribution

1. * `2026-10-26-single-source-distribution` DEC-2: "`bundles.yaml` is the single bundle definition." (container)
2. * `2026-10-26-rebundle-by-activity` DEC-1: "Bundles follow activities, and a bundle exists only when it holds something." (container)
3. * `2026-11-29-retire-opencode-distribution` DEC-2: "Four neutral habits stay enforced: `AGENTS.md` canonical, strict-YAML frontmatter, CLI-agnostic skill bodies, and a single `VERSION` with a single manifest." (container)
4. * `2026-10-26-rebundle-by-activity` DEC-14: "Only released items are installable *(re-shape 2026-10-27, a hard rule)*." (container)
5. `2026-10-26-single-source-distribution` DEC-1: "Skills are never copied inside the repo." (container)
6. `2026-10-26-single-source-distribution` DEC-3: "An agent belongs to exactly one bundle, declared in `bundles.yaml`." (container)
7. `2026-10-26-define-catalogue-model` DEC-4: "`meaningfy-core` requires nothing, and the requirement graph is acyclic." (container)
8. `2026-10-26-rebundle-by-activity` DEC-3: "Every skill and agent serves at least one use case, checked by the validator." (component)

## Skills, agents, mods and checks

9. * `2026-10-26-agent-authoring-standard` DEC-1: "An agent body states role, job, dispatch contract and glue only; any reusable method moves to a skill." (component)
10. * `2026-11-09-navigator` DEC-2: "a **fifth artifact type, Mod**, home `mods/<name>/`; rule: *a mod observes, displays and calls commands; it carries no method*." (component)
11. * `2026-12-05-harden-checks-and-tests` DEC-4: "A new top-level folder `quality/` holds the checks, as a sixth artifact type in `governance.md`; the top-level folder check allows it." (container)
12. * `2026-12-13-orchestrate-external-skills` DEC-1: "External skills complete, extend and strengthen skillery; they are not rivals of each other or of ours." (context)
13. `2026-12-13-orchestrate-external-skills` DEC-7: "A Meaningfy preference always wins." (context)
14. `2026-10-26-agent-authoring-standard` DEC-2: "One job per agent." (component)
15. `2026-10-26-agent-authoring-standard` DEC-3: "Three agent types, declared in frontmatter: `delegated` | `lead` | `scheduled`." (component)
16. `2026-12-16-skill-types` DEC-1: "Four types only; enforcement merges into policy and governance into methodology (handbook, 2026-12-14)." (component)
17. `2026-11-16-lean-skills` DEC-2: "Budget per skill: 24 KB of prose (body plus references), with a body target of 6 KB." (component)
18. `2026-11-09-navigator` DEC-5: "**loose by default, strict opt-in per repo**, mode always visible, drop-to-loose always available." (component)

## Delivery method

19. * `2026-11-08-align-agent-team-delivery` DEC-1: "a new skill, `epic-delivery` (bundle `meaningfy-building`), owns delivery: sessions, the team, the loop and its scaling, the brief's standing rules, authority, the question format, verification vs validation, the upstream rule." (component)
20. * `2026-12-14-stage-sessions` DEC-4: "Local gates are the merge gate, and CI is fully advisory (owner, 2026-12-14)." (container)
21. * `2026-11-14-test-strategy` DEC-3: "A test is a criterion agreed before the work, a pass or fail result, and its evidence." (component)
22. `2026-12-14-stage-sessions` DEC-1: "One session per stage." (component)
23. `2026-10-27-subagent-dispatch` DEC-1: "Fresh by default; fork only by exception." (component)
24. `2026-12-14-review-restructure` DEC-2: "Three lenses: `correctness` (L2's region), `design` (L3, L4 and L5) and `security` (L1)." (component)
25. `2026-12-15-initiative-flow` DEC-2: "Each EPIC is delivered start to finish on its own branch in its own worktree, off `develop` once its PLAN is there and its `Starts after:` is met; all its stage PRs come from it (X-16)." (container)
26. `2026-12-15-roadmap-spine` DEC-2: "(by recommendation) `roadmap.yaml` is the order of record; a proposal's `Starts after:` line is a checked copy, and a proposal with no such line is not checked." (code)

## Knowledge, records and rules

27. * `2026-12-23-artefact-governance` DEC-1: "Every fact has one source, and every other place that shows it is derived by a command and guarded by a check (owner, O-1, O-2, O-5)." (container)
28. * `2026-12-22-architecture-records` DEC-10: "Each row carries `status` (draft, planned, present, as `living-specification` defines them), `realised_by` (required when planned), `read_by` and `read_on` (required when planned or present), `confirmation_strength` (generated, checked, reviewed) and `confirmation` (always: the command or test, or the reason when reviewed)." (code)
29. * `2026-10-29-rules-in-every-session` DEC-2: "(owner, 2026-10-29, confirmed the same day): The store follows the work." (context)
30. `2026-10-29-rule-learner` DEC-3: "(owner): Rules are approved per session and revised weekly." (component)
31. `2026-11-15-rules-first-memory` DEC-6: "*(owner, Q-1)*: Project state belongs in the spine and the repository's docs." (context)
32. `2026-12-20-assurance-profile` DEC-1: "`assurance-profile` is a new `policy` skill in `meaningfy-building` (owner decision 1)." (component)

## Public catalogue and business boundaries

33. * `2026-10-27-add-devops-bundle` DEC-1: "skillery holds the practice and the expectations; the repos hold the instance (owner, 2026-10-27)." (context)
34. * `2026-10-27-add-sales-bundle` DEC-3: "Skillery holds method, never Meaningfy's CRM data." (context)
35. * `2026-09-15-add-vault-assistant` DEC-5: "The skill carries the method; the vault carries the person." (context)
36. `2026-09-15-add-vault-assistant` DEC-13: "The company memory is recalled, never written, from a vault session." (context)
37. `2026-10-29-define-blc-engagement-model` DEC-1: "**Presale is the only free stage.**" (context)
38. `2026-12-23-commercial-portfolio` DEC-7: "skillery holds the package template and the general rules, never a package's prices or terms." (context)
