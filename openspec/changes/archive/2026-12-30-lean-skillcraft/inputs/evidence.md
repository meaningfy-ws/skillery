# Evidence: where the process effort goes, and what it catches

Secondary to `proposal.md`; never groomed. Measured on 2026-12-30 on `develop` at `393d436bb`.

## The owner's words, 2026-12-30

- "in this repo, what workflowe do we follow? the heavy engineering workflow is too heavy, with epcis suepr well checked and buildign etc ... can we adopt a mroe lean approach to skills building and managing?"
- "start a new epic about doing this skillcraft more leand a easier"

need: a lighter way to change skillery itself; no existing skill or page gives it.
fit: it changes `catalogue-governance` and `skill-crafting-method`; no product requirement.

**Assumed scope, for the owner to correct.** In: how skillery itself is developed (`AGENTS.md`, `docs/modules/ROOT/pages/development/`, `docs/rules/`, its gates, its use of `epic-planning`, `epic-delivery` and the roadmap lead). Out: the engineering method that skillery ships to product repositories, except the cases named at the end.

## 1. Where the effort went

Lines added, from the merge commits. *Record* is everything under `openspec/`; generated files are left out. Times run from commit and merge stamps, so they are elapsed time, not work.

| Change | Pull requests | Record files, words | Record | Skills, agents, tools | Tests | Time after the last build merge |
|---|---|---|---|---|---|---|
| `concept-classification`, a new capability | 9: plan, 6 build, 2 close | 23, 40,101 | 3,112 | 9,797 | 12,185 | 4 h 34 min, waits included |
| `one-config-file`, settings | 7: plan, 2 build, 1 fix, 3 close | 20, 18,586 | 1,702 | 1,007 | 2,359 | 51 min, build 95 min |
| `retire-vault-assistant`, texts only | 6: plan, 3 build, 2 close | 21, 18,428 | 1,450 | 48, and 85 of documentation | 3 | 70 min, build 49 min |
| `archived-handover-check`, one script | 3: build, 2 close | 11, 3,342 | 407 | 45 | 126 | 31 min, build 9 min |
| #1163, direct: five scripts | 1 | 0 | 0 | 63 | 155 | none; 31 min in all |
| #1157, direct: one recipe | 1 | 0 | 0 | 1 | 8 | none; 9 min in all |

The 7 pull requests of `one-config-file` include #1195, a fix of its review findings made during the close.
Planning time is not measurable: the plan arrives as finished commits. The number of sessions is not measured. The sessions' own cost reports call their figures a lower bound; in `retire-vault-assistant` the closing check cost more (3.22) than the reviews of the three stages together (0.90).

Over the last 400 merged pull requests (2026-12-20 to 2026-12-30), by title: 42 acceptance, 41 archive, 9 documentation stage. That is 92, or 23%, that only close an EPIC. About 30 more only plan.

## 2. What each step caught in these changes

| Step | Real defects it caught | Reading |
|---|---|---|
| Independent review of the change | Ways to lose an approval or an override (#1192); a skipped note (#1144); a refusal that hid an emptied recipe (#1157); one critical point and five warnings (#1163) | Keep, always |
| Tests first, and a tester on risky code | Part of the same losses in #1192: 3 of 4 findings accepted | Keep; the tester only where data can be lost |
| Running the changed skill in real sessions | Two skills told people to install a plugin they already had: `meaningfy-voice` in 7 of 7 Sonnet sessions, `skill-orchestration` in 4 of 8. The review of that stage had passed (#1173, found in #1176) | Keep, and do it before the merge |
| Second checker after the review | 3 real failures in `one-config-file`, 1 of them older than the change | Keep for risky work |
| Attack on the plan | 24 counterexamples in `one-config-file`, 10 of them breaks; 17 findings in `retire-vault-assistant` | Worth it for work that breaks or migrates; the build might have found some later |
| Scored clarity gate | 10 and 5 gaps, mostly in the plan's own wording; at least one design fault (a default repository's move read as a deleted profile) | Merge into the attack |
| Full local gate | One format line, a stale generated page and a sentence a test holds (#1193) | Keep: it is cheap and guards every change |
| Acceptance report and record | None by itself. The second verifier found miscounts in the report | Drop; its trial run moves before the merge |
| Documentation stage | One real gap (`one-config-file`); at least 49 of the 60 December records say "no docs owed" | Drop; documentation goes in the change |
| Archive pull request | 4 findings, all in the archive and the spec text it had just merged (#1197) | Drop as a step of its own |
| Review-cost record, hand-over note | None | Drop |

Since 20 December most acceptances rest on the owner's "accept" or on a standing "accept all", and I found no rejection in those records. A keyword search read them, not a full reading.

**Limits.** Four EPICs and four direct pull requests are a small sample. A step that caught nothing here may catch something elsewhere. Direct pull requests are also the smaller and safer ones, so they do not prove that large work is safe with one review.

## 3. What escaped all of it

31 issues with the label `bug` were opened from 16 to 30 December. By the skill in their title, 16 are about `epic-delivery` alone: the process machinery is the largest source of defects. `project-setup` has 9.

- The 5.5.0 upgrade notes told people to copy 3 scripts instead of 15; corrected the same day in 5.5.1.
- An upgrade step silently drops a project's own recipe (#1091).
- `make quality-fetch` deleted any folder it was given (#1099).
- The hand-over gate blocked one session 13 times in 30 hours with a demand that could not be met (#1090).
- A low-code project got the full method for a language button: 19,500 words, 5 h 40 min for the first of eight stages (#1168).

What found those I read was use: an upgrade of a real project, a long session, an adversarial run. So the check that must not be lost is **using the changed thing once as its user would**, upgrade steps included.

## 4. What enforced the heavy path before this change

Found while building: `pr-trace` refused a pull request that named a note by its archive path. The other
checks already accept a change without a folder, and a note written straight into the archive.

- **Binding and method:** `AGENTS.md` (*Change path*, "Unsure: EPIC"); `index.adoc` §3 (change path, EPIC delivery, validation table), §7 (batch EPICs), §9 (EPIC line); `spine.adoc`, `lessons-loop.adoc`, `epic-change-memory-mapping.adoc`, the EPIC parts of `workflows.adoc`.
- **Living specs:** `catalogue-governance`, *The repo work loop and the done-checklist are normative*; `skill-crafting-method`, which keeps the change path; `programming-partner-and-team-lead`, UC-W18.E1b.
- **Tests and lints:** `tests/test_behaviour_case_rule_text.py` cuts the page at the text `* [ ] EPIC:`; `plan_shape` in `tools/repo_lint` wants a kind and an appetite in every open change; the roadmap check wants every open change in `openspec/roadmap.yaml`; the workflow `pr-trace`.
- **Rules, in the owner's words:** P-0006, P-0010, P-0011, P-0015 to P-0018 and P-0021 speak of EPICs, plans, stages or the lead bot. They change only by the owner's approval.
- **Not an obstacle:** 40 merges into `develop` since 20 December changed `openspec/specs/` with no change folder. Issue #1134 was still sent through an EPIC because its fix changed a living spec. The practice contradicts itself.

Shipped files the lean path touches: one sentence each in `epic-planning` and `epic-delivery`, saying that a repository's own change path decides whether they apply. Today `epic-planning` says so for a bug fix only.

## 5. Questions for the owner

One round, answered on 2026-12-30. The answers, in the owner's words:

1. "One pull request per change, short EPIC note only for exceptions" (a).
2. "The same, and every new skill or agent" (b, against the recommendation).
3. "No, keep running some EPICs the full way as a test" (b, against the recommendation).
4. "Releases, breaking changes (retired skills included), irreversible steps" (a, with retired skills named).
5. "No, keep both for the few EPICs that remain" (b, against the recommendation).

**Correction.** Questions 2 and 4 argued that nothing reaches users before a release. That is wrong: Claude
Desktop reads `develop`, so a merge reaches its users at once
(`docs/modules/ROOT/pages/development/releasing.adoc`). The two sentences are corrected below. The owner
answered on the wrong text; the method now asks for the trial before the merge.

The questions as put, apart from that correction (the decision ids are those of the first draft):

1. **How much process do we remove?** (a) One pull request per change by default, with a short EPIC note only for the exceptions. (b) Keep the EPIC for the same work as today, with fewer documents and no closing pull requests. (c) No EPICs in skillery at all. *Recommended: a.* It removes the most without losing the planning step where a mistake breaks users. → DEC-1
2. **Which work still gets an EPIC note?** (a) Only work that breaks something for people who installed skillery, or that cannot fit in one pull request a person can review. (b) The same, and every new skill or agent. *Recommended: a.* A small new skill is easy to review, and to take back before a release for everyone but Claude Desktop users. → DEC-2
3. **May skillery stop using its own full method on itself?** The method stays in the product for other projects, but we would no longer test it daily by using it here. (a) Yes, and a change to that method gets one trial in a throwaway project before a release. (b) No, keep running some EPICs the full way as a test. *Recommended: a.* → DEC-5
4. **What do you want to approve yourself?** (a) Releases, breaking changes and steps that cannot be undone. (b) The same, and each new or retired skill before its merge. *Recommended: a.* Except in Claude Desktop, nothing reaches users before a release, which you approve. → DEC-4
5. **Do we stop the lead bot and the roadmap page for skillery?** (a) Yes, once the EPICs now open are closed; GitHub issues become the only list of work. (b) Keep both for the few EPICs that remain. *Recommended: a.* Both exist to run many EPICs in stages; other projects can still use them. → DEC-6
