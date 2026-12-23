# Acceptance report: product discovery

Date: 2026-12-23. **The demo with you has not been run**, and the automated checks in the build service are
switched off (section 5). Please read those two points before answering.

## 1. In short

A business user who is not technical had no guided way to say what they want, see it as screens and correct it
before the work was planned. There is now a skill (a set of instructions for the agent), `product-discovery`. It
asks the user about the product, writes nothing until they say "go", builds a clickable trial version (a
prototype) on example data, and on approval leaves a record of each screen and a starting document for planning
the real work.

## 2. What was done

- **Stage 1, screen records** ([#877](https://github.com/meaningfy-ws/skillery/pull/877)): the project's
  architecture records can now hold screens, and the automated record check reads them.
- **Stage 2, the prototype template** ([#879](https://github.com/meaningfy-ws/skillery/pull/879)): a small web
  application to start each prototype from, with three automated checks (types, code style, a browser test).
- **Stage 3, the skill** ([#887](https://github.com/meaningfy-ws/skillery/pull/887)): the instructions, the form
  for the starting document, the technical reference, registration and user documentation.

## 3. How it was done

The plan was scored and attacked before building. Each stage was built test-first, passed the local checks and was
merged by pull request. Stages 2 and 3 were also reviewed; stage 1 was small enough to skip review. Only the most
serious review findings were fixed; the rest are listed in
[issue #880](https://github.com/meaningfy-ws/skillery/issues/880). The skill was tried before and after on a
scripted conversation ([baseline record](baseline.md)).

## 4. Decisions to vet

The numbers refer to the [plan](../design.md) and the [decisions log](decisions-log.md). My recommendation is to
**keep** each one unless it says otherwise.

Taken while planning, without asking you:

- A screen record is linked to use cases (written descriptions of what a user does) by a new link called
  "serves", and every screen must cite at least one, so a screen with no use case first needs a draft one.
- A screen is marked "planned" at approval and "present" when the change that builds it is filed away (D-2).
- A project at the lightest quality level with no architecture folder gets no records, only words (D-4).
- The trial version does not check data coming from a real server against the model's value limits (D-5).
- Two usual browser-test rules (tests written as plain-language scenarios, accessibility checks) do not apply to
  prototypes (D-7).
- The order of interview topics, the change and branch naming, and the story's file name (D-11).
- The screens and the starting document are merged on their own before the real work is planned (D-12).
- The skill was first listed in the registry of documents under another owner until it existed (D-10); that
  registry had not reached the main line, so no row was added.
- The extra test scenarios proposed in planning were adopted as written.
- Nothing detects rows typed by hand into the example data, or a project weakening its own checks.

Taken while building:

- **D-13, D-14:** ways round the code-style checks found in stage 2 were closed; two further ones remain (#880).
- **D-15:** the skill was added to the programming team lead's use case, which the checks require.
- **D-16:** stage 3 was merged without waiting for the build service, under your standing rule.
- **D-17:** each task had its own builder.
- **D-18:** a screen, field or action must trace to what the user said or approved; the data model supplies only
  names and values, so the agent cannot add a field nobody asked for.
- **D-19:** a record becomes "planned" only if the user read what it says and agreed; otherwise it stays "draft".
  This differs from D-2 and from the scenario "Approval makes the rows planned", which both say the rows become
  planned at approval. Keep D-19. Task 4.2 (the last specification update, before filing the change away)
  reconciles the three. The task's written scope covers only the records specification, so this is added to it.

## 5. Demo and assessment

**Demo: not run. No demo scenario has a pass or a fail.** It is a manual run in which you play the business user
(task 4.1), so it cannot be run unattended. Steps, about 30 minutes of your time (an estimate):

```bash
REPO=/home/lps/work/workspace-charm/agent-skills/.worktrees/product-discovery
$REPO/skills/project-setup/scripts/scaffold.sh -p demo -n "Demo" --target /tmp/pd-demo
cp -r $REPO/tests/fixtures/prototype/model /tmp/pd-demo/model
cd /tmp/pd-demo && git init -q; git add -A && git commit -qm "chore: demo set-up"
claude --plugin-dir $REPO/bundles/meaningfy-building
```

1. Describe a two-screen feature. Before saying "go", confirm with `git status` that nothing was written.
2. Say "go", run the prototype, ask for one change and see it. Then approve.
3. Check the records from the demo folder (the new project's own check predates screen records):
   `$REPO/.venv/bin/python $REPO/skills/project-setup/assets/templates/quality/check_records.py architecture $REPO/quality/architecture-records/records.yaml`
4. Read the starting document, `inputs/seeds/prototype.md`, under the change's folder.

The full list of scenarios is in [the manual feature](../../../../tests/manual/product-discovery.feature). The
[set-up](baseline-protocol.md#set-up) is the one used for the trials.

**What has been shown.** On the scripted conversation, with an agent standing in for the user, the result was
**2 of 6 without the skill** and **6 of 6 with it** (the first run with it scored 5 of 6; the instructions were
corrected and the run repeated). Both trials predate D-18 and D-19, so your demo is their first trial.

**The success measure** is that all six deliberately planted faults are rejected and the clean example passes. It
was met on this computer on 2026-12-23, at commit `9f57b7c3`.

**There is no build-service run to link.** The `validate` workflow is disabled by hand in the repository
(its state is `disabled_manually`), and I found no run of it for this change. So the new jobs have never run
there, although task 2.12 asked for that job to pass on the pull request and was ticked. I did not switch it on.
My recommendation is to switch it on and see it pass before the next release.

## 6. Measurements

| Target | Measured on this computer |
|---|---|
| 6 of 6 planted faults rejected (before: 0 of 6) | 6 of 6 |
| The clean example passes | yes |
| Type and style checks, including the planted faults | 46 tests passed |
| Browser checks | 5 tests passed |
| Record checks for screens | 8 tests passed |

The planted faults: a stand-in data source missing a field; a real data source with a different signature; example
data that breaks the model; a screen citing an unknown use case; a style violation; a removed screen element.

## 7. Left open

- The demo (task 4.1), then the last specification update (task 4.2).
- The disabled `validate` workflow.
- [Issue #880](https://github.com/meaningfy-ws/skillery/issues/880): findings not fixed, including ways round the
  code-style checks, and missing warnings about real personal data and passwords in example data.
- The front-end packages are pinned to exact versions and will age.

## 8. Your answer

Run the demo first, then reply `accept product-discovery` or `reject product-discovery: <what is wrong>`.
