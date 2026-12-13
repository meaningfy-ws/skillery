# Design: lead economy

> Derives from: EPIC `lead-economy` ([`proposal.md`](proposal.md)), `DEC-1` to `DEC-6`. SMALL:
> one stage, one PR. Text and data only: the lint `agent_model_matrix` ties agent and role models;
> the navigator (`mods/navigator/lib/hygiene.ts`) reads `compact_offer_tokens` and holds no number.

## D-1 The rule in guardrails §5 (DEC-1, DEC-4)

A new bullet right after **Model — decided for every spawn**:

> **The lead's model follows the appetite.** The main session's model is chosen when it starts,
> never switched mid-way (§6): **sonnet** leads TINY, SMALL and MEDIUM work, shaping and delivery
> alike; **opus** leads LARGE-and-up planning (the `planner` role) and any session started for a
> hard call. The inventory's `lead` row is the default. A sonnet lead that meets a **hard call**
> spawns one `general-purpose` subagent with `model: opus` and a fresh brief for that judgement,
> then records the decision itself. A hard call: a decision the PLAN gives no recommendation for,
> a possible re-shape, or a HIGH or CRITICAL impact result.

`epic-delivery` *The team*: one clause, "its model per appetite is guardrails §5's".
`references/team-and-briefs.md`: a Lead row (`team-lead` agent, declared sonnet, per §5). The
Architect row changes from "Declared (opus)" to "Declared (sonnet)".

## D-2 Data (DEC-2, DEC-3)

- `session-thresholds.json`: `"compact_offer_tokens": 100000`; no other key changes.
- `role-inventory.json`: `roles.lead.model` becomes `"sonnet"`; `roles.planner` stays `"opus"`.
- The seven agents of DEC-2: `model: opus` becomes `model: sonnet`; no other line changes.

## D-3 Hand-over Prompt (DEC-5)

`epic-delivery/assets/templates/handover.md`, *Prompt*: the placeholder starts with
`Start on <sonnet|opus> (guardrails §5).`

## D-4 Deltas, sibling, Gherkin

- `specs/subagent-dispatch`: ADDED *The lead's model follows the appetite*; MODIFIED *…cheapest
  that fit* and *…thresholds are data*. `specs/session-navigation`: MODIFIED *The navigator warns
  in tokens*.
- `workflow-engine` (active) also modifies that last requirement. Its delta's number becomes
  100 000 in this PR, so whichever change archives second, the truth reads 100 000.
- `tests/features/agents/team-lead.feature`, *The lead on sonnet hands a hard call up and names
  the next model*, written at planning. The six other agents only change their default model, and
  the lint proves it.

## Worked example

A SMALL EPIC's stage 1 merges. The note's Prompt reads `Start on sonnet (guardrails §5). Act as
the team lead. Deliver stage 2 …`. The person starts `claude --agent team-lead`, now on sonnet.
After task 2.2's commit the context reads 104 000 tokens, a safe point, so the navigator offers
`104 000 tokens — compact at a safe point`. Then `impact` on task 2.3's symbol returns HIGH: the
lead spawns `general-purpose`, `model: opus`, with the symbol, the impact lines and the PLAN's
task. It takes back "split into 2.3a and 2.3b" and records it as `D-1`.

## Anti-patterns

| Don't | Do instead | Why |
|---|---|---|
| Write `100000` or "100k" into a skill text | name `compact_offer_tokens` | INV-1: one home; the number drifts otherwise |
| Restate the model-per-appetite table in `epic-delivery` | point to guardrails §5 | DEC-1: one owner |
| Tell the lead to `/model opus` mid-session | spawn the opus subagent (D-1) | resets the cache (§6); DEC-4 |
| Edit any other line of the seven agents | change `model:` only | a behaviour change outside DEC-2 |

## Error matrix

| Failure | Detected by | Response | Fallback |
|---|---|---|---|
| A lead agent left on `opus` | `make lint` (`agent_model_matrix`) | fix its `model:` | none needed |
| `100000` restated in a skill | T-1 | replace with the key name | none |
| CLI reports no token count | navigator | uses `compact_offer_context_percent` (50) | unchanged |
| LARGE delivery started as `--agent team-lead` | the Prompt names `opus` | start a main session on Opus | the hard-call subagent |
| SMALL shaping started as `--agent epic-planner` | runs on Opus (planner stays) | accepted (no-go); §5 says start on sonnet | none |
| Hard-call spawn without a model | the PreToolUse hook refuses | pass `model: opus` | none |
| `workflow-engine` archives after this | its delta replaces the requirement | its number is already 100 000 (D-4) | re-check at its archive |

## Invariants

| Invariant | Create | Update | Replace | Delete | Bulk or import | Internal |
|---|---|---|---|---|---|---|
| INV-1: the compaction number is written only in `session-thresholds.json` | a new skill text with `100000`: T-1 | a skill edit restating it: T-1 | n/a, texts are edited | key removed: T-1 asserts it exists | `make bundles` symlinks, adds no text: T-1 scans `skills/` | navigator reads it: `hygiene.test.ts` |
| INV-2: each lead agent's `model:` equals the `lead` role's | new lead agent: `agent_model_matrix` | agent or inventory edit: lint + T-1 | n/a, edited not replaced | agent removed: the lint's agents list check | symlinked by `make bundles`, no copy | none |
| INV-3: §5 owns the lead rule; epic-delivery points | n/a | either text edited: T-1 | n/a | bullet deleted: T-1 | n/a | none |

T-1 is `tests/test_lead_economy_text.py`: `test_threshold_number_lives_in_data`,
`test_lead_role_on_sonnet_planner_on_opus`, `test_lead_rule_owned_by_guardrails`,
`test_handover_prompt_names_model`.

## Risks

| Id | Risk | L / I | Response |
|---|---|---|---|
| RISK-1 | a sonnet lead misjudges an unforeseen decision | M / M | D-1 hard call; checker at MEDIUM |
| RISK-2 | the person ignores the Prompt's model | M / L | accepted; DEC-6 measures it |
| RISK-3 | other lead agents do worse on sonnet | L-M / M | accepted by the owner (round 1, Q2); D-1 applies |
| RISK-4 | compacting at 100k drops detail | L / L | accepted: safe points only, with a focus line |

## Delivery decisions

- **D-1** (F-3, Critical): the §5 bullet took guardrails over its prose budget (25226 > 24576
  bytes). Fix: tighten the bullet and drop *How to automate it*, which restates the *Enforced by*
  lines of §1 and §2. Same rule, fewer words.
- **D-2**: stage 1 merged under `merge-on: local-gates; ci-lanes: partial` (P-0009), overriding
  "merge only on green CI" (#415); PR #498, gates on 66423194.
- Under the floor: F-2, T-1 matched "100K clients" (now case-sensitive, `lead-fixed`).
- Review pass (L2+L3, 7 findings, 0 Critical). Applied as the lead's docs upkeep: W1, the stale
  "(Opus; type `lead`)" in `docs/practice/ai-coding/build-lifecycle.md`; S7, the CHANGELOG
  wording "a new main session on Opus". Under the floor: W2 (the `sonnet leads` scan cannot see a
  restated table), W3 (a missing lead agent is skipped, not failed), W4 (the bullet's triggers are
  not asserted), S5, S6, S8 (the truth specs read 150000 until the 2.1 sync).

## Tests moved

None. The spec's `150000` search becomes `100000`, proved by T-1 in `make validate` in CI.
`hygiene.test.ts` keeps its injected 150000 fixture and still tests the logic in the navigator lane.
