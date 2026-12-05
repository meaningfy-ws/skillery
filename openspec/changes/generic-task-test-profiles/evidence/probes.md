# Trigger probes and descriptions (D-12, task 1.6)

Probes in `tests/trigger_probes.yaml` are advisory: the lint checks only that `expect` names a real
skill. `guardrails`' new trigger has no behavioural run (RISK-17, accepted by the owner, Q-21).

## guardrails (stage 1)

Probes added:

| Probe | Expect | Near-miss of |
|---|---|---|
| "brief a reader subagent to attack this draft against its criteria" | `guardrails` | none |
| "have a cold reader test this installation manual" | `technical-writing` | `guardrails` |

Description, 681 to 687 characters by the lint's `description_length_report` (D-23). Changed
parts only; the rest is identical.

| | Text |
|---|---|
| Before | `... subagent dispatch (when to spawn, the brief, the model, the report back, the second check), ... Trigger on "add guardrails", "is this agent step safe", "bound this agent's decisions", ..., "should I compact or clear now", "keep the context small".` |
| After | `... subagent dispatch (when to spawn, the brief, the model, the report back, the second check, the adversarial reader), ... Trigger on "add guardrails", "bound this agent's decisions", ..., "should I compact or clear now", "have a reader attack this draft".` |

Dropped: "is this agent step safe" and "keep the context small" (no probe uses them).
