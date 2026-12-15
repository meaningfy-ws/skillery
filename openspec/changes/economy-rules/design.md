> Derives from: EPIC `economy-rules` ([DEC-1..17](proposal.md#key-decisions)); binding X-n rows of [`inputs/cross-cutting-decisions.md`](inputs/cross-cutting-decisions.md).

## Context

The handbook's rules have no owner in the catalogue. Measured at `d188ba99` the way `prose_budget`
counts (`tools/repo_lint/lint.py` `_prose_size`: body without frontmatter, plus every file under
`references/`): `guardrails` is 14,862 + 9,623 = 24,485 of 24,576 bytes, 91 left. Stage 2's edits
to `references/adversarial-reader.md` (3,677 bytes) count too. `evidence-scope`'s "724 left" predates
this commit; its draft adds 235. The adversarial reader waits for the owner before drafting and skips
unattended runs (F-11). Remnants of "compaction at a stage merge" survive in `guardrails` §6,
`rule-learner` L-10, `flow-delivery.feature` and a living requirement (re-audit 1.2).

**Succeeds when:** every id resolves to one catalogue entry; R1, R2 and the meta principle have one
home; no profile home, agent or feature asks for confirmation before drafting or skips the reader in
an unattended run; `make validate` and `make validate-spine` are green on every stage (X-8).
**Fails when:** a rule is restated in a doc or a second skill; an id is invented without `source`;
`guardrails` exceeds its budget without a recorded exception; a living text still describes a stage
merge as a compaction.

## Goals / Non-Goals

Goals: the catalogue, the rules in their sections, F-11 resolved across its homes, the 1.2 cleanup,
the doc and the method lines. Non-goals: the `type` facet (X-5), schemas (X-2), check registry
(X-4), reader roles beyond one per profile, navigator (X-10), budgets (X-6).

## Decisions

### D-1 The catalogue file
`skills/guardrails/assets/requirements.yaml` (DEC-4). Top level: `types:` (four entries: `name`,
`answers`, `loaded`, `holds`, from the handbook's table) and `requirements:` (49 entries). Entry
fields: `id`, `family` (MP, R, SK, BU, CO, SY, C, LI), `statement` (one line, at most 160
characters, paraphrase of the handbook, never the R1/R2 text), `level` (skillery, core, bundle,
skill, methodology, practice, policy, template, linter, activity), `enforcement` (list of hook,
lint, reviewer, scenario, navigator), `source` (handbook, inferred, assigned, audit) and, for
`inferred` or `assigned`, `note` naming the basis.

Sources in `inputs/seeds/token-economy-handbook-2026-12-14.md`: types from *Skill types: four
classes* (l.140) and *What each type adds* (l.251-258); MP-1..MP-4 from *The meta principle*
(l.5-15); R1, R2 from *Skillery-wide rules* (l.111-119); SY from *Skillery-level requirements*
(l.165); C from *When a bundle is complete* (l.180); SK from *Skill requirements by type*
(l.239-262); CO from *Core bundle requirements* (l.264); LI from *Requirements for the linter and
quality checks* (l.302). BU from `inputs/seeds/audit-findings-2026-12-14.md` F-4..F-7 (l.32-35).
Note forms: `inferred from <file> §<section> (l.<n>): <basis>` and `assigned by economy-rules
DEC-5 (X-3): <basis>`.

### D-2 The id set
MP-1..MP-4 (assigned), R1, R2, SK-1..SK-12, BU-2, BU-4, BU-5, CO-1..CO-6, SY-1..SY-6, C1..C6,
LI-1..LI-10 (DEC-5). SK-5 every producing skill names its opponent, SK-6 a methodology's decision
policy, SK-7 each phase's goal, loads, done and next trigger, SK-8 a practice's paste card (all
`inferred` from the type table); SK-12 named models (`assigned`). BU-2 dependencies beyond
`requires`, BU-4 opponents as named agents, BU-5 lead agents span an activity and workers carry the
tools (all `inferred` from F-4..F-7).

### D-3 The data test
`tests/test_requirements_catalogue.py` (DEC-15): ids unique and matching `^(MP-[1-9]|R[12]|SK-\d+|BU-\d+|CO-\d+|SY-\d+|C\d|LI-\d+)$`;
fields present; `statement` one line, at most 160 characters; `level` and `enforcement` in their
sets; exactly four types; `note` present when `source` is inferred or assigned; each MP and R id
appears in `guardrails/SKILL.md` as its bullet's lead, exactly `**<id>.**` (so `**R1.**` never
matches `**R10.**`). Stage 3 adds two cases with the doc: each id cited in
`docs/development/token-economy.md` resolves (a citation of an id with no entry, `BU-1` included,
fails), and the doc holds none of the `tests/ownership.yaml` rule phrases.

### D-4 Rules in their sections
R1 is a §1 bullet; R2 replaces §5's "Four eyes on the work" bullet (the verifier of each stage, per
`epic-delivery`; "checker" goes); the meta principle is one sentence opening §6, followed by
MP-1..MP-4 as id-led one-line bullets; each section's "Enforced by" names the catalogue (DEC-7).
`tests/ownership.yaml` gains tags for the R1, R2 and meta-principle phrases, owner `guardrails`.

### D-5 Budget offset
Offsets only in touched text (DEC-8): §5 four-eyes bullet, the Quick Start's "fresh checker
subagent" paragraph, §6's idle bullet and rule-learner clause, and in stage 2 adversarial-reader
§2-§4 merged into one section. If `make lint` still reports `prose_budget` for `guardrails`, add an
`over_budget` entry in `skill-budget.yaml` whose reason cites this EPIC and `core-lean`. Each
stage's last task re-measures after any rebase: exactly one `guardrails` entry exists when the total
exceeds 24,576 and none when it does not (`prose_budget` fails a stale entry, lint.py l.1031-1032).

### D-6 Idle wording
§6's idle bullet says: a gap past the cache's lifetime is a reset point, not a pause to wait in; a
lead with nothing to do ends its turn; the number is `idle_reset_minutes`. No number in prose;
`session-thresholds.json` unchanged (DEC-9).

### D-7 Criteria from the profile
`adversarial-reader.md` (DEC-10): the author takes the criteria from the owning skill's Review
profile, adapts them to the piece and drafts; the criteria travel with the draft; the brief's
criteria line reads "Criteria (stated by the author from <skill>'s Review profile)"; a correction
by the owner restarts the reads (§7, at most two). The send stays the owner's act.

### D-8 Unattended runs are read
An unattended run starts the reader on each piece that leaves the company and never sends; a draft
is presented as read with the report, or *unread* when no reader starts (DEC-11). The sales agent's
`Agent` stays scoped to the reader; its run note's *Verification* pastes the reader's report and
says the other reviewers did not run
([D-62](../archive/2026-12-05-activity-test-profiles/design.md#d-62) stands); `sales-operations`'
"unverified" rule is unchanged.

### D-9 Several roles per profile
One profile per piece stays; a profile may name several roles, each read by its own fresh reader in
one batch, findings merged by quotation (DEC-12). No profile gains a role here.

### D-10 Living specs
Five MODIFIED requirements carry D-7..D-9; `subagent-dispatch`'s compaction requirement is RENAMED
to "A stage merge inside an EPIC is a task boundary" and MODIFIED (DEC-13).

### D-11 Stage-merge cleanup
Remove §6's rule-learner clause, L-10 in `skills/rule-learner/SKILL.md` ("**L-10 Session
hygiene.**"), the Warnings text "conflicts with session hygiene (guardrails §6)" in
`skills/rule-learner/references/approval-card.md` (the Warnings row and example row 7), and three
scenarios of `tests/features/flow-delivery.feature`: "A stage merges and the same session goes on",
"The last stage merges and the same session closes the EPIC", "Session hygiene at a stage merge and
at the archive" and "A candidate rule that restarts at each stage is flagged". Invert
`OLD_RULE_PHRASES` in `tests/test_flow_delivery_text.py` to forbid the compaction-at-merge phrases
("the same session goes on", "an offered compaction on the hand-over note", "the same session closes
the EPIC", "conflicts with session hygiene"); rename the test to
`test_no_compaction_at_stage_merge` with GitNexus `rename`.

### D-12 The doc and the method
`docs/development/token-economy.md`, four sections: *Why* (the cost model: context times turns,
cache expiry), *Target shape* (sessions as iterations, leads and workers, the four types), *How it
works* (where each rule lives, by id with a link to its owner; the catalogue; who checks what) and
*Reasoning* (the dated owner decisions of 2026-12-14 and the audit that led here); a row in the
§8 register of `docs/development/README.md`. README §2 principle 13 "One session, one goal" names the
six fields (goal, inputs, done, stop, output, next trigger) and points to the handbook doc; §9 gains
two lines (DEC-14). `governance.md` gains one pointer to the catalogue; `roadmap.md` marks the EPIC.

### D-13 Reader-criteria text test
`tests/test_reader_criteria_text.py`, built like `tests/test_flow_delivery_text.py` over `skills/`,
`agents/` and `tests/features/` (`.md`, `.feature`), holds one phrase list per stage-2 task and
forbids each phrase in its file. Written at 2.1 with every list, failing; each task 2.1-2.6 clears
its own list:

| Task | File | Phrases |
|------|------|---------|
| 2.1 | `skills/guardrails/references/adversarial-reader.md` | "the owner confirms the criteria before drafting"; "A scheduled run does neither step"; "confirmed by the owner on DATE" |
| 2.2 | `tests/features/agents/adversarial-reader.feature` | "the confirmed criteria" |
| 2.3 | `skills/proposal-writing/SKILL.md` | "the owner confirms them before drafting" |
| 2.3 | `agents/proposal-writer.md`, `tests/features/agents/proposal-writer.feature` | "the criteria the owner confirmed"; "when none were confirmed"; "no confirmed criteria" |
| 2.4 | `skills/contract-practice/SKILL.md` | "which you propose and the owner confirms" |
| 2.4 | `tests/features/agents/lawyer.feature` | "drafts after the owner confirms them" |
| 2.5 | `skills/executive-communication/SKILL.md` | "confirms them before you draft"; "run gets neither" |
| 2.5 | `agents/sales-agent.md`, `tests/features/agents/sales-agent.feature` | "wait for the owner's confirmation"; "waits for the owner's confirmation"; "asks for no confirmation"; "no criteria confirmation" |
| 2.6 | `skills/meaningfy-voice/references/channels/linkedin.md` | "propose the criteria; the owner confirms" |

## Algorithm / approach

Stage 1 lands the catalogue and its test, then the `guardrails` rules with the offset, then the
cleanup. Stage 2 changes the reference first, then each profile home with its agent and feature,
then the living-spec scenarios hold. Stage 3 writes the doc against the catalogue.

### Examples

1. **A check cites an id.** lint-contract's registry row for a missing Review profile cites `SK-5`;
   the data test finds one `SK-5` entry with `source: inferred` and a `note`. A row citing `BU-1`
   fails review: the id is unassigned (open todo).
2. **An offer.** Asked for an offer, the agent takes `proposal-writing`'s profile criteria, drafts at
   once, a sceptical-buyer reader reads it, and the owner receives draft, criteria and report. The
   owner corrects a criterion; the draft is revised and read again, count restarted.
3. **A scheduled follow-up.** The close-day run drafts a follow-up, starts a busy-recipient reader,
   revises once, and writes the report into the run note; *Verification* says "read". Nothing is
   sent. If the reader cannot start, the draft is marked *unread* first in the note.

## Anti-patterns

| Don't | Do instead | Why |
|-------|------------|-----|
| Quote R1 in `token-economy.md` | Cite `R1` and link `guardrails` §1 | Single source (INV-2) |
| Invent BU-1 from context | Leave it unassigned, open todo | No invented substance |
| Add an "enforced" field | Leave it to lint-contract's registry | X-4 owns check levels |
| Lower `idle_reset_minutes` to 5 | Change §6's wording only | Resets while the cache is warm |
| Wait for criteria before drafting | Take them from the Review profile | R1 (DEC-10) |
| Skip the reader in a scheduled run | Start it; mark *unread* if it cannot start | R2 (DEC-11) |
| Trim unrelated `guardrails` text for bytes | Offset in touched text, else exception | core-lean owns size |

## Invariants

| Id | Invariant | Example (holds; breaks) | Write paths that can break it | Test |
|----|-----------|-------------------------|-------------------------------|------|
| INV-1 | Every catalogue id is unique, matches its family pattern, and every id cited by the doc resolves | `SK-5` once, `note` set; two `SK-5` rows, or the doc cites `SK-13` | create (new entry), update (id edited), replace (file rewritten), delete (entry removed while cited), bulk (many rows pasted), internal (doc citation added) | `tests/test_requirements_catalogue.py`, one case per path: duplicate (create, bulk), bad pattern (update), missing field (replace); stage 3: dangling citation (delete, internal) |
| INV-2 | The text of the meta principle, MP-1..MP-4, R1 and R2 lives only in `guardrails/SKILL.md` | doc says "R1 (guardrails §1)"; doc quotes R1's sentence | create (new doc or skill), update (doc edit), replace (doc rewritten), delete (rule removed from guardrails while ids remain), bulk (handbook pasted), internal (a skill's pointer grows into a copy) | create, update, replace (a skill gains the text): `tests/ownership.yaml` tripwire on the rule phrases; delete: the catalogue test's anchored MP/R case; bulk, internal (the doc gains the text): the stage-3 doc-phrase case of `tests/test_requirements_catalogue.py` |
| INV-3 | No piece that leaves the company is presented as ready without a reader report or the *unread* mark | offer handed over with report; scheduled draft in a note with no report and no mark | create (attended or unattended draft), update (revision), replace (corrected criteria), delete (none: a withdrawn draft is not presented), bulk (several drafts in one run), internal (no subagent can start) | create attended: `proposal-writer.feature`, `lawyer.feature`; create unattended: `sales-agent.feature` (scheduled run); update: `lawyer.feature` (read once more); replace: `proposal-writer.feature` (criterion corrected); bulk: `sales-agent.feature` (several drafts); internal: `adversarial-reader.feature` and `sales-agent.feature` (no reader starts); delete: none possible |

## Error matrix

| Failure mode | How it is detected | Expected handling | Fallback |
|--------------|-------------------|-------------------|----------|
| `guardrails` over 24,576 bytes | `make lint` `prose_budget` | Offset in touched text (D-5) | One `over_budget` entry citing this EPIC |
| `evidence-scope` landed first: two sentences in §5's four-eyes bullet, 235 bytes used | rebase conflict on the bullet; `prose_budget` | R2 keeps both sentences ("count progress from the work itself", "short closed questions"); re-offset | The same `over_budget` entry |
| Duplicate or malformed id | catalogue test | Fix the entry in the same stage | none needed |
| A living text still says compaction at a merge | inverted text test | Remove the passage | none needed |
| A profile home still waits for confirmation | `tests/test_reader_criteria_text.py` (D-13), naming file and phrase | Rewrite per D-7 | none needed |
| Guarded brief lines moved | `tests/test_generic_task_profiles.py` | Keep them in `adversarial-reader.md` only | none needed |
| OpenSpec strict validation fails | `make validate-spine` | Fix the delta header or SHALL line | none needed |

## Risks / Trade-offs

- **RISK-1** `guardrails` budget (likely, low) → D-5 fallback; core-lean shrinks it later.
- **RISK-2** `evidence-scope` edits the same §5 bullet R2 replaces and needs 235 of the 91 bytes
  (likely, medium) → second to land rebases, keeps its sentences, re-measures (D-5). Both changes
  edit `guardrails`, which `evaluate-catalogue` scores: land outside its tasks 2.5-4.2 window
  (the `evaluate-catalogue` row of `openspec/changes/evidence-scope/design.md`).
- **RISK-3** Inferred SK-5..SK-8 and BU-2/4/5 wrong (possible, medium: later EPICs cite them) →
  `source: inferred` plus `note`; owner supplies the original table (open todo).
- **RISK-4** One reader per scheduled sales draft costs tokens (certain, low) → one read per draft,
  at most two (§7); the owner may revert DEC-11.
- **RISK-5** Five living specs change at once (likely, medium) → full requirement text copied;
  strict validation each stage.
- **RISK-6** LARGE delays wave 2 (certain, medium) → stages land independently; F-11 split offered.

## Open Questions

None blocking; the owner's items are open todos in `tasks.md`.

## Delivery decisions

None yet.
