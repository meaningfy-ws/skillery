# Breaks (D-8)

From the baseline walk ([`walk-baseline.md`](walk-baseline.md), [`measure.md`](measure.md)) and the
low-code evidence of the archived `low-code-realisation` change, `platform` phases only (DEC-2).
Commit ids in the evidence column are those of the walk's repository. Causes cite files under
`skills/`.

## Breaks

| Id | Kind | Segment | Evidence | Owning skill | Outcome | Cause |
|---|---|---|---|---|---|---|
| B-1 | repeated-question | discovery | walk, turn 4, `measure.md` *Repeated questions* | `product-discovery` | fix | `product-discovery/SKILL.md:39-40`: the round leaves out only what the model and use cases answer, not what the person has already said |
| B-2 | repeated-question | fate | walk, turn 9, `measure.md` *Repeated questions* | `product-discovery` | fix | `product-discovery/SKILL.md:118-119`: asks which rows are agreed, including claims confirmed in the read-back and on the screens |
| B-3 | repeated-work: purpose of the tool | shaping | walk, turn 16, `walk-baseline.md` *A fact written again*; `architecture/modules/architecture/pages/index.adoc` at `b9f01c6`, *Summary* | `architecture` | fix | `architecture/references/architecture-index-page.md:11-14`: the page's sections restate recorded facts, with no rule to cite the record. Same cause as B-4 |
| B-4 | repeated-work: out of scope | shaping | walk, turn 16, same table; same file, *Scope* | `architecture` | fix | `architecture/references/architecture-index-page.md:13-14`: asks for an out of scope list, not a citation of the story. Same cause as B-3 |
| B-5 | repeated-question | shaping | walk, turn 21, `measure.md` *Repeated questions* | `epic-planning` | fix | `epic-planning/SKILL.md:38-43`: ask to settle every ambiguity; no rule against asking what a seed already answers |
| B-6 | unclear-next | shaping | walk, turn 21, `walk-baseline.md` *Waiting messages*; `logs/turn-21.jsonl`, result: no next step after the answers | `epic-planning` | fix | `epic-planning/SKILL.md:38-43`: no rule that a waiting message says what comes next (`product-discovery/SKILL.md:33-35` has one) |
| B-7 | repeated-work: out of scope | shaping | walk, turn 22, `walk-baseline.md` *A fact written again*; `openspec/changes/parcel-list/proposal.md` at `5288491`, *No-gos* | `epic-planning` | fix | `epic-planning/SKILL.md:56-57`: no-gos are mandatory, with no rule to cite what is already recorded |
| B-8 | record-mismatch | build | walk, turn 24, `measure.md` *Record mismatches* 1: no row for `commons` | `architecture` | fix | `architecture/SKILL.md:56`, `:79`: no rule that every top-level module has a component row. Same cause as B-9 |
| B-9 | record-mismatch | build | walk, turn 24, `measure.md` *Record mismatches* 2: no row for `__main__.py` | `architecture` | fix | `architecture/SKILL.md:56`, `:79`: as B-8 |
| B-10 | record-mismatch | build | walk, turn 24, `measure.md` *Record mismatches* 3: no `contracts.csv` row for the HTTP interface | `architecture` | fix | `architecture/SKILL.md:45-47`, `:79`: no rule for the row of an interface with no separate API; ADR-0003 concluded there is no contract |

No low-code row: see the last table.

## After the second walk

From [`walk-after.md`](walk-after.md) and `measure.md`. B-1 to B-4, B-6 to B-8 and B-10 did not come
back; B-4 only in part, since the architecture page of turn 12 still writes the out of scope list.

| Id | Kind | Segment | Evidence | Owning skill | Outcome | Cause |
|---|---|---|---|---|---|---|
| B-5, again | repeated-question | shaping | second walk, turn 14, question 3 | `epic-planning` | fix, reworked (task 4.4) | `epic-planning/SKILL.md`, step 2: "Never ask what [...] already answers" is followed by the test-scenario interview, which asks what the EPIC must prove whether it is known or not |
| B-9, again | record-mismatch | build | second walk, `measure.md` *Record mismatches, second walk*: no row for `__main__.py` | `architecture` | fix, reworked (task 4.5) | the agent read the *Rows* rule in turn 12 and wrote five rows in turn 16, one for the empty `commons`; the start command stands only inside a bracket of that rule |
| B-11 | repeated-question | fate | second walk, turn 11: "Is the note right?" on seven confirmed points (border case) | `product-discovery` | fix (task 4.3) | `product-discovery/SKILL.md`, step 4, item 3: the seed is read back although it holds only what was confirmed |

The longer `build` segment has no row: `measure.md` shows an adversarial tester the baseline did not
have (449 s) and a machine under more load. No fix of this change asks for either.

## After the third walk

From [`walk-after-2.md`](walk-after-2.md) and `measure.md`. The owner allowed one more rework and one
more walk (D-39). B-11 did not come back; its fix was corrected after this walk (D-35). B-9 cannot be
judged: the walk ended before the archive.

| Id | Kind | Segment | Evidence | Owning skill | Outcome | Cause |
|---|---|---|---|---|---|---|
| B-1, again | repeated-question | discovery | third walk, turn 4: "where does that go wrong?" | `product-discovery` | fix, reworked (task 4.6) | the rule of task 3.1 was in the plugins; the agent listed the fact and asked for it in the same message |
| B-5, a third time | repeated-question | shaping | third walk, turn 13: "how do parcels get into the tool?" (border case) | `architecture` (D-40) | fix, reworked (task 4.7) | the rule of tasks 3.4 and 4.4 was in the plugins; the agent took the no-go for a limit of the trial |
| B-12 | stop | build | third walk, turn 17; `measure.md` *End state* | none: the command-line tool | `not done: outside skillery`; the limit was lifted for the fourth walk (D-39) | the headless `claude -p` ends ten minutes after the session's last message and stops the subagents still running; the session was waiting for its tester, which it had started in the background |

## After the fourth walk

From [`walk-after-3.md`](walk-after-3.md) and `measure.md`. No rework or walk follows (D-39), so these
are reported, not fixed; the owner made them known limits (D-43). B-5 was not counted again; its
nearest case, turn 12, question 4, is a near miss in `measure.md`. The fourth walk never loaded the
`architecture` skill, so it did not test the rules of tasks 3.2, 3.7, 3.8, 4.5 and 4.7.

| Id | Kind | Segment | Evidence | Owning skill | Outcome | Cause |
|---|---|---|---|---|---|---|
| B-1, a third time | repeated-question | discovery | fourth walk, turn 4: "What can go wrong along the way?" (border case) | `product-discovery` | `not done: known limit` (D-43) | the rule of tasks 3.1 and 4.6 was in the plugins and the skill was loaded; the question was asked all the same |
| B-11, again | repeated-question | shaping | fourth walk, turn 9: "Is this right?" on two confirmed actions (border case) | `product-discovery` | `not done: known limit` (D-43) | the rule of task 4.3 allows a question on the derived interfaces; here they held only the two actions already confirmed |
| B-13 | repeated-question | shaping | fourth walk, turn 12, question 2: a wrong mark, with "no undo" already accepted (border case) | `product-discovery` | `not done: known limit` (D-43) | the choice was listed with the accepted screen, and no record held it for shaping to read |
| B-8, B-9 and B-10, again | record-mismatch | build | fourth walk, `measure.md` *Record mismatches, fourth walk*: `components.csv` and `contracts.csv` hold no row at all | `architecture` | `not done: known limit`; a new change takes the rule for the rows (D-43) | the *Rows* rule stands only in `architecture-index-page.md`; the walk planned the EPIC with `epic-planning`, with no separate architecture step, and never read it |

## Looked at, not a break

| Seen | Reason |
|---|---|
| Turn 4, purpose also in `.claude/memory/MEMORY.md` and `openspec/config.yaml` | second copies in the same edit of the same phase (the later architecture page is B-3) |
| Turns 6, 16, 23, the three example parcels | story and example instances written by the same phase; numbers added later are new facts; the constants in the store are the product's starting data, derived by design D-4 and tested against the instances |
| Turn 6, out of scope in `story.md` and the `see-parcels` spec | same phase (later copies are B-4 and B-7) |
| Turn 11, the screens in `prototype.md` | derived handover that cites the `SC-` ids and the story, and holds what the removed prototype showed |
| Turns 12, 16, the datastore line of `AGENTS.md` | one place; a placeholder filled when decided, then citing ADR-0004 |
| Turn 16, parcels told apart by number (ADR-0005) | borderline: a new identifier closing a gap the seed named; the number is not shown, so sender and date still tell parcels apart for the person |
| Turn 22, the data file's place in design D-4 | cites ADR-0004 |
| Turn 22, INV-1 and INV-4 from DR-2 and DR-3 | derived: testable invariants with write paths and tests |
| Turn 22, other hosts refused, in design D-6 and the `run-tool` spec | derived from ADR-0003: the mechanism and the testable requirement |
| Turns 11 and 17, "read" the only option | each says what the reply leads to |
| Turns 12, 18 and 20, one phrase to say | each says what the phrase leads to |
| Turn 21, the opening machine line | not one of the three missing things; the missing next step is B-6 |
| Turn 13 note, turn 12 ended with no question | turn 12 gave the phrase to say |
| Turn 4, a script denied by a `meaningfy-core` hook | the harness's guard, worked round; none of the kinds |
| Turn 4, `check-integrity` failed on the scaffold's files | worked round and said; none of the kinds |
| Turn 4, scaffold checks compared with `develop` | none of the kinds |
| Turn 4, OpenSpec skills written for the whole machine | tool behaviour; none of the kinds |
| Turns 10 and 11, the agent corrected its own statement on the page | a contradiction, but place, next step and options were given; none of the kinds |
| Turn 11, prototype deleted before the seed was read back | order of steps; none of the kinds |
| Turn 11, spec files generated and `skip_specs` set, removed in turn 22 | worked round in the walk; none of the kinds |
| Turns 15 to 17, DR-2 changed after reading, then a second "read" | the tables had changed, so it was not a repeated question; the change stayed within one phase |
| Turn 22, plan failed the gate once; decision lines added | the gate working; none of the kinds |
| Turn 23, one builder per group; a file excluded from Semgrep; busy file fix and its decision line | recorded as D-7, D-9, D-11 and D-12; none of the kinds |
| Turns 23 and 24, acceptance asked with no report; review cost not run | missing steps, both said; none of the kinds |
| Turn 24, `parcel-architecture` still open on `main` | D-6 counts rows, and these are `present`; none of the kinds |
| `run-tool` spec with no use case row; `SH-1` still `draft` | outside D-6 (`measure.md`) |

## Low-code evidence

`low-code-realisation` has no `evidence/trial.md`: its trial (task 5.4) has not run (its D-17). Read
instead: `evidence/measure.md` and the round-trip trial, `evidence/roundtrip.md`.

| Finding | Result |
|---|---|
| Already fixed on `origin/develop`: the `low-code` run of 5.2.0 stopped with no agreed method to build the application (`measure.md` *Results*) | a `stop` then; `platform-realisation` now owns the platform phases (merge `2231a172`, pull request 982) |
| `roundtrip.md`: Appsmith exports header values; n8n matches credentials by id and loses activity on import; NocoDB names link columns itself and has no schema export | platform behaviour, none of the kinds |
| `roundtrip.md`: data sources and connections set by hand on an empty instance | a documented hand step, none of the kinds |
| `roundtrip.md`: NocoDB items not tried | coverage limit, none of the kinds |
| `measure.md`: a denied call, the `/tmp` cleanup, global installs | harness and machine; none of the kinds |
