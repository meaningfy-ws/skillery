# Stage 1 start checks (task 1.1, 2026-12-05)

Branch `feature/gttp-stage-1-reader`, off `develop` 495d371 (PR #416 merged).

| Check | Found | Holds |
|---|---|---|
| `guardrails` description, lint count | 681 | yes |
| `guardrails` prose (`_prose_size`: body, `references/`) | 14,087 + 5,834 = **19,921 bytes** (starting size, D-41) | yes |
| `activity-tools.md` rows *Read a file or a range*, *Search text* | `Read`; `Grep`, `Glob` | yes (D-35) |
| `subagent-reports.md`, *reviewing* row | "findings by severity … ; a verdict" (line 31) | yes |
| `generic-writing.md`, three `gap → D` rows | `VAL` (line 7), `ADQ` (24), `ROB` (25) | yes |
| Inventory's last id | `CHK-158` | yes |
| Pointer lines | `proposal-writing`, `contract-practice` `VER, RSK`; `meaningfy-voice` `CLR`; `executive-communication` `VAL, CLR` | yes |
| `test-strategy` SKILL.md lines 33–34, 76–77 | the `VAL` gap sentence; the two "none yet (a gap)" cells | yes |
| `meaningfy-voice` channel pointer, line 26 | "LinkedIn, blog, offer and internal message have no channel profile yet" | yes |
| Agents of D-5 | `lawyer` scope `Agent(Explore, checker, meaningfy-building:checker)`, lines 55–56 name it; `proposal-writer` `[Read, Grep, Glob, Write, Skill]`, `delegated`; `sales-agent` no `Agent`, `scheduled` | yes |
| `model-matrix.json`, `cold-reader` | `sonnet` | yes |
| `session_digest.py` | present | yes |
| `docs/future-features.md` row *Content creation and voice channel profiles* | present (UC-W24) | yes |
| Use cases UC-W7, UC-W8, UC-W16, UC-W24 | present | yes |
| RISK-15: `commercial-portfolio` changed `proposal-writing` on `develop`? | No: last change is lean-skills stage 5 (e082a0f) | this EPIC lands first |

No line of D-40 failed; the PLAN needs no fix.

## After task 1.5 (D-41)

| Item | Measured | Ceiling |
|---|---|---|
| `guardrails` prose (`_prose_size`) | 14,318 + 9,535 = **23,853 bytes** | budget 24,576 |
| Growth | **+3,932 bytes** | 4,460 |
| `references/adversarial-reader.md` | 3,594 bytes | 3,900 |
| § 5 pointer line | about 234 bytes | 300 |
| *reviewing* exception | about 70 bytes | 200 |
| Each *Agents* cell addition | 20 bytes | 60 |
| Description (lint count) | 687 | 687 |
