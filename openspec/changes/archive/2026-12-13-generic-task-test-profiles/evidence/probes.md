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

## meaningfy-voice (stage 2)

Probes added in `tests/trigger_probes.yaml`:

| Probe | Expect | Near-miss of |
|---|---|---|
| "write a LinkedIn post announcing our new SHACL validation service" | `meaningfy-voice` | none |
| "write a blog-style explanation of how SHACL validation works" | `explanatory-writing` | `meaningfy-voice` |

Description, 518 to 646 characters by the lint's count (`len()` of the parsed frontmatter value)
for the candidate D-59 measured; the shipped text is the 186-character cut of
[D-64](../design.md#d-64), the *Shipped* row.

| | Text |
|---|---|
| Before | `The Meaningfy company voice profile — British English, no em dash, plain current vocabulary, honest and direct, the SMILE values, and the register rule (teach, decide, bind). Use when a skill names `meaningfy-voice`, or when produced prose must sound like Meaningfy. Trigger on "write this in the Meaningfy voice", "is this on-voice", "which register applies", "check the tone against our voice". Holds the profile only; for message structure use executive-communication, for explanatory craft use explanatory-writing.` |
| Shipped (D-64) | `The Meaningfy voice profile, British English and no em dash, with its profiles for LinkedIn posts and blog articles. Trigger on "write a LinkedIn post for Meaningfy", "is this on-voice".` |
| Candidate (D-59) | `The Meaningfy company voice profile — British English, no em dash, plain current vocabulary, honest and direct, the SMILE values, the register rule (teach, decide, bind) — and its channel profiles, LinkedIn posts and blog articles under Meaningfy's name included. Use when a skill names `meaningfy-voice`, when prose must sound like Meaningfy, or for a LinkedIn post or blog article for Meaningfy. Trigger on "write a LinkedIn post announcing our new service", "is this on-voice", "which register applies". Holds the profile only; for message structure use executive-communication, for explanatory craft (how something works) explanatory-writing.` |

Dropped: "write this in the Meaningfy voice" and "check the tone against our voice".

The behavioural run is in `inputs/evidence/triggers-meaningfy-voice.md`.
