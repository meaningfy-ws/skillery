# Acceptance report: low-code-realisation

## In short

A repository can be recorded as `low-code`, but until now the work stopped after discovery: nobody
owned setting up, building and running the three platforms (Appsmith for screens, NocoDB for data, n8n
for processes), and git did not hold what ran on them. This EPIC adds a skill, `platform-realisation`,
and a small tool that saves each platform's structure into git as files and loads it back onto empty
instances, with secrets and live business data kept out. A `low-code` repository now also reports where
the work stands at each stop, and a short page tells a new user what to say first. The aim, that
low-code cycles are faster than engineered ones, is **not yet measured**.

## What was done

- **Stage 1, baseline and round-trip trial** ([PR 975](https://github.com/meaningfy-ws/skillery/pull/975)):
  a neutral trial case, one run of each lifecycle on release 5.2.0, and a proof that each platform can
  be saved and loaded back on disposable instances.
- **Stages 2 to 4, the tool, the three platforms, the skill, the phases and the status** ([PR 982](https://github.com/meaningfy-ws/skillery/pull/982)):
  save (`capture`), compare (`drift`) and restore (`load`) with their refusals, the secret gate, one
  adapter per platform, the `platform-realisation` skill and its references, the status script, and the
  phase owners.
- **Stage 5, first-use page and probes** ([PR 985](https://github.com/meaningfy-ws/skillery/pull/985)):
  the first-use page, the changelog and README rows, the ownership and trigger probes, and the moved
  scenarios.
- Planning: [PR 958](https://github.com/meaningfy-ws/skillery/pull/958).

## How it was done

Stage 1 proved first that each platform can be saved and recreated, before any later work started. The
state tool is ordinary tested Python; the platforms are proven by running instances. Tasks of stages 2
and 3 were built in parallel on task branches and merged together. Every stage had a review and an
independent check; findings that could leak a credential or delete the wrong object were fixed, the
rest are listed in [issue 973](https://github.com/meaningfy-ws/skillery/issues/973).

## Decisions to vet

- **D-3** Stage 1 merged with the engineered baseline still open, and it was finished in stage 1's PR
  (D-9). Consequence: none left. Recommendation: accept.
- **D-9** Builders for stages 2 and 3 started before the port was on the feature branch. Consequence:
  none left, the port was reviewed first. Recommendation: accept.
- **D-15, D-16** Two Major findings were fixed as Critical (a key leaving the machine, a first-use
  page a cold reader could not follow). Consequence: slightly more fixing than the floor asks.
  Recommendation: accept.
- **D-17** Task 5.4, the trial, moved to an after-the-fact owner check (open todos of `tasks.md`).
  Consequence: the success measure stays open until it runs. Recommendation: accept; it is your
  decision of 2026-12-24.

## Demo and assessment

- **Round trip (PASS).** `evidence/roundtrip.md` records, for each of n8n, Appsmith and NocoDB: capture
  on instance A, load into empty B, capture again, equal after normalisation, and the three wired
  together (the page reads rows, its button's workflow writes one on B). `make platform-roundtrip`
  runs this check.
- **Gates (PASS).** `make validate` and `make validate-spine` passed on the stage 5 head, checker
  unmet=0 on each stage.
- **Acceptance demo as the proposal words it** (the owner asks for the application in a fresh
  `low-code` repository, sees it run, sees it recreated from git): **not run**. It is the trial, task
  5.4, which waits for the release (D-17).

Against the success measure the verdict is **not yet measured**: neither lifecycle has a trial row on
the released skill, so "low-code is lower on time and operations" is neither passed nor failed.

## Measurements

| Lifecycle | Stop reached | Elapsed | Operations |
|---|---|---|---|
| `low-code` (5.2.0) | its own stop: prototype shown, no method to build the real application | 561 s | 62 |
| `engineered` (5.2.0) | running application | 3373 s | 465 |

These are baselines from `evidence/measure.md`, not the result: the two runs built different things
(a localhost prototype and a Python web application), and other work shared the machine. The
low-code row on the released skill, and the pass or fail, are written by task 5.4. **Not yet measured.**

## Left open

- Task 5.4, the trial and its measure, after the release and deploy, by a person who did not build the
  skill.
- No release: it waits for the head-to-tail-flow EPIC and your yes (your words of 2026-12-24 below).
- Findings under the floor: [issue 973](https://github.com/meaningfy-ws/skillery/issues/973).
- `gitleaks` is now needed for low-code work.

The owner accepted in chat on 2026-12-24: "okay i accept the prototype first , low code and not yet
for a new release, lets wait for head to tail epic first, then release".

## Your answer

Reply `accept low-code-realisation` or `reject low-code-realisation: <what is wrong>`.
