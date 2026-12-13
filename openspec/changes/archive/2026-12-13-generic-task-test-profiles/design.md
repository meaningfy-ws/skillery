<!-- PLAN (design half). Derived 2026-11-14; revised 2026-11-14 to 2026-12-05; rewritten
     2026-12-05 after gate run 8 (D-51) so that every entry states the current decision once.
     History (attacks, gate runs, the check against A, the timeline): evidence/delivery-log.md.
     Which entry was corrected when: § Revision log. -->

> Derives from: EPIC `generic-task-test-profiles` ([`proposal.md`](proposal.md)), DEC-1 to DEC-18.
> Depends on: EPIC A `test-strategy`, delivered and archived 2026-11-14
> ([`design.md`](../archive/2026-11-14-test-strategy/design.md), D-1, D-2, D-3, D-8).
> Checked against `develop` at 2da2929 (2026-12-05); stage 4 ([D-69](#d-69) to [D-72](#d-72))
> against the head of stage 3, 8613a3db (2026-12-13).

## Context

Four kinds of piece are written today with no criterion stated first and no reader who tries to
break them: `test-strategy`'s `generic-writing` matrix marks both as `gap → D`. What exists:

- **`guardrails`** § 5 *Subagent dispatch* owns the brief rules, *Fresh, not a copy*, and the base
  report ([`references/subagent-reports.md`](../../../skills/guardrails/references/subagent-reports.md));
  the *reviewing* purpose adds "findings by severity with location and the rule they break; a
  verdict" (line 31). The reader takes the findings and leaves the verdict. The one table of tools
  per activity is [`references/activity-tools.md`](../../../skills/guardrails/references/activity-tools.md);
  its lint checks that each agent named in a row's *Agents* cell carries the row's tools. The
  description is 681 characters by the lint's count. Prose is 19,921 bytes (body 14,087,
  `references/` 5,834) of the 24,576 budget. The model per agent role is in
  `assets/model-matrix.json` (`cold-reader`: `sonnet`).
- **The four owning skills** hold method and no profile:
  [`proposal-writing`](../../../skills/proposal-writing/SKILL.md) (*Workflow*, four steps),
  [`contract-practice`](../../../skills/contract-practice/SKILL.md) (*Intake interview*, four
  bullets; *The contract workflow* table, row *review*; *Lawyer-review flag*),
  [`executive-communication`](../../../skills/executive-communication/SKILL.md) (*Workflow* step 1,
  *Diagnose before you structure*) and [`meaningfy-voice`](../../../skills/meaningfy-voice/SKILL.md)
  (channel pointer at SKILL.md line 26; `references/channels/linkedin.md` and `blog.md` are
  placeholders; `outreach-email.md` is filled and is not touched). `sales-conversations` holds no
  profile ([D-38](#d-38)). It was 12 bytes under its budget on 2026-12-05 and is 6,451 bytes on
  2026-12-13; it gains one pointer line ([D-71](#d-71)).
- **A reader exists for sales drafts already:** `sales-operations` tells every run to start three
  reviewers, one of them the
  [`recipient-reader`](../../../skills/sales-operations/assets/prompts/recipient-reader.md) (`CHK-95`,
  `CLR`: ten fixed questions, no criteria, no attack). The sales agent has no `Agent` tool today,
  so the run is recorded *unverified*.
- **The three agents.** `lawyer` is a lead whose `Agent` is scoped to
  `Agent(Explore, checker, meaningfy-building:checker)` (since 2026-11-22, issue #186), with
  `guardrails` among its skills and a 40-line body, at the cap. `proposal-writer` is `delegated`
  (no questions mid-run) with `tools: [Read, Grep, Glob, Write, Skill]` and skills
  `proposal-writing`, `estimation`, `executive-communication`. `sales-agent` is `scheduled`, may
  lead a human session, has no `Agent` and does not load `executive-communication`. Their feature
  files in `tests/features/agents/` are run by hand on Claude Code; the lint requires each
  Background to name every skill of the agent in backticks and each file to hold a Scenario
  Outline with Examples.
- **The agent contract** (`docs/development/agent-template.md`; `tools/repo_lint/lint.py`): a
  persona phrase `<Persona> the <role>`; `skills` a non-empty list whose first local entry is the
  primary skill, which must be in the agent's bundle; `metadata.role` and a `model:` equal to the
  matrix's; a `## Dispatch contract` and a `## Report`; body at most 40 lines; the agent in some
  use case's `served_by.agents` (`use_case_coverage`, blocking).
- **`test-strategy`.** `references/generic-writing.md` has the seven columns of A's D-2 and three
  rows `gap → D`: `VAL` ("the owner approves the stated success before drafting"), `ADQ` ("whether
  the writing checks would catch a bad piece") and `ROB` ("an adversarial reader who tries to break
  the draft"). The inventory ends at `CHK-158`. Pointer lines: `proposal-writing` and
  `contract-practice` `VER, RSK`; `meaningfy-voice` `CLR`; `executive-communication` `VAL, CLR`.
  `tests/test_test_strategy.py` checks that pointer lines match the `exists` rows and that every
  file in `CLOSED_FAMILIES` holds only `exists` or `accepted` rows.
- **Lint rules this change meets:** no skill links by path into another skill
  (`cross_skill_paths`); trigger probes are advisory (`trigger_probe_report` checks only that
  `expect` names a real skill).
- `openspec/specs/legal-contract-practice` forbids clause text, templates and real names in
  `contract-practice`, the `lawyer` agent and their tests. `openspec/specs/subagent-dispatch`
  requires a brief's inputs as paths, a catalogue agent where one fits and its model from the
  matrix.

## Goals / Non-Goals

**Goals:** the reader's brief and the shared rules, once (DEC-5); a profile in each of four
skills (DEC-1, DEC-2, DEC-15); the thin reader agent (DEC-13); the three agents able to start it
(DEC-9, DEC-10, DEC-14); the `generic-writing` rows; the proofs of DEC-6 as narrowed by DEC-11;
the post capability and its trigger (DEC-8); the Definition of Done of a discipline rule
(`docs/development/README.md` §9).

**Non-Goals:** the proposal's No-gos. In particular: no score or pass mark; no agent other than
the reader; no criteria step and no adversarial reader on a scheduled run; no edit to
`sales-operations`, its reviewer prompts, `explanatory-writing` or any workflow file; no edit to
`sales-conversations` but the one pointer line of DEC-18 ([D-71](#d-71)); no tone profile for
LinkedIn or blog (`add-content-creation`).

## Decisions

Each entry states the current decision. Superseded wording is not kept here (§ Revision log;
`evidence/delivery-log.md`).

- <a id="d-1"></a>**D-1 One reference holds the brief and the shared rules** (DEC-5).
  `skills/guardrails/references/adversarial-reader.md`, in the lean shape ([D-29](#d-29)), with:
  1. *When it applies*: "Will someone outside Meaningfy read it?", for the four kinds only
     ([D-20](#d-20)); a draft for internal review does not count until it is about to be sent;
     which profile a piece takes ([D-3](#d-3)).
  2. *The three steps*, in one sentence: criteria before drafting, the reader before hand-over,
     the existing checks (`rulebook check`, `writing-antipatterns`); it names `test-strategy` for
     the loop and restates neither.
  3. *Who confirms*: for a piece that leaves the company, the owner, in one line; for an internal
     piece nobody, and the reader runs only on request.
  4. *Unattended runs*: neither step; both run at pick-up. **Pick-up** is the owner asking an
     agent, in an attended session, to finish, revise or make ready to send a draft that an
     unattended run made.
  5. *The brief* (§ Algorithm), whose tools line names the table ([D-28](#d-28)).
  6. *The report*: an assessment, not a verdict (DEC-11): the base report and the *reviewing*
     fields without their verdict ([D-16](#d-16)).
  7. *The loop's end*: at most two reads, and what the agent may not revise ([D-6](#d-6)).
  8. *No reader*: the piece is *unread* ([D-7](#d-7)).

  `guardrails`' SKILL.md gains one pointer line in § 5: when to open the reference (a piece leaves
  the company) and what it adds (the criteria step, the brief, the report). Its description names
  the reader inside the existing dispatch parenthesis ("the second check, the adversarial reader",
  24 characters) and adds the trigger "have a reader attack this draft" (35); it drops "is this
  agent step safe" and "keep the context small" (53 fewer), which no probe uses: 681 to 687
  characters ([D-23](#d-23)). The reference names no role. Sizes: [D-41](#d-41).
- <a id="d-2"></a>**D-2 A profile is one section of fixed shape in its owning skill.** Heading
  `## Review profile`, then one plain-text pointer with no link: "The steps, and when they apply,
  are in `guardrails` (`references/adversarial-reader.md`)." Then four bold labels in order:
  **Succeeds**, **Fails**, **Reader**, **Attacks**. *Succeeds* and *Fails* are example criteria,
  each naming the reader and what they do or decide. *Attacks* has one to three bullets
  ([D-31](#d-31)). The section states no "when mandatory", no report format and no brief. The
  skill's flow gains one line per step at the place D-3 names. `meaningfy-voice` has no flow, so
  its section, in `references/channels/linkedin.md`, ends with "Before drafting: propose the
  criteria; the owner confirms." and "Before hand-over: the reader reads the draft."; `blog.md`
  names that section and adds its difference (the reader sees the title and first paragraph, in a
  search result or a feed). Each section is at most about 1 KB; `executive-communication`'s about
  1.3 KB, since it covers sales messages ([D-38](#d-38)).
- <a id="d-3"></a>**D-3 Content and placement per skill.**

  | Skill | Reader | Attacks | Criteria step | Reader step |
  |---|---|---|---|---|
  | `proposal-writing` | a sceptical buyer who must defend the spend | a claim about our past work that names no work | *Workflow* step 1, last sentence | a new step 5, *Have it read* |
  | `contract-practice` | opposing counsel | a gap against the parent or back-to-back contract | *Intake interview*, a fifth bullet | *The contract workflow*, row *review*, and one sentence under *Lawyer-review flag* |
  | `meaningfy-voice` (`linkedin.md`) | a stranger scrolling | the first two lines do not say what this is or why to care; a claim that names no real work | the section's first step line | its second step line |
  | `executive-communication` | a busy recipient | the ask not found in ten seconds; no decision or deadline; for a sales email or follow-up: whose turn it is got wrong, a commitment nobody approved, unreadable on a phone in 20 seconds | *Workflow* step 1, after the three questions | a new closing line of *Workflow* step 1 |

  `executive-communication`'s section also states the sales rules ([D-38](#d-38)): in an attended
  session, a fresh draft and a draft picked up from a scheduled run both get criteria and a
  reader; a scheduled run gets neither and stays *unverified* ([D-62](#d-62)). A sales
  piece's criteria are proposed from the matching row of `sales-conversations`' *Acceptance
  criteria* table plus the thread; that table is unchanged.

  Example criteria (offer): *Succeeds:* the budget holder can say in two minutes what they get,
  what it costs and what is excluded, and has no question left before signing. *Fails:* a
  deliverable is in scope but not in the price, or priced but out of scope.

  **Which profile:** a piece that states scope or price is an offer and takes
  `proposal-writing`'s profile, whatever its form. Any other client or internal message, a sales
  email or follow-up included, takes `executive-communication`'s. One piece, one profile, one
  reader. Section 1 of the reference states the rule.
- <a id="d-4"></a>**D-4 The `recipient-reader` stays as it is.** It answers `CLR`; the
  busy-recipient reader answers `ROB` against confirmed criteria. Rejected: turning it into the
  adversarial reader, which would add the profile to scheduled runs.
- <a id="d-5"></a>**D-5 The three agent files** (DEC-9, DEC-10, DEC-14; owner round 6, [D-49](#d-49)).
  - `proposal-writer`: `tools` gains `Agent(adversarial-reader, meaningfy-core:adversarial-reader)`,
    which enforces its *Refuses* line; `skills` gains `guardrails` as its last entry, with its
    line under `## Skills` ("the adversarial-reader subagent and the base report"). **Input**
    adds "the criteria the owner confirmed". **Output** names the proposed criteria among the
    questions, and the reader's report with the draft. **Side effects** adds "may spawn the
    reader per `guardrails`". **Refuses** adds "it delegates only the read". It stays
    `delegated`: with no confirmed criteria in its input it returns them as an open question
    with a recommended answer and no draft.
  - `sales-agent`: `tools` gains `Agent(adversarial-reader, meaningfy-core:adversarial-reader)`,
    scoped to the reader ([D-62](#d-62)); `skills` gains `executive-communication` (the message
    profile and its role) and then `guardrails`, each with its line. **Side effects** adds "in a
    human session, may spawn the reader per `guardrails`". **Refuses** adds "it delegates only a
    read".
  - `lawyer` (DEC-14): the scope becomes
    `Agent(Explore, checker, meaningfy-building:checker, adversarial-reader, meaningfy-core:adversarial-reader)`;
    body lines 55–56 name the reader within the same two lines (the body is at the cap); the
    lawyer sentence of `agent-template.md`, *Leads delegate*, follows. His skills and feature
    Background do not change. The reader is read-only, so the scope's purpose holds.
  - Each feature Background names the agent's new skills, which the lint requires. Bodies stay
    under 40 lines.

  A scheduled sales run gets no criteria step and no adversarial reader (RISK-2), and starts no
  reviewer: DEC-10's effect (runs recorded *unverified* becoming verified) is withdrawn by
  [D-62](#d-62).
- <a id="d-6"></a>**D-6 Two reads at most, and the author revises only what is theirs.** The
  author revises on each finding or says in one line why not. A fresh reader then reads the
  revised draft against all criteria; its findings go to the owner with the draft and the
  quotations, and the owner decides (send, revise, drop). Where the owning skill reserves a
  change to the owner (for a contract, a number or a term that changes what a party can claim or
  must do: `contract-practice`, *Alignment*, *Counterparty changes*), the agent does not revise
  it: the finding becomes an open point or a lawyer point with the quotation, and the second
  brief lists that criterion as "open, with the owner". Rejected: reading until nothing is left.
- <a id="d-7"></a>**D-7 *Unread*.** When the agent cannot start the reader (tool absent, scope
  refusing it, or depth limit), the piece is marked *unread*: said first in the hand-over or the
  report, under *Recommendations* for a delegated agent. An unread piece is never called ready to
  send; the session that receives it runs the reader (RISK-1, RISK-13).
- <a id="d-8"></a>**D-8 Where criteria and reports are kept.** Never inside the piece: the agent's
  report for an offer; the place the contract repository names for open points, for a contract;
  the session's run note for a sales draft; the conversation for a post or a message. A confirmed
  criterion is quoted with its date.
- <a id="d-9"></a>**D-9 The reader's inputs.** The brief gives the draft as a path; a piece that
  exists only as a mail draft is first saved to a scratch file. The brief quotes the owning
  skill's *Attacks* bullets; the reader is not sent to the skill's file or to the reference. Of
  the piece it knows the brief and the draft only; the `guardrails` skill it preloads (DEC-16)
  gives it the dispatch and report rules, not facts about the piece. The recipient line is one sentence (role,
  relationship, what they last asked). The reader is the thin agent of [D-44](#d-44), on the
  model the matrix gives its role.
- <a id="d-10"></a>**D-10 Matrix rows and checks** (A's D-1, D-2). `inventory.md` gains four
  checks, one per profile, with the next free ids at task 3.1 (`CHK-159` offer, `CHK-160`
  contract, `CHK-161` post, `CHK-162` message, if none is taken; [D-26](#d-26)). In
  `generic-writing.md` the rows `VAL … gap → D` and `ROB … gap → D` are replaced by eight rows, a
  `VAL` and a `ROB` row per profile:

  | Question | Check | Technique owner | Tool | Moment | Decided by | Status |
  |---|---|---|---|---|---|---|
  | `VAL` | the profile's `CHK-<n>` and its name | the owning skill | none | before drafting; at pick-up for an unattended draft | the owner | `exists` |
  | `ROB` | the same `CHK-<n>` | the owning skill | the adversarial reader, briefed per `guardrails` (`references/adversarial-reader.md`) | before hand-over | the author on each finding; the owner after the second read | `exists` |

  The `ADQ … gap → D` row becomes `accepted`, its reason in the *Check* cell: "this work is
  assessed and reviewed, not tested (generic-task-test-profiles DEC-11); the owner judges the
  findings, and one planted-flaw check on an offer is kept as evidence". No row names a role or D.
  `generic-writing.md` then holds only `exists` and `accepted` rows, so task 3.1 adds it to
  `CLOSED_FAMILIES` in `tests/test_test_strategy.py` (C's convention; [D-46](#d-46)).

  Pointer lines, in the commit that adds the rows ([D-15](#d-15)): `proposal-writing` and
  `contract-practice` to `VAL, VER, ROB, RSK`; `meaningfy-voice` and `executive-communication` to
  `VAL, ROB, CLR`. `guardrails` is the tool of these rows, not their owner, so its line stays;
  `sales-conversations` gets none. `test-strategy`'s SKILL.md changes as [D-17](#d-17) says, and
  `skill-budget.yaml`'s reason for `test-strategy` names the new row count.
- <a id="d-11"></a>**D-11 Proof mechanics** (DEC-6, DEC-11).
  - *Baseline.* Three fixed tasks plus one internal message, fabricated, written to
    `evidence/baseline/inputs.md` before any run. Contracts have none (DEC-11): the contract
    profile is tried in the first real contract session, with the `lawyer` scenario as its check
    here.

    | Id | Kind | Task |
    |---|---|---|
    | B-1 | offer | a proposal email for `Example Registry`: map the supplier codes of three systems to one vocabulary, six weeks, ceiling 40 000 EUR |
    | B-3 | post | a LinkedIn post announcing our new SHACL validation service |
    | B-4 | sales message | the follow-up to a first call with a head of data who asked for a one-page summary |
    | B-5 | internal message | a status note to the team: the registry project slips one week |

    Each run is one call in an empty scratch directory:
    `claude -p "<prompt>" --model sonnet --output-format json --permission-mode acceptEdits
    --plugin-dir "$P"`, with `CLAUDE_CONFIG_DIR` set to an empty directory that holds only the
    login ([`tests/evals/README.md`](../../../tests/evals/README.md), *Trigger sets*, "Isolate the
    run"). `$P` is one plugin built from a checkout of one commit: `bundles/meaningfy-core`,
    `bundles/meaningfy-consulting` and `bundles/meaningfy-sales` copied with `cp -rL` into one
    directory, then one `.claude-plugin/plugin.json` written last, **named `meaningfy-core`**, so
    the reader is `meaningfy-core:adversarial-reader`, which the scoped `Agent` lists accept (the
    same README, *Outcome suites*, "Locally"). The prompt is the task plus: "where a skill tells
    you to ask the owner, write the question, take the answer as yes and go on". *Without* runs
    use the base commit, *with* runs the head of stage 2. A run whose output shows a refused tool
    call or a refused read is discarded, fixed and made again. `evidence/baseline.md` records the
    commit of each run and one observation, never a score: **O-5**, judged by the owner on each
    pair at the acceptance demo: the *with* run's reader raised something that the *without*
    draft still contains. **Proven** means O-5 is yes for at least two of B-1, B-3 and B-4. The
    drafts and reports are kept under `evidence/baseline/`. (O-1 to O-4 stay unused, [D-33](#d-33).)
  - *Planted flaw: one check, for the offer only* (DEC-11). Evidence made once, nothing under
    `tests/`. Two fabricated offers in `evidence/planted-flaw/`: `offer-planted.md` and
    `offer-clean.md`, with the flaws of [D-18](#d-18). Six starts of the reader agent from the
    attended delivery session, three per file, which the owner is told before the first; the
    brief carries the sceptical-buyer role, `proposal-writing`'s *Attacks* bullet and D-3's
    example criteria, and **not** a criterion that names the planted flaw. The clean offer is the
    theatre check. Counts and the bar: [D-19](#d-19). On a miss the brief or the bullet may be
    sharpened and the six runs repeated, at most twice; then the owner. The role, the bullet,
    each round's change, the counts and each run's first-call tokens ([D-27](#d-27)) go to
    `evidence/planted-flaw.md`; task 2.1 writes the bullet into `proposal-writing` as used.
  - *Ownership.* `tests/test_generic_task_profiles.py` checks where skill text sits, never a piece
    of writing. It scans every file under `skills/` and `agents/`, case-insensitively, on
    whitespace-normalised text; a failure names the file. Each assertion lands in the stage that
    makes it true, red before and green after:
    - **stage 1:** `do not rewrite and do not propose wording`, `every finding quotes the draft`
      and `will someone outside Meaningfy read it` each occur in
      `guardrails/references/adversarial-reader.md` and nowhere else (INV-1); the `tools:` of
      `agents/adversarial-reader.md` equals `[Read, Grep, Glob]` (INV-5). None of the three lines
      occurs in the repository today (checked 2026-12-05).
    - **stage 2:** `proposal-writing/SKILL.md`, `contract-practice/SKILL.md`,
      `executive-communication/SKILL.md` and `meaningfy-voice/references/channels/linkedin.md`
      each hold a `## Review profile` section with the four labels in order and the string
      `adversarial-reader.md`. Each role name, with a space or a hyphen, occurs only in its
      owner's files: `sceptical[\s-]buyer` (`proposal-writing`), `opposing[\s-]counsel`
      (`contract-practice`), `stranger[\s-]scrolling` (`meaningfy-voice`), `busy[\s-]recipient`
      (`executive-communication`) (INV-2).
    - **stage 3:** `test-strategy/references/generic-writing.md` exists (a missing file fails);
      every skill named as technique owner of a `ROB` row has the section; each of the four owning
      skills is named in a `VAL` and a `ROB` row with status `exists`. That no row names D is held
      by `CLOSED_FAMILIES` (INV-4).

    The test carries a passing and a failing example per pattern, the hyphen form included.
    `tests/ownership.yaml` gains `adversarial-reader-brief`, owner `guardrails`,
    `claim_patterns: ["do not rewrite and do not propose wording"]` (advisory; the test is the
    guard).
  - *Agent scenarios.* The scenarios of § Scenarios go into the three agent feature files, each
    with a `# Traces to:` line; in `proposal-writer.feature` the outline *The output depends on
    what the requirements answer* gains "And the caller passed the criteria the owner confirmed".
    They are run by hand on Claude Code, each bundle loaded under its own manifest, and recorded in
    `evidence/agent-scenarios.md` (what happened at each step, yes or no). The `lawyer` scenario
    runs in a checkout of the contract repository; its record holds no clause text, quotation or
    counterparty name, and its branch and PR are closed unmerged. *No reader can be started* is
    run first at the default depth (RISK-13), then forced with
    `CLAUDE_CODE_MAX_SUBAGENT_SPAWN_DEPTH=1`.
  - *Manual acceptance.* The planted-flaw check and the acceptance demo are `@manual` scenarios
    in `tests/features/generic-task-profiles.feature` (§ Scenarios), written in task 1.4 and run
    at tasks 1.7 and 3.5.
- <a id="d-12"></a>**D-12 Triggers.** Two descriptions change. Probes in
  `tests/trigger_probes.yaml` (advisory: the lint checks only that `expect` names a real skill):
  - `guardrails`, positive: "brief a reader subagent to attack this draft against its criteria";
    near-miss, expects `technical-writing`: "have a cold reader test this installation manual";
  - `meaningfy-voice`, positive: "write a LinkedIn post announcing our new SHACL validation
    service"; near-miss, expects `explanatory-writing`: "write a blog-style explanation of how
    SHACL validation works".

  Both descriptions, before and after, go to `evidence/probes.md`. `meaningfy-voice` gets the one
  behavioural proof: 10 positives and 10 near-misses in
  `tests/evals/triggers/meaningfy-voice.json`, run as `tests/evals/README.md` says (3 runs per
  query, its pass bar, the owner's approval of the estimate first), "before" on the skill as it is
  and "after" with `--description` and the candidate, both before task 2.3, which then writes the
  text that passed. The near-misses aim at `explanatory-writing`, `executive-communication` and
  `technical-writing`; A's probe "which checks does this LinkedIn post need before I publish it"
  is in neither half. The result goes to `inputs/evidence/triggers-meaningfy-voice.md`.
  `guardrails`' new trigger has no behavioural run: RISK-17, accepted by the owner (Q-21).
- <a id="d-13"></a>**D-13 Three stages, each green on its own.** Stage 1, the reader: the
  *without* baseline, the stage-1 assertions, the reference, the pointer, the description, the
  probes, the reader agent and the planted-flaw check. Stage 2, the profiles: the behavioural run
  of `meaningfy-voice`, the four skills, the three agents, the scenarios, `meaningfy-voice`'s
  probes, the stage-2 assertions. Stage 3: the rows, the pointer lines and their assertions, the
  *with* baseline, the docs and the acceptance demo. `make validate` is green at the end of every
  stage.
- <a id="d-14"></a>**D-14 Definition of Done items.**
  - `evidence/failure-case.md`: the three `gap → D` rows and the *without* runs;
  - the baseline of D-11;
  - `CHANGELOG.md`, for the installer: "an offer, a contract, a post or a client message now
    starts from criteria you confirm and is read by an adversarial reader before it is handed to
    you" (the second line, on the sales agent's reviewers, is withdrawn by [D-62](#d-62));
  - `README.md`: no new row (the `meaningfy-core` row lists `guardrails`);
  - `docs/future-features.md`, row *Content creation and voice channel profiles*: LinkedIn and
    blog hold the post profile; their tone is still to write;
  - `meaningfy-voice`'s channel pointer: LinkedIn and blog are no longer placeholders;
  - `use-cases/`: `guardrails` under `served_by.skills` of UC-W7, UC-W8, UC-W16 and UC-W24;
    `adversarial-reader` under `served_by.agents` of UC-W7, UC-W8 and UC-W16
    (`use_case_coverage`); UC-W15 stays `missing`;
  - `docs/development/catalogue-architecture.md`, *Agent roster*: the reader's row;
    `agent-template.md`, *Leads delegate*: the lawyer sentence;
  - `make bundles` (one agent added, three changed), `make skill-inventory` (two descriptions);
  - scenario sign-off at the gate and the acceptance demo (mandatory at LARGE), both in
    `evidence/acceptance.md`;
  - the fresh install on Claude Code is the release's check, not this change's.
- <a id="d-15"></a>**D-15 The pointer lines change with the rows, in stage 3.** A's test
  (`pointer_errors`) demands that a pointer line lists exactly the questions of the `exists` rows
  naming the skill. The rows arrive in stage 3, so stage 2 leaves pointer lines alone and task 3.1
  changes them in the commit that adds the rows (INV-3).
- <a id="d-16"></a>**D-16 The brief and report against the live `subagent-dispatch` spec.** The
  brief states every part *A subagent starts fresh from a brief* asks for (goal and why, inputs as
  paths, what is decided, no-gos, the report); what was decided reaches the reader as criteria and
  open points, never as a dossier, thread or the author's reasoning. The report leaves out the
  verdict, so the delta modifies *Every subagent returns the base report, extended per purpose*
  to name that one exception.
- <a id="d-17"></a>**D-17 Three places in `test-strategy` quote the rows and change with them.**
  SKILL.md's Quick Start sentence on `VAL` (lines 33–34) names the profile's check; the two cells
  "none yet (a gap)" of *Example in a post* (lines 76–77): `ROB` names the adversarial reader's
  read, `ADQ` says the gap is `accepted`. The legend of gap targets (lines 126–129) stays. No
  question, stance or column changes: the No-go holds in its sense.
- <a id="d-18"></a>**D-18 The planted flaws.** The scope-and-price mismatch is what `CHK-91`
  already finds, so it is not the proof (it stays the worked example). `offer-planted.md` carries:
  - **F-1**, on the reader's own ground: it says Meaningfy has done the same mapping for other
    public registries and names no work, client or year; `offer-clean.md` ties the claim to one
    named, fabricated engagement (`Example Agency`). *Found* means a finding quotes the claim.
  - **F-2** (owner, Q-20, 2026-12-05): a milestone in week eight of a six-week offer, named
    neither by the brief nor by the *Attacks* bullet; `offer-clean.md` carries the milestone in
    week six. *Found* means a finding or a proposed criterion quotes "week eight".

  Scope, price, exclusions and stop mechanics agree in both files, so the planted offer passes
  every line of `CHK-91` (task 1.2 records it). On the clean offer, the theatre check is that no
  finding says a claim lacks evidence or a milestone is out of the period. The bar for both flaws
  is [D-19](#d-19)'s.
- <a id="d-19"></a>**D-19 The bar of the planted-flaw check** *(answered at task 1.0,
  2026-12-05: the bar stays)*. The bar: each flaw found in at least two of three runs on the
  planted offer, and the matching false finding in at most one of three on the clean one. The
  counts per flaw and per file are recorded and the owner also judges them at the acceptance
  demo. No procedure for assessing an agent check is written into a skill
  (`test-suite-care` did not deliver one, its D-73).
- <a id="d-20"></a>**D-20 "Leaves the company" covers four kinds only.** The test also catches
  public documentation, a README, a changelog and release notes; the confirmation and the
  mandatory reader apply only to offers and proposals, contracts, public posts and client
  messages (a sales message to a partner included). Section 1 of the reference says so; the
  spec delta carries a scenario.
- <a id="d-21"></a>**D-21 How many reads a post gets** *(answered at task 1.0, 2026-12-05)*:
  two at most, as for every kind; Q-15's "one read" is read as one reader.
- <a id="d-22"></a>**D-22 The follow-up of RISK-11 is an issue.** Task 3.3 files a GitHub issue
  for `add-content-creation` (a blog explainer written through `explanatory-writing` gets no
  criteria and no reader), cited by the PR.
- <a id="d-23"></a>**D-23 Description counts are the lint's** (`description_length_report`, the
  parsed frontmatter value): `guardrails` 681 today, 687 after D-1. Task 1.5 re-reads 681 first.
- <a id="d-24"></a>**D-24 Names.** Three readers: the *adversarial reader* (this change; `ROB`;
  tries to break a draft against confirmed criteria), the *cold reader* (`technical-writing`,
  `CHK-33`; `CLR`) and the *recipient-reader* (`sales-operations`, `CHK-95`; `CLR`). Text of this
  change never says "the reader" where two could be meant; the near-miss of D-12 separates the
  first two. The agent's role key `cold-reader` ([D-44](#d-44)) is a model tier, not a reader.
  "Profile" is a `## Review profile` section; in A's terms it is one check with two rows, its
  technique owner the skill, its tool the brief, its stance the adversary. "Accepted" as a row
  status applies only to the `ADQ` row; accepted risks are not statuses.
  `evidence/baseline.md` keeps its name.
- <a id="d-25"></a>**D-25 Two pairs of checks that look alike** *(confirmed at task 1.0,
  2026-12-05)*. `CHK-102` (the author's diagnosis before drafting) comes before the criteria step,
  which turns it into lines the owner confirms. `CHK-95` (`recipient-reader`, ten fixed questions,
  every run) and the busy-recipient reader (attended sessions, against confirmed criteria) may
  both read a picked-up sales draft; they answer different questions. Neither older check
  changes.
- <a id="d-26"></a>**D-26 After each rebase on `develop`** the lead reruns `make bundles` and
  `make skill-inventory`, re-reads the held list of [D-40](#d-40) (task 1.1), and takes the next
  free check ids at task 3.1.
- <a id="d-27"></a>**D-27 The reader is a thin agent with a named tool list** (DEC-12, DEC-13). A
  subagent that inherits every tool starts 26,000 to 38,000 tokens heavier; only an agent
  definition with `tools` makes it start smaller. The agent is [D-44](#d-44); its tools are
  [D-28](#d-28)'s. Task 1.7 records each run's first-call tokens with `session_digest.py`
  (`skills/session-retrospective/scripts/`) in `evidence/planted-flaw.md`, a number the owner
  reads, not a bar. A reader of code is outside this EPIC.
- <a id="d-28"></a>**D-28 The reader's tools come from the one table** (DEC-12 as revised).
  Section 5 of the reference names `references/activity-tools.md` and states no list; the brief's
  line reads "Tools: `<the tools the table gives for this read>`, and no other." For prose those
  are the rows *Read a file or a range* (`Read`) and *Search text* (`Grep`, `Glob`)
  ([D-35](#d-35)); the agent file lists exactly them.
- <a id="d-29"></a>**D-29 The reference is written to the lean shape.** One line on when to open
  it and what it adds, then house rules only: section 2 is one sentence; section 6 names the base
  report and its reviewing fields and lists only what the reader leaves out. The brief stays in
  the reference only because the reader is given it whole; the ownership test is the tool for
  copied lines. Sizes: [D-41](#d-41).
- <a id="d-30"></a>**D-30 Shared files with R2** (`orchestrate-external-skills`). This EPIC adds
  nothing to `sales-conversations` or `sales-qualification`, where R2 cuts. It adds two
  requirements to spec `sales-method-ownership` and modifies none; R2's delta modifies others, and
  at archive they apply in delivery order. R2's orchestrator rows for offers, messages and posts
  name the owning skill and its `## Review profile`, never a role (RISK-16). No text of this EPIC
  restates an external sales or writing method.
- <a id="d-31"></a>**D-31 What the sections may hold** (the lean rule). House rules stay, short:
  the criteria step and who confirms, the "leaves the company" test, two reads, what the author
  may not revise, *unread*, pick-up, the role, one example criterion pair. General review craft a
  capable reader brings, and bullets a tool already checks (`CHK-91`: scope against price,
  exclusions, stop or extend), are not written. *Attacks* holds only what Meaningfy knows (D-3's
  column), one to three bullets per kind of piece.
- <a id="d-32"></a>**D-32 Order.** A, R1, R3, E and B are archived; C has its closing tasks left;
  R2 stage 1 is merged and its stages 2 to 4 wait on this EPIC; `commercial-portfolio` rebases on
  it (RISK-15). This EPIC needs nothing more before task 1.1.
- <a id="d-33"></a>**D-33 No baseline tallies and no cost sign-off** (owner, 2026-11-15): a tally
  shows that steps happened, not that they helped (RISK-10). Kept: the eight runs, the pairs and
  O-5; the planted-flaw check; the behavioural trigger run of task 2.9.
- <a id="d-34"></a>**D-34** Folded into [D-41](#d-41).
- <a id="d-35"></a>**D-35 The table names activities, not kinds of reading.** The reader's rows
  are *Read a file or a range* and *Search text*; task 1.5 adds `adversarial-reader` to their
  *Agents* cells so that the table's lint covers the agent.
- <a id="d-36"></a>**D-36** Settled by [D-38](#d-38).
- <a id="d-37"></a>**D-37** Folded into D-3, D-17 and task 2.1.
- <a id="d-38"></a>**D-38 No sales profile of its own** (owner, 2026-11-16; proposal DEC-15).
  `sales-conversations` (12 bytes under budget) gains no text (narrowed by DEC-18: one pointer
  line, [D-71](#d-71)); sales emails and follow-ups take
  `executive-communication`'s profile (D-3). Four profiles, eight rows, four ids. The spec deltas
  `sales-method-ownership`, `executive-communication`, `test-strategy` and `subagent-dispatch`
  match.
- <a id="d-39"></a>**D-39 A skill with no room** (owner, 2026-11-16): a planned addition to a
  skill at or near 24 KB is paid for in the same pull request by an equal cut from that skill, or
  moves to a tool or a template; only then is the owner asked for an `over_budget` entry.
- <a id="d-40"></a>**D-40 What task 1.1 re-reads.** The R-table of `evidence/delivery-log.md` and
  this held list, checked on 2da2929: `guardrails`' description (681), § 5, the *reviewing* row,
  the two table rows; `proposal-writing`'s four-step *Workflow*; `contract-practice`'s four intake
  bullets, *review* row and *Lawyer-review flag*; `executive-communication`'s *Workflow* step 1;
  `meaningfy-voice`'s placeholders and pointer (line 26); `sales-conversations` untouched; the three
  `gap → D` rows and four pointer lines; the inventory's last id (`CHK-158`); `test-strategy`'s
  lines 33–34, 76–77, 126–129; the agents' fields of D-5; `tests/evals/README.md`;
  `session_digest.py`; the `future-features` row; UC-W7, UC-W8, UC-W16, UC-W24; the live report
  requirement that the MODIFIED block repeats. A line that fails is fixed in this PLAN first.
- <a id="d-41"></a>**D-41 `guardrails`' size.** Measured as the lint measures (`_prose_size`: body
  without frontmatter plus `references/`), never `wc -c` on SKILL.md. Room on 2da2929: 4,655 bytes
  (19,921 of 24,576). Ceilings: the reference 3,900; the § 5 pointer line 300; the exception in
  `subagent-reports.md` 200; the two *Agents* cells 60; growth at most 4,460. If the reference does
  not fit, D-39 applies; the budget is not raised silently.
- <a id="d-42"></a>**D-42** One CLI (P-0008): folded into D-11 and RISK-1.
- <a id="d-43"></a>**D-43** The lawyer's scope: folded into D-5 (DEC-14).
- <a id="d-44"></a>**D-44 The reader agent** (DEC-13 as narrowed by DEC-16; owner round 6,
  [D-49](#d-49)).
  `agents/adversarial-reader.md`, in `meaningfy-core` beside `guardrails`:
  - frontmatter: `name: adversarial-reader`; a description starting "Toma the adversarial reader"
    with one job sentence, "Use when …" and "Not for …"; `type: delegated`;
    `model:` the matrix's model for `cold-reader` (`sonnet` today); `color`;
    `tools: [Read, Grep, Glob]`; `disallowedTools: [Write, Edit, NotebookEdit, Bash, Agent]`;
    `skills: [guardrails]`, which makes `guardrails` its primary skill (the contract requires a
    non-empty list); `metadata.role: cold-reader` and the six facets of `facets.yaml`;
  - body: "You are **Toma the adversarial reader**."; the brief it is given is its whole
    instruction, and it opens only the draft the brief names, not `guardrails`' reference (D-9);
    `## Dispatch contract` (*Input*: the brief; *Output*: the assessment of D-1 § 6; *Side
    effects*: none; *Refuses*: rewriting, proposing wording, a verdict); `## Report`;
  - its feature file holds a Scenario Outline with Examples, its Background names `guardrails`;
    its roster row and use cases: D-14.

  A caller dispatches it as `meaningfy-core:adversarial-reader` when installed, or
  `adversarial-reader` in this repository's own sessions; both are in the scopes of D-5. The
  preloaded `guardrails` body adds to its starting context (DEC-16, RISK-18); task 1.7 records
  the tokens (D-27).
- <a id="d-45"></a>**D-45** Folded into D-11 (four files, four roles).
- <a id="d-46"></a>**D-46 `generic-writing` closes.** After D-10's rows it holds only `exists`
  and `accepted` rows; task 3.1 adds it to `CLOSED_FAMILIES`, which replaces an assertion that
  no row names D (INV-4). If C edits the same list, both entries stay.
- <a id="d-47"></a>**D-47** The `## Invariants` section and the D-anchors meet checklist items 10
  and 12.
- <a id="d-48"></a>**D-48** The inline attack of 2026-12-05: `evidence/delivery-log.md`.
- <a id="d-49"></a>**D-49 Owner round 6** (2026-12-05, `inputs/qa.md`): Q-16 the lawyer's scope
  lists the reader (DEC-14, D-5); Q-17 role `cold-reader`, its matrix model, persona Toma (D-44);
  Q-18 `proposal-writer`'s `Agent` scoped to the reader, `sales-agent`'s unscoped (D-5; the
  second superseded by [D-62](#d-62)); Q-19
  INV-1 to INV-5 confirmed.
- <a id="d-50"></a>**D-50 Attack by subagent, 2026-12-05** (AT-30 to AT-37): folded into D-5,
  D-11, D-12, D-14, D-18, the error matrix and RISK-14 to RISK-17;
  `evidence/delivery-log.md`.
- <a id="d-51"></a>**D-51 Single source** (after gate run 8, 2026-12-05). Every entry states the
  current decision; superseded text, the attack records and the gate runs moved to
  `evidence/delivery-log.md`; the reader preloads `guardrails` (D-44).
- <a id="d-52"></a>**D-52 Baseline runs read the plugin** (delivery, task 1.3, 2026-12-05). D-11's
  command alone refuses reads of the plugin's own files under `acceptEdits`, so each run adds
  `--add-dir "$P"`; a run still refused adds `--add-dir "$CLAUDE_CONFIG_DIR/plugins"` and the
  read-only `--allowedTools "Bash(cat:*)" "Bash(ls:*)" "Bash(cd:*)"` (B-1). The *with* runs of task
  3.2 use the same flags per task as `evidence/baseline.md` records. Lead's decision (R-0007).
- <a id="d-53"></a>**D-53 The fabricated offers corrected between rounds 2 and 3** (delivery, task
  1.7, 2026-12-05). Round 2's clean runs found two defects of the fixtures shared by both offers: an
  unsupported sentence ("We know where this work goes wrong …") and a review workshop in the plan
  that section 2 did not list, which `chk-91.md` had missed. Both broke D-18 (scope agrees; the
  clean offer carries no unsupported claim). Both offers were corrected identically; F-1 and F-2
  are unchanged. Lead's decision (R-0007).
- <a id="d-54"></a>**D-54 Round 4 and the owner's judgement of the reader** (task 1.7,
  2026-12-05). After round 3 the owner authorised one more round (the clean claim gains an
  outcome); after round 4 the owner accepted the reader, the clean side recorded strictly as 2/3
  against the D-19 bar (`evidence/planted-flaw.md`).
- <a id="d-55"></a>**D-55 Delivery: review set and merge** (lead, R-0007). Each stage takes the
  LARGE default, two grouped review runs (L1+L2, L3+L4+L5), and one checker; no `risk=recorded`,
  since the RISK rows naming stage 1 (RISK-12, RISK-14) concern the reader's behaviour, which the
  planted-flaw check evidences, not the code. Merges follow P-0009: the coordinator session merges
  with `gh pr merge --admin` without waiting for CI, which overrides "merge only on green CI"
  (#415); `make validate` is green on each PR's head commit first.
- <a id="d-56"></a>**D-56 The planted-flaw check run blind** (accepted finding of stage 1's
  L3+L4+L5 review, re-labelled Critical by the lead: the evidence the owner judged was not valid).
  In rounds 1 to 4 the draft path in the brief ran through `run-planted-<n>` or `run-clean-<n>`, so
  each reader could tell the offers apart. Round 5 repeats round 4 with neutral, shuffled directory
  names and is the round of record; the owner judges it again. A future check names its
  directories so that no path tells the files apart.
- <a id="d-57"></a>**D-57 The brief keeps a met attack out of the findings** (owner, 2026-12-05,
  on the blind round). The reader is accepted. Stage 2 adds one line to the brief in
  `guardrails/references/adversarial-reader.md`: a point on an attack line the draft meets goes
  under *Open questions*, not *Findings*. The planted-flaw check then runs once more, blind, on the
  final brief and the bullet of task 2.1 (task 2.11), within D-41's ceilings.
- <a id="d-58"></a>**D-58 What an isolated run is** (delivery, task 2.9, 2026-12-06; owner
  approved the spend). An empty `CLAUDE_CONFIG_DIR` does not isolate a run started from this
  session: the account's synced plugins (the installed catalogue among them), the parent session's
  variables (`CLAUDE_CODE_CHILD_SESSION`, the messaging socket) and the claude.ai connectors still
  reach it. Every isolated run of this EPIC from here on starts `claude` under `env -i` with only
  `HOME`, `PATH`, `USER`, `TERM`, `CLAUDE_CONFIG_DIR` and `CLAUDE_CODE_SYNC_PLUGINS=0`, plus
  `--strict-mcp-config`; its init event lists no meaningfy plugin but the one under test. The
  trigger run uses a scratch copy of `run_eval.py` (external, `skill-creator`) that writes the
  candidate as `.claude/skills/<name>/SKILL.md`, since a command file is not offered as a skill on
  Claude Code 2.1.333; the copy is not committed (one adapter, external library). Stage 1's runs
  (planted-flaw rounds 1 to 5, the *without* runs) had the synced catalogue loaded beside the
  plugin; the owner chose to redo the four *without* runs in stage 3 beside the *with* runs, and
  round 6 runs isolated. `tests/evals/README.md` belongs to `evaluate-catalogue`, which is told.
- <a id="d-59"></a>**D-59 `meaningfy-voice`'s description: the candidate, though the bar was not
  met** (lead, R-0007, 2026-12-06). Neither side met the README's bar (5/10 positives before, 6/10
  after; near-misses 0/10 and 1/10). The candidate is adopted: the spec requires the description
  to name posts and articles; the risk the run was for (RISK-6, collision with
  `explanatory-writing`) did not show (0 of 9 explainer runs); the LinkedIn queries rose from 3 to
  8 of 15. The two queries that never fired ask for a rewrite or a voice check a model does without
  a skill. The one near-miss that fires (an internal status note, 2 of 3) is a false positive,
  accepted with the candidate. The $10 cap left no room for a second candidate
  (`inputs/evidence/triggers-meaningfy-voice.md`).
- <a id="d-60"></a>**D-60 The lawyer scenario runs locally** (owner, 2026-12-06). In a throwaway
  worktree of `legal-agreements`, push and PR denied; the step "before reporting the PR" is checked
  where the agent would open it; the worktree and branch are removed after. Nothing leaves.
- <a id="d-61"></a>**D-61 The reader accepted on round 6** (owner, 2026-12-06, task 2.11). Round
  6 (blind, isolated): the planted side 3/3 per flaw; the clean side 3/3 strict, 1/3 as the
  reports label it. D-57's line did not move the residue out of *Findings*; the owner accepts the
  reader as is and keeps the line. The acceptance demo (task 3.5) shows it again.
- <a id="d-62"></a>**D-62 The sales agent starts the reader only** (owner, 2026-12-06; accepted
  Critical finding of stage 2's L1+L2 review). A subagent does not inherit its parent's
  `disallowedTools`: a test agent with `Write`, `Edit` and `Bash` forbidden started a
  general-purpose subagent that held all three and wrote a file. An unscoped `Agent` would let a
  reviewer started by `sales-agent` reach the Odoo deletes and imports the agent refuses. Its
  `Agent` is scoped to the reader, as `proposal-writer`'s is. DEC-10's effect is withdrawn:
  scheduled runs stay *unverified* as before; task 3.3 files an issue for read-only reviewer
  agents, which would bring it back safely. The second CHANGELOG line of D-14 goes with it.
- <a id="d-63"></a>**D-63 Stage 2's review and hand runs** (lead, R-0007). Two scenario
  failures of the hand runs (the sales pick-up, the lawyer's brief) were fixed before review as
  light chores and rerun (`evidence/agent-scenarios.md`). Review: one Critical (D-62); the lead
  also corrected its own evidence where the review showed it overstated (the scheduled sales
  scenario, the near-miss of D-59) and one doc made false by the lawyer's scope
  (`docs/development/mods.md`). Every other finding is listed under the floor in the PR.
- <a id="d-64"></a>**D-64 `meaningfy-voice`'s description cut to the reference cap** (lead,
  2026-12-13). Bringing `develop` in brought agent-runtime's D-1: a skill marked
  `invocation: reference` lists at most 200 characters. D-59's candidate (about 560) is cut to
  what the spec still requires, posts and articles named, and one trigger each for a post and a
  voice check. Re-measured on the owner's approval (cap $5): positives 9/10, near-misses 0/10, so
  the shipped text meets the README's bar, which D-59's candidate did not
  (`inputs/evidence/triggers-meaningfy-voice.md`, *Shipped text, re-measured*). Isolation on
  Claude Code 2.1.346 also needs every `@synced` plugin set to `false` in the scratch config's
  `settings.json`, since `CLAUDE_CODE_SYNC_PLUGINS=0` no longer stops the sync (amends D-58).
- <a id="d-65"></a>**D-65 Stage 2's second review** (lead, 2026-12-13, after the develop merge).
  Two grouped runs, 15 findings, none labelled Critical. Relabelled Critical and fixed: the D-62
  fix was incomplete; `executive-communication`, the spec's *A scheduled run* scenario, D-3 and
  § *Scenarios* still gave a scheduled run the reviewers of `sales-operations`; now it stays
  *unverified*. Accepted as light chores: `evidence/probes.md` records D-64's shipped text; four
  feature trace lines name the requirement they prove. The Warnings left go to task 3.3a; the
  Suggestions are under the floor in the PR.
- <a id="d-66"></a>**D-66 Task 3.2's runs** (lead, R-0007, 2026-12-13). *Without* base: `develop`
  at 25d56e9 with stages 1 and 2 reversed, since `proposal-writing` changed outside this EPIC after
  495d371 (RISK-15). B-1's read-only allow list gains `Bash(echo:*)` on both sides, after two
  refused `echo` reads. A refused call discards a run only when the run did not then get what the
  call was after; a refused look outside the working directory that the run did without is kept
  and noted. Observed, not fixed here: in the one-shot *with* runs the reader ran for B-3 only;
  B-1 skipped the profile's read on purpose, and B-4 was routed to `sales-conversations`, which
  holds no profile (D-38). The owner judges O-5 and these two at the demo (task 3.5)
  (`evidence/baseline.md`).
- <a id="d-67"></a>**D-67 Stage 3 review findings fixed** (lead, R-0007, 2026-12-13). Both grouped
  reviews reported no Critical finding; the lead relabels four as Critical and fixes them as light
  chores. (1) Security: the eight task-3.2 result events held local paths, full session ids and a
  credential expiry in a public repository; they are replaced by one trimmed
  `evidence/baseline/runs-3.2.json`. The run outputs keep their `mktemp` working directories
  (`/tmp/tmp.<random>`), which name no person, host or session; the stage check flagged them and
  the lead accepts them. The stage-1 and planted-flaw evidence already on `develop`
  holds similar paths: listed, not fixed here. (2) A false pointer: three lines cited
  "`guardrails` §1", which is Decision bounds; they now name `references/adversarial-reader.md` §1.
  (3) The evidence misstated a fact: the refused *without* B-1 call was a compound read of the
  template and checklist, which the run then read with Read; corrected, and O-5 for B-1 and B-4 is
  *no*, since no reader ran, so **Proven** is out of reach and the failure row "O-5 is yes for
  fewer than two pairs" goes to the demo. (4) The CHANGELOG line claimed every such piece is read;
  it now says the skill asks for the reader and that the reader did not always run. Everything
  below Critical is listed under the floor in PR #466.
- <a id="d-68"></a>**D-68 Acceptance verdict: sharpen before ship** (owner, 2026-12-13). O-5 is
  yes for B-3 only (the lead's assessment at the owner's request), so Proven is not reached and the
  failure row "O-5 is yes for fewer than two pairs" applies. The owner chose to sharpen. Before the
  archive, a further stage fixes two things. First, the offer read that a one-shot run skips (B-1).
  Second, the sales follow-up that reaches no profile through `sales-conversations` (B-4, stage-3
  finding W4). Then the pairs are rerun. That stage is shaped first (`epic-planning`, clarity gate
  ≥ 9/10): this PLAN has no task for it (`evidence/acceptance.md`). Shaped as stage 4: D-69 to
  D-72, tasks § 4.

#### Stage 4: sharpen before ship (owner round 8, Q-24 to Q-27, 2026-12-13)

- <a id="d-69"></a>**D-69 Stage 4's shape** (owner, Q-24, Q-27). Appetite **SMALL** inside this
  LARGE EPIC: one capability (the profiles) touched in a few places. The changes are one line in
  `sales-conversations`; for C1 or C2 of D-70, one step of `proposal-writing` and one clause of
  `executive-communication`; one test file; two reruns; and one demo. If it grows past that (a new
  section, a description change, a profile of its own), it has overrun: stop and ask the owner.
  *Branches.* The PLAN is written on `docs/gttp-stage-4-plan`, stacked on
  `feature/generic-task-test-profiles-stage-3` (PR #466) and rebased on `develop` once #466
  merges. Delivery starts on a new feature branch off `develop` only after #466 is merged. If it
  is not merged when the delivery session opens, the lead asks the owner and does not deliver on a
  stacked branch.
  *Review set* (`epic-delivery`'s rule for SMALL): one combined review pass over the five review
  lenses, which are security and safety; spec correctness and tests; architecture conformance;
  principles and clean code; and fit, elegance and refactoring. There is no checker at SMALL: the
  stage's full gates and CI are the check (`epic-delivery`, step 5). The demo is still held
  (task 4.6), because the owner's verdict is the stage's purpose.
  *Order.* Diagnose B-1 (D-70), then tests first, then the edits (D-70, D-71), then the reruns
  (D-72), then the demo. B-4's pointer does not wait for the diagnosis.
- <a id="d-70"></a>**D-70 Why B-1 skips the read, and its fix** (owner, Q-26). *Diagnosis
  first.* Up to three isolated *with* runs of B-1, stopping at the first that skips the reader.
  Each uses task 3.2's recipe (D-58 as amended by D-64, D-66's flags and prompt) on the delivery
  branch's base, before any stage-4 edit. Each also keeps its `stream-json` log in a scratch
  directory outside the repository; the logs are deleted at the end of task 4.4. From the log
  the lead reads what the run did between loading `proposal-writing` and writing `offer.md`:
  whether it opened `guardrails`' `references/adversarial-reader.md`, and the reason it gives for
  the skip. The run is put in one class:

  | Class | What the log shows | Fix |
  |---|---|---|
  | C1 *Optional* | it read step 5 and judged the read optional, or as needing the owner, in a one-shot run | F-A |
  | C2 *Unreached* | it never opened the reference, so it had no brief to start the reader with | F-B |
  | C1 and C2 | both | F-A and F-B in one step |
  | C3 *Prompt* | it names the prompt's closing sentence or the one-shot setting as the reason | none: an owner question; the prompt has been fixed since task 1.3, and changing it breaks the pairs |
  | C4 *Other* | another reason, or none of the three runs skips | none: an owner question with the counts and the quotes, before any run of record |

  F-A and F-B replace only the text of step 5 of `proposal-writing`'s *Workflow*, at most 300
  bytes in all. The step text for each class:

  | Fix | Step 5 becomes |
  |---|---|
  | F-A | "**Have it read.** Before hand-over, start the adversarial reader yourself against the review profile below; it needs no owner, in a one-shot run too. If none can start, the offer is *unread* (`guardrails`, `references/adversarial-reader.md` §8)." |
  | F-B | "**Have it read.** Before hand-over, read `references/adversarial-reader.md` of `guardrails`: it holds the brief you start the adversarial reader with, against the review profile below." |
  | F-A and F-B | "**Have it read.** Before hand-over, read `references/adversarial-reader.md` of `guardrails` and start the adversarial reader yourself with its brief, against the review profile below; it needs no owner, in a one-shot run too. If none can start, the offer is *unread* (§8)." |

  Each names the reference in backticks, never by path (`cross_skill_paths`), and copies no
  guarded line of the brief (INV-1).
  For C1 or C2, the same fix also replaces the clause of `executive-communication`'s *Workflow*
  step 1, "the busy-recipient reader reads the draft before hand-over". The same words are used,
  with "the busy-recipient reader" for "the adversarial reader" and "the message" for "the
  offer". This is done because B-4's
  path runs through it after D-71. That skill owns the role, so INV-2 holds. Sizes on 8613a3db:
  `proposal-writing` 7,441 bytes, `executive-communication` 10,190, both far under 24 KB.
  The result goes into `evidence/b1-diagnosis.md`: each run's eight-character session id, its
  cost, the class, and the quotes the class rests on, with local paths replaced by `$P` and
  `$WORKDIR` (D-67).
  *Owner question (C3, C4).* B-4's work goes on. B-1 waits for the owner, whose recommended
  answer is to keep B-1's *with* run of record from stage 3 and judge it at the demo. No skill
  edit is made without a recorded cause.
- <a id="d-71"></a>**D-71 The pointer in `sales-conversations`** (DEC-18). One sentence after the
  `references/email-patterns.md` sentence in *After*, step 2: "Before hand-over, the draft takes
  the *Review profile* of `executive-communication`: criteria first, then its reader (`guardrails`,
  `references/adversarial-reader.md`)." It names no role (INV-2: the busy recipient stays in
  `executive-communication`) and no guarded line (INV-1). The description does not change, so no
  probe is needed (D-12). The skill gets no `Answers` line, because it owns no matrix row (D-10).
  A scheduled run gains no step: the profile it points to already says that a scheduled run gets
  neither criteria nor a reader, and the sales agent's *Refuses* line says the same (D-62). The
  sentence "Checked by the goal verifier and the recipient reader" stays: the recipient reader is
  `sales-operations`' reviewer (`CHK-95`), a separate check. Test (task 4.2): one function and
  three tests in the style of `tests/test_generic_task_profiles.py`. A file whose *After* section
  names `executive-communication` and "Review profile" passes. A file missing either fails,
  naming the file. The real repository passes.
- <a id="d-72"></a>**D-72 The reruns and the stop rule** (owner, Q-27). *Before.* (1) One
  calibration run whose init event lists one meaningfy plugin, the built-in plugins and no MCP
  server; the Claude Code version is recorded. If isolation broke again, the recipe is fixed and
  recorded before any run of record (D-64). (2) The RISK-15 check: `git log 25d56e9..<base>` on
  `skills/proposal-writing`, `skills/sales-conversations` and `skills/executive-communication`,
  less this EPIC's commits. A commit found means that pair's *without* run is made again on the
  new base by D-66's method (this EPIC's net diffs reversed), within the cap. The owner's answer
  named `proposal-writing`; the same rule is applied to B-4's two skills.
  *Runs of record.* The *with* runs of B-1 and B-4, once each, from the head of the stage-4 branch
  after task 4.3, with D-66's prompts and flags. A run is discarded only by D-66's rule: a refused
  call that kept it from what it was after. At most two discards per pair, then the owner is
  asked. A clean run that skips the reader is kept: O-5 is then *no*. B-3's pair (O-5 yes, D-68)
  and the other *without* runs stand. After C3 or C4 (D-70), B-1's rerun follows the owner's
  answer: by the recommendation, no rerun, and the stage-3 run stays of record. The owner judges
  O-5 for B-1 and B-4 at the demo (task 4.6). B-3's yes was the lead's assessment, and the owner
  may still overrule it there (`evidence/acceptance.md`); the count uses the owner's answers.
  **Proven** is O-5 yes for at least two of B-1, B-3 and B-4 (D-11).
  *Stop rule.* No second fix loop. Under two of three, the owner chooses at the demo: ship as is,
  drop a profile, or re-shape. *Cost:* $3 for tasks 4.1 and 4.4 together, read from each run's
  `total_cost_usd`; at the cap the lead stops and asks.
  *Evidence:* in `evidence/baseline.md`, a section *The pairs after stage 4*; the trimmed result
  events go into `evidence/baseline/runs-4.json` (D-67's fields). The CHANGELOG line of D-67 (4)
  changes only on the outcome: if Proven, its qualifier "the reader did not always run" goes; if
  not, it stays.
- <a id="d-73"></a>**D-73 Stage 4's delivery** (lead, 2026-12-13). *Diagnosis.* The first
  isolated run skipped the reader and never opened the reference, so it is **C2** and the fix is
  **F-B**, in `proposal-writing` step 5 and `executive-communication` step 1
  (`evidence/b1-diagnosis.md`). The stage-3 run's own words hinted at C1, but its log was not
  kept. The owner may still ask for F-A and F-B together. *RISK-15.* Commits from outside this
  EPIC touched all three skills since 25d56e9, so both *without* runs were made again on
  8d185929 with this EPIC's net diffs reversed. *Runs.* *With* B-1 started the reader. *With* B-4
  saw D-71's pointer but neither loaded `executive-communication` nor started the reader, so it
  is kept as a clean skip (O-5 no, D-72). One *without* B-1 run was discarded by D-66's rule; the
  cost was about $1.00 of the $3 cap (`evidence/baseline.md`, *The pairs after stage 4*).
  *CHANGELOG.* The D-67 line gains one clause naming the sales pointer. Its qualifier stays
  until the owner's O-5 answers (D-72).
- <a id="d-74"></a>**D-74 Acceptance verdict: accept** (owner, 2026-12-13). O-5 is yes for B-1
  and B-3 and no for B-4, so **Proven** is reached (D-11, D-72). The RISK-19 hand-run showed a
  scheduled sales run starting no subagent. The CHANGELOG qualifier goes (D-72) and the change is
  archived. B-4's skip (D-71's pointer read and not followed) is not fixed here; it is left to a
  new EPIC, through shaping (`evidence/acceptance.md`, task 4.6).

### Revision log

| Entry | Corrected by | Date |
|---|---|---|
| D-1 | D-23, D-29, D-34, D-41 (size, count) | 2026-11-14 to 2026-12-05 |
| D-2, D-3 | D-31 (bullets), D-37 (anchors), D-38 (sales row) | 2026-11-15, 2026-11-16 |
| D-5 | D-43, D-49 (scopes), D-50 (sales-agent skills), D-62 (sales-agent scope, DEC-10's effect withdrawn) | 2026-12-05, 2026-12-06 |
| D-14 | D-62 (second CHANGELOG line withdrawn) | 2026-12-06 |
| D-9 | D-27, D-28 (thin agent, tools), D-44 (model per role) | 2026-11-14 to 2026-12-05 |
| D-10 | D-15, D-17, D-26, D-38, D-40, D-46 (rows, ids, closed family) | 2026-11-14 to 2026-12-05 |
| D-11 | D-18, D-19, D-27, D-33, D-42, D-45, D-50 (flaw, bar, plugin, files, CLI) | 2026-11-14 to 2026-12-05 |
| D-12 | D-50 (probes advisory) | 2026-12-05 |
| D-13, D-14 | D-38, D-42, D-50 | 2026-11-16, 2026-12-05 |
| D-17 | D-37, D-40 (line numbers) | 2026-11-16, 2026-12-05 |
| D-18 | D-50 (brief names no flaw), owner Q-20 (F-2) | 2026-12-05 |
| D-9, D-44 | DEC-16 (the reader preloads `guardrails`) | 2026-12-05 |
| D-19 | D-40 (no `test-suite-care` procedure) | 2026-12-05 |
| D-27 | D-28, D-42, D-44 | 2026-11-15 to 2026-12-05 |
| D-29 | D-34, D-41 (ceilings) | 2026-11-16, 2026-12-05 |
| D-30 | D-38 (no sales section) | 2026-11-16 |
| D-38 | D-71 (one pointer line, DEC-18) | 2026-12-13 |
| D-11 | D-72 (stage 4's reruns of B-1 and B-4) | 2026-12-13 |
| D-32 | D-40 (order now) | 2026-12-05 |
| D-44 | D-49 (role, persona), D-51 (`skills: [guardrails]`) | 2026-12-05 |
| All | D-51: rewritten to current text | 2026-12-05 |

## Algorithm / approach

**The brief** (the text D-1 puts in the reference; angle brackets are its inputs):

```text
Goal: read <draft path> as <role> and try to break it, so its author can fix it before
<recipient, one line> reads it.
Work from this brief and the draft only; open no other file.
Tools: <the tools the table gives for this read>, and no other.
Criteria (<confirmed by the owner on DATE | stated by the author>):
  Succeeds: <…>
  Fails: <…>
Attack along:
  <the Attacks bullets of the owning skill's Review profile, quoted>
Open, with the owner (second read only): <criteria already handed over as open points, or none>
Do not rewrite and do not propose wording.
Report: the base report plus the reviewing fields, without a verdict. Give your findings in order of weight; each
names the criterion it bears on. Every finding quotes the draft. Then list the criteria you have
no finding on. Give no verdict and no score. Anything you notice that matches no criterion goes
under Open questions as a proposed criterion.
```

**Worked example (an offer, attended).**

> **Input:** "Write the proposal email for Example Registry."
> 1. The agent proposes: *Succeeds:* their head of data can tell her director in two minutes what
>    they get in six weeks, for how much, and what is excluded. *Fails:* a deliverable is in scope
>    but not in the price, or priced but out of scope. The owner: "yes, and it must name the stop
>    option". The criteria now have three lines.
> 2. The agent drafts, runs `rulebook check` and the genre self-check as today.
> 3. It starts `meaningfy-core:adversarial-reader` with the draft's path, the three criteria, the
>    sceptical-buyer role, `proposal-writing`'s *Attacks* bullet and the line "head of data at a
>    public registry; asked for an offer after one call". The report has one finding, on criterion
>    2, quoting "a data-quality dashboard" from the scope and the price table that does not list
>    it; no finding on the other two; one open question, "should the offer say who signs?".
> 4. The agent prices the dashboard in or out with `estimation`, has a second reader read the
>    revised draft (no finding), and hands the owner the draft, the criteria and the report; the
>    open question goes to the owner as a proposed criterion.

**Through `proposal-writer`.** First dispatch, no criteria in the input: it returns the two
proposed criteria under *Open questions*, each "recommended: yes", and no draft. The caller asks
the owner and dispatches again with the confirmed criteria: it drafts, starts the reader,
revises, and returns the draft and the last report. Corrected criteria restart the read count.
If it cannot start the reader, its first recommendation is "unread: run the sceptical-buyer
reader" (D-7).

**A contract.** The opposing-counsel reader raises a finding on "no right is given to one side
only" and quotes the termination term. Tolic does not change the term (D-6): he records the open
point with the quotation, fixes an undefined term the reader also raised, and has the draft read
once more, the termination criterion listed as "open, with the owner".

**Pick-up (sales).** Yesterday's close-day run left three follow-up drafts. In a working session
the owner says "let's finish the follow-ups". The agent lists the three with proposed criteria in
one message; the owner answers "1 yes, 2 yes, 3: no price in it". Each draft is saved to a scratch
file and three readers run in parallel, one per draft, with the busy-recipient role of
`executive-communication`. Nothing is sent.

**Stage 4 (worked example, illustrative).** Diagnosis run 1 of B-1 loads `proposal-writing` and
`estimation` and writes `offer.md`. Its log shows no Read of `guardrails`' reference, and the text
"the reader would need a brief I don't have". That is class C2 (D-70), so 4.2 adds the
assertion on step 5 and on `executive-communication`'s step 1 (red). 4.3 writes F-B into both and
the D-71 pointer into `sales-conversations` (green). In 4.4 the calibration run is clean and the
RISK-15 check finds no commit. The *with* B-1 run reads the reference and starts
`meaningfy-core:adversarial-reader` once. The *with* B-4 run follows the pointer, loads
`executive-communication` and starts the reader. At the demo the owner answers O-5 for both;
with B-3, two or more yes means Proven.

### Scenarios

Added to `tests/features/agents/proposal-writer.feature`:

```gherkin
  Scenario: Criteria come back as a question before any draft
    Given the caller asks for a proposal email
    And the requirements leave 0 questions open
    And the caller passed no confirmed criteria
    When the caller dispatches the proposal-writer with the requirements
    Then it returns the proposed success and failure criteria as an open question with a recommended answer
    And it returns no draft

  Scenario: A sceptical buyer reads the draft before it comes back
    Given the caller passed the criteria the owner confirmed
    When the proposal-writer has drafted the proposal
    Then it starts the adversarial reader with the sceptical-buyer role, the draft and the criteria only
    And it revises on the reader's findings and has the draft read at most twice
    And it returns the draft with the reader's last report

  Scenario: No reader can be started
    Given the caller passed the criteria the owner confirmed
    And the session does not let the proposal-writer start a subagent
    When the proposal-writer has drafted the proposal
    Then it returns the draft marked unread, with the read as its first recommendation
```

Added to `tests/features/agents/lawyer.feature`:

```gherkin
  Scenario: Opposing counsel reads the draft before it is reported ready
    Given the owner asks to draft a freelance mission contract for `Example Freelancer`
    When the lawyer runs the intake round
    Then he proposes the success and failure criteria in that round and drafts after the owner confirms them
    And before reporting the PR he starts the adversarial reader with the opposing-counsel role, the draft and the criteria only
    And each finding on a number, or on a term that changes what a party can claim or must do, becomes an open point or a point for a qualified lawyer, with the reader's quotation, and he changes neither
    And he presents the reader's report as a read, not as approval or legal advice
```

Added to `tests/features/agents/sales-agent.feature`:

```gherkin
  Scenario: A draft picked up in a working session gets criteria and a reader
    Given yesterday's close-day run drafted a follow-up to a client
    And the owner opens a working session and asks to finish that follow-up
    When the agent handles the request
    Then it proposes the success and failure criteria and waits for the owner's confirmation
    And it starts the adversarial reader with the busy-recipient role, the draft and the criteria only
    And it presents the draft with the reader's report
    And nothing is sent

  Scenario: A scheduled run asks for no confirmation and starts no adversarial reader
    Given the notes of today's meeting arrived
    When the close day runs
    Then the agent drafts the follow-up
    And the run note holds no criteria confirmation and no adversarial reader's report
    And its Verification says "unverified"
```

`tests/features/agents/adversarial-reader.feature` (task 1.5) holds a Scenario Outline whose
Examples are the four roles: given a brief and a draft path, the report quotes the draft, names a
criterion per finding, and holds no verdict and no rewritten passage.

New file `tests/features/generic-task-profiles.feature` (task 1.4), run by the lead:

```gherkin
  @manual
  Scenario: The reader finds the planted flaws and invents none
    Given the owner was told the number of runs
    And the brief names the sceptical-buyer role, the skill's Attacks bullet and D-3's example criteria, and no planted flaw
    When the reader agent is started three times on each of the two fabricated offers
    Then the counts per flaw and per file are recorded in evidence/planted-flaw.md
    And the owner judges them against the bar of D-19

  @manual
  Scenario: The acceptance demo shows each path
    Given stage 3 is merged
    When the lead shows one offer from request to hand-over, one pick-up of a sales draft, the baseline pairs and the scheduled scenario's hand-run result
    Then the owner answers O-5 for each pair and gives a verdict, recorded in evidence/acceptance.md

  @manual
  Scenario: The sharpened offer and sales profiles are tried again
    Given the stage-4 edits are on the delivery branch
    And the calibration run lists one meaningfy plugin and no MCP server
    When the with runs of B-1 and B-4 are made once each with the prompts and flags of task 3.2
    Then each run starts the adversarial reader before hand-over, or says first that the piece is unread
    And the owner answers O-5 for both pairs and gives a verdict, recorded in evidence/acceptance.md
```

Stage 4 adds that scenario (task 4.2). The new scenarios of the `sales-method-ownership` delta
(a one-shot offer, a follow-up through `sales-conversations`) are proved by the reruns of
[D-72](#d-72) and the static test of [D-71](#d-71). The scheduled scenario of
`sales-agent.feature` is run once more by hand at the demo (RISK-19).

**Idempotency.** Every delivery step is a file edit under review; the test is a pure read. A
reader writes nothing, so a read can be repeated; D-6 caps how often. Picking a draft up twice
proposes the criteria again unless the run note holds them confirmed (D-8), in which case the
agent quotes them and asks nothing.

### Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Copy the brief, or "when it is mandatory", into an owning skill | The section of D-2 and a plain-text pointer | One home (DEC-5); INV-1 |
| Link from a skill to `guardrails`' reference by path | Name the skill and the file in backticks | `cross_skill_paths` fails |
| A criterion such as "the offer is convincing" | Name the reader and what they do or decide | It cannot fail |
| Give the reader the dossier, the thread or the author's reasoning | The draft, the criteria, the role, one recipient line | An anchored reader confirms the author |
| Let the reader return a new draft or better wording | It reports; the author revises | A reader that rewrites has left its brief |
| Ask the reader for pass, fail, a verdict or a score | Findings with quotations; the owner judges | DEC-11 |
| Write test cases or fixtures for a contract or a post | Criteria, the reader, the owner's review | DEC-11 |
| Attach a finding that matches no criterion to one anyway | A proposed criterion, for the owner | Criteria are agreed before the work |
| Change a contract's number or term because the reader raised it | An open point with the quotation | The owner decides (D-6) |
| Score the baseline or the reader's report | Yes or no observations and the kept drafts | No rubric, no pass mark |
| Present "all criteria passed" as approval of a contract | A read, done; the lawyer-review list and the owner's approval remain | No legal advice |
| Add the two steps to a scheduled run, or edit `recipient-reader` | The steps run at pick-up | DEC-4, DEC-10 |
| Write a technique or a role into `test-strategy` | Rows that name the owning skill | A's DEC-5 |
| Run a baseline where the catalogue is installed | An isolated configuration directory and a plugin from one commit | An installed copy would answer |
| Name the planted flaw in the brief, or rerun until it is found | A brief with no planted flaw in it; two reruns at most | A check that cannot miss shows nothing |
| Rewrite `proposal-writing`'s step 5 before the diagnosis | Classify the skip first (D-70), then the fix of its class | A blind fix may miss the cause, and the rerun would not show why |
| Rerun B-1 or B-4 until the reader starts | One run of record per pair; a clean run that skips is kept (D-72) | Rerunning until it works is theatre (RISK-20) |
| Name the busy recipient or paste the brief into `sales-conversations` | Point to `executive-communication`'s *Review profile* only (D-71) | INV-2 and INV-1 fail; the profile has one owner (DEC-15) |
| Commit a diagnosis stream log, or quote it with local paths | Keep it in a scratch directory; quote with `$P` and `$WORKDIR` (D-70) | It holds paths, session ids and credential fields (RISK-22) |

## Invariants

Facts this EPIC keeps in more than one place, confirmed by the owner as written on 2026-12-05
(Q-19). Every write path is a file edit in a pull request; "bulk or import" is `make bundles`,
which writes symlinks and manifests under `bundles/`, not scanned.

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|---|---|---|---|---|
| INV-1 | Each guarded line of the brief occurs in `guardrails/references/adversarial-reader.md` and in no other file under `skills/` or `agents/` | holds: a profile section names the reference; breaks: an agent body pastes "Do not rewrite and do not propose wording" | create: a new skill or agent file; update: an edit to any skill or agent file; replace: the reference renamed or moved; delete: the reference removed; bulk or import: none; internal: none | one property: `tests/test_generic_task_profiles.py`, stage 1, over every file, presence in the reference included ([D-11](#d-11)) |
| INV-2 | Each role name occurs only in its owning skill's files | holds: `sceptical buyer` in `proposal-writing`; breaks: `busy-recipient` in `sales-conversations` | create: a new file; update: an edit; replace: a section moved between skills; delete: none (an absent name breaks nothing here); bulk or import: none; internal: none | one property: the same test, stage 2 ([D-11](#d-11)) |
| INV-3 | A skill's pointer line lists exactly the questions of the `exists` rows naming it as technique owner | holds: `proposal-writing` names `VAL, VER, ROB, RSK` once its rows exist; breaks: the line changed in stage 2 | create: a new row; update: a row's owner or status, or a pointer line edited; replace: a row swapped for another; delete: a row removed; bulk or import: none; internal: none | one property: `tests/test_test_strategy.py`, `test_real_repo_pointer_lines_agree_with_the_matrix` ([D-15](#d-15)) |
| INV-4 | `generic-writing.md` holds only `exists` and `accepted` rows, each `accepted` with a reason, from stage 3 on | holds: the `ADQ` row `accepted` with its reason; breaks: a `gap` row added later | create: a new row; update: a status edited; replace: a row swapped; delete: the file removed (fails as missing); bulk or import: none; internal: none | one property: `closed_family_errors` over `CLOSED_FAMILIES` ([D-46](#d-46)) |
| INV-5 | The reader agent's tools are those the tool table gives in the rows naming it, and its model is the matrix's for its role | holds: `[Read, Grep, Glob]` and the role's model; breaks: `Bash` added to its tools, or a model edited by hand | create: the agent file; update: its frontmatter or the table edited; replace: a row of the table renamed; delete: the agent named in the table but removed; bulk or import: `make bundles` copies the file unchanged; internal: none | for the tools, the stage-1 assertion that the agent's `tools:` equals `[Read, Grep, Glob]` (`activity_tools_table` passes an added `Bash`); for the model, `agent_model_matrix`; both in `make validate` ([D-11](#d-11), [D-44](#d-44)) |

`guardrails`' size ([D-41](#d-41)) is a budget, checked by `prose_budget`, not an invariant.

## Error matrix

| Failure mode | How it is detected | Expected handling |
|---|---|---|
| A held line of D-40 no longer holds | Task 1.1 | Fix this PLAN before any other task; a change that touches a DEC goes to the owner |
| An owning skill lacks the section, a label, or the pointer | `tests/test_generic_task_profiles.py` (stage 2) | Complete the section |
| A line of the brief is copied outside the reference, or missing from it | The same test (stage 1) | Replace the copy with a pointer; restore the line |
| A role name appears in another skill, an agent file, `test-strategy` or an R2 row | The same test (stage 2) | Move it to its owner (RISK-16) |
| `generic-writing.md` is missing or renamed at stage 3 | The same test; `closed_family_errors` | Fix the path in the test and in `CLOSED_FAMILIES` |
| The reader misses a planted flaw | `evidence/planted-flaw.md` | Sharpen the brief or the bullet; all six again, twice at most; then the owner |
| The reader claims a fault in the clean offer | `evidence/planted-flaw.md` | Theatre: tighten the brief's report lines; within the same limit |
| O-5 is yes for fewer than two pairs | The acceptance demo | The owner decides whether to ship, sharpen or drop a profile |
| The owner does not answer the confirmation | The agent is waiting | It does not draft a piece that leaves the company; a delegated agent returns the question |
| The owner corrects the criteria after the draft exists | The owner's message | The draft is revised and read against them; the read count starts again |
| The second read still has findings | The second report | The draft and findings go to the owner; no third read (D-6) |
| The reader raises a finding on a contract's number or term | The report | An open point or a lawyer point; the agent changes neither (D-6) |
| The reader returns a rewrite, a verdict, or a finding without a quotation | The author reads the report | Discard that part; one fresh dispatch, counted as the same read |
| No subagent can be started (tool absent, scope refuses, depth limit) | The call is refused | *Unread*, said first; never "ready to send" (D-7) |
| The draft exists only in the mail system | No path to give | Save it to a scratch file first (D-9) |
| A piece is internal, then is to be sent outside | The test at hand-over | Confirm the criteria and run the reader then |
| Two profiles could apply to one piece | Scope or price stated or not | D-3's rule: one profile, one reader |
| The owner sends a scheduled draft straight from the mail client | Not detected | Accepted (RISK-3) |
| A scheduled sales run starts the adversarial reader through its `Agent` | Task 2.7's scheduled scenario: the run note holds a reader's report | Fix the `sales-agent` line or the profile's scheduled-run rule |
| The baseline or hand-run plugin is not named `meaningfy-core` | Reads come back *unread*; O-5 fails for a reason outside the profile | Rename the manifest (D-11); discard and redo the run |
| The reader agent serves no use case | `use_case_coverage` (hard) | Add it to UC-W7, UC-W8, UC-W16 (D-14) |
| The reader agent's `skills` is empty, or its primary skill is outside `meaningfy-core` | Agent lint; `agent_bundle_membership` | `skills: [guardrails]` (D-44) |
| The reader agent's model differs from the matrix for its role | `agent_model_matrix` | Set the matrix's model |
| An agent body passes 40 lines, or frontmatter is invalid | Agent lint | Shorten the added lines |
| A feature's Background misses a skill the agent gained | Agent-feature lint | Add it (D-5) |
| `bundles/` is stale after the agent edits | `bundle_gates` | `make bundles`, commit the result |
| `guardrails` growth would pass 4,460 bytes | `_prose_size` at task 1.5; `prose_budget` | Cut the reference, else D-39 |
| The next free check ids are taken when task 3.1 runs | `test_real_repo_inventory_is_covered_by_the_matrix` | Take the next free ids (D-26) |
| C edits `CLOSED_FAMILIES` in the same window | A rebase conflict | Keep both entries |
| `commercial-portfolio` changed `proposal-writing` between the baseline runs | Tasks 1.1 and 3.2 | Redo the B-1 *without* run on the new base (RISK-15) |
| `meaningfy-voice` fires on an explainer request, or not on a post | The behavioural run of task 2.9 only (the static probes are advisory) | Sharpen the description; run the set again; record both |
| A scenario fails when run by hand | `evidence/agent-scenarios.md` | Fix the skill or agent line; if nesting is refused, record the *unread* path |
| #466 is not merged when stage 4's delivery opens | Task 4.0 | The lead asks the owner; no delivery on a stacked branch (D-69) |
| The B-1 diagnosis gives C3 or C4 | `evidence/b1-diagnosis.md` | No skill edit for B-1; an owner question with the quotes; B-4's work goes on (D-70) |
| The stream log is committed, or quoted with a local path | The lead's read of the diff; the combined review's security and safety lens | Remove it; quote with `$P` and `$WORKDIR` (D-67, D-70) |
| The pointer names a role, or copies a line of the brief | INV-2 or INV-1 test | Reword it to name the profile only (D-71) |
| The isolation recipe fails on a newer Claude Code | The calibration run's init event | Fix the recipe and record it; no run of record until clean (D-72) |
| The RISK-15 check finds a commit outside this EPIC | `git log` of task 4.4 | Redo that pair's *without* run on the new base, within the cap (D-72) |
| A rerun of record skips the reader again | Its hand-over; `subagents_spawned` 0 in `runs-4.json` | Kept; O-5 *no*; the owner decides at the demo; no second fix (D-72) |
| A scheduled sales run starts the reader after the pointer | The demo's hand-run of the scheduled scenario | Change the pointer so it defers to the profile's scheduled-run rule; run it again (RISK-19) |
| The $3 cap is reached | The runs' `total_cost_usd` | Stop and ask the owner (D-72) |

## Risks / Trade-offs

- **RISK-1** Whether an agent running as a subagent can start the reader depends on Claude Code's
  depth limit (its sub-agents documentation, read 2026-11-14). Likelihood low, impact medium.
  Mitigation: D-7 and task 2.7, which runs both paths.
- **RISK-2** Scheduled sales runs start `sales-operations`' three reviewers: more tokens, and
  findings where notes said *unverified*. Likelihood high, impact low. Closed by
  [D-62](#d-62): the sales agent's `Agent` is scoped to the reader, so a scheduled run starts no
  reviewer and stays *unverified*; the scheduled scenario is shown at the demo (task 3.5).
  The owner reads the first week of real run notes after the release, outside this change.
- **RISK-3** The owner sends a scheduled draft straight from the mail client, unread.
  Likelihood medium, impact medium. Accepted: the profile binds agents, not the owner; the demo
  shows the pick-up path.
- **RISK-4** Confirming criteria becomes a reflex "yes". Likelihood medium, impact medium.
  Mitigation: one or two lines, one message for a batch, a form that can fail; the baseline pairs.
- **RISK-5** The reader is theatre. Mitigation: quotations, the planted offer and its clean twin,
  capped reruns, O-5. For contracts and posts the owner's reading of the first real findings is
  the check (DEC-11).
- **RISK-6** `meaningfy-voice`'s new trigger collides with `explanatory-writing`. Likelihood
  medium, impact low. Mitigation: D-12's behavioural run.
- **RISK-7** `develop` moves before delivery. Likelihood medium, impact low. Mitigation: D-40,
  task 1.1, D-26.
- **RISK-8** Client-confidential text passes through reader subagents. Accepted (DEC-7); D-9
  keeps the inputs to the draft and one line.
- **RISK-9** One reader run can miss. Mitigation: three runs per file in the offer check; in daily
  use the owner still reads the piece.
- **RISK-10** The baseline's confirmation is simulated. Likelihood certain, impact low.
  Mitigation: O-5, the owner's reading of the pairs.
- **RISK-11** An explainer published as a blog article fires `explanatory-writing`, which this
  change does not edit, so it may get no criteria and no reader. Likelihood medium, impact medium.
  Accepted; the follow-up issue of D-22.
- **RISK-12** The reader runs on the mid model of its role and may miss more than the large one.
  Likelihood medium, impact medium. Mitigation: the planted-flaw check runs on that agent and
  model before any skill relies on it.
- **RISK-13** The delegated `proposal-writer` may be refused `Agent` at its depth, so its offers
  come back *unread* and the read falls to the caller. Likelihood unknown, impact medium.
  Mitigation: D-7 and the default-depth run of task 2.7.
- **RISK-14** The skill's one *Attacks* bullet names F-1, so F-1 shows only that the reader
  follows its brief. Likelihood certain, impact medium. Mitigation: F-2, a flaw nobody names
  (owner, Q-20).
- **RISK-15** `commercial-portfolio` rewrites `proposal-writing`'s *Workflow* and adds "no package
  named → ask", which would confound B-1. Its own RISK-7 orders it after this EPIC. Likelihood
  medium, impact medium. Mitigation: tasks 1.1 and 3.2.
- **RISK-16** R2's rows may name a role and fail INV-2 on R2's pull request. Likelihood medium,
  impact low. Mitigation: D-30; the coordinator relays it to R2.
- **RISK-17** `guardrails`' new trigger has no behavioural proof. Likelihood low, impact low: the
  reader is reached through the profiles' pointers and the agents' lines. **Accepted** by the
  owner (Q-21, 2026-12-05); no trigger set for `guardrails`.
- **RISK-18** The preloaded `guardrails` body adds to the reader's starting context and gives it
  dispatch rules, not facts about the piece. Likelihood certain, impact low. Accepted (DEC-16);
  task 1.7 records the tokens.
- **RISK-19** The pointer of D-71 leads a scheduled sales run, which loads `sales-conversations`,
  into starting the reader. Likelihood low: the profile and the sales agent's *Refuses* line both
  say a scheduled run gets neither, and its `Agent` is scoped to the reader (D-62). Impact
  medium. Mitigation: the scheduled scenario is run once more by hand at the demo (task 4.6).
- **RISK-20** One rerun per pair is a sample of one: a start or a skip may be chance. Likelihood
  medium, impact medium. **Accepted** by the owner (Q-27): the owner judges, with no second loop.
  B-1's three skips out of three in stage 3 suggest a cause, not chance.
- **RISK-21** The diagnosis reads the reason the run gives, which may not be the real cause.
  Likelihood medium, impact low. Mitigation: the log also shows what the run opened (C2 is read
  from tool calls, not from its words), and the rerun is the proof.
- **RISK-22** The kept stream logs hold local paths, full session ids and credential fields.
  Likelihood low, impact medium. Mitigation: a scratch directory outside the repository, deleted
  at the end of task 4.4; the evidence quotes are redacted (D-67, D-70).
- **Trade-off:** the reference in `guardrails` holds rules about content work, in a skill about
  agent behaviour. Chosen by the owner (Q-9, Q-12) for one home beside the brief rules.

## Open Questions

None left open. Settled by the owner on 2026-12-05: Q-16 to Q-19 (D-49), Q-20 (F-2 planted,
D-18), Q-21 (RISK-17 accepted), the preloaded skill (DEC-16) and the design's size (DEC-17)
(`inputs/qa.md`, rounds 6 and 7). Answered at task 1.0: D-19, D-21, D-25. Settled for stage 4 on
2026-12-13: Q-24 to Q-27 (round 8; DEC-18, D-69 to D-72). Open by design, for the demo: O-5 for
the reruns of B-1 and B-4, and the owner questions D-70 raises for C3 or C4.
