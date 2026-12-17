# What a check covers

An agent works towards what is checked, not towards what was meant. The gap between the two is where
the defects stay, so name the gap before you rely on a pass.

Source: R. Hoehndorf's account of building an OWL reasoner with coding agents
(<https://arxiv.org/html/2612.07506v1>). It is one project with one maintainer and no control group:
evidence that these failures happen, not how often.

## Before you rely on a pass

| Ask | Why (what the project saw) |
|---|---|
| On which object did it run: which inputs, which commit, and has what it read changed since, and the command a user runs? | results from an earlier build were quoted for the release; every benchmark set options the plain command did not |
| Which step does it cover, and what checks the step before and the one after? | the proofs held; most defects sat in the untouched step that fed the proved one |
| Who chose the inputs, and had the author seen them? | 591 of 592 classified on the sample (over several builds), 97 of 189 on the first unseen set |
| Would it fail if the work were wrong? Run it once on a planted fault | a test against overfitting searched only for names, and missed five fitted rules |
| How many cases did not run, were refused, fell back or timed out? | a job was called healthy although every row it produced was a start-up error |
| Did it answer, or only exit cleanly? Count the expected rows; an empty result is not a pass | a check that printed nothing passed every case it never ran |
| What happens where it cannot decide? It says so; test the condition under which it answers | a silent default reads as a yes |
| Is what was delivered the mechanism asked for, or another with the same output? | a substitute passes every check on the output |

The answers make the report line: *checked X with Y on Z; not covered: W*.

## Tuned against a sample

Work that is revised until a score rises fits the sample: in the source, five rules each served
exactly one of 592 cases. It happens to prompts, descriptions and wording as it does to code.

1. Split the cases before the first run. Revise on one part; keep the other held out.
2. The one who revises sees only the count on the held-out part, never its cases.
3. A held-out case used to revise is no longer held out: replace it before the next score.
4. A branch, threshold or sentence that serves one known case is a finding: generalise or remove it.
5. Hide what gives the answer away: file names, folder names, the order of the cases.

## Compared with a reference

The reference may be a published tool, a golden file, an older version or a second model.

1. Generate small inputs as well as taking real ones; small ones disagree in a readable way.
2. Reduce each disagreement to the smallest input that still shows it.
3. Settle it by the specification or a hand derivation, not by which side is more trusted or by a
   majority. The reference, the harness and the input can each be the wrong one.
4. Keep the reduced case as a test, with the reason for the verdict.
5. Run a fast path, cache or special case against the general path, on one build.
6. Check a port by the original's behaviour, not by its comments.

## Per activity

"Gap" means no check in this catalogue covers it: say so and let a person judge.

| Activity | A pass covers | It misses | Cheapest second check | Owner |
|---|---|---|---|---|
| Code | the cases the tests name | the seam between two components; inputs nobody named | a property per invariant, by an agent that did not build it (CHK-153) | `epic-delivery`, `cosmic-python` |
| Port or second implementation | equal output on the shared cases | a fault both share; another algorithm | generated small inputs, then *Compared with a reference* | `epic-delivery` |
| Schema and generated code | the output is fresh and stable (CHK-74) | whether it says what the model means | one valid and one invalid instance per constraint (CHK-70) | `linkml-engineering`, `conceptual-modelling` |
| Rule set | the rules as written | the translation from the text, and from the data to facts | a test per obligation (CHK-77); a person reads each paraphrase (CHK-76) | `formal-reasoning` |
| Domain model | it is well formed | whether the domain works that way | competency questions agreed beforehand (CHK-71); the domain expert (CHK-72) | `conceptual-modelling` |
| EPIC and PLAN | the text is complete and clear | whether the plan survives a bad input | an attack on the PLAN (CHK-64) | `epic-planning` |
| Documentation | links, build, style | whether a reader can act on it; whether the gate bites | a cold reader (CHK-33); a planted bad page (CHK-154) | `technical-writing` |
| Estimate and offer | the arithmetic and the form (CHK-90) | work nobody listed | exclusions equal the scope's "out" list (CHK-91) | `estimation`, `proposal-writing` |
| Contract | agreement with the library and its parent (CHK-93) | whether a clause does what the party needs | the adversarial reader on what a party can claim (`guardrails`); then the owner or counsel | `contract-practice`, `guardrails` |
| Skill or agent text | it is well formed; its tuning queries fire | queries not used to tune it | held-out queries in the trigger set (CHK-121) | `tests/evals/README.md` |
| Infrastructure | the service starts and is healthy (CHK-39) | whether it does its job; whether the backup restores | live acceptance (CHK-38); a restore drill (CHK-44) | `stack-operations`, `service-reliability` |
| An agent's report | what it says it did (CHK-110) | what it substituted or left out | a fresh agent on the work itself (CHK-109) | `guardrails` |
