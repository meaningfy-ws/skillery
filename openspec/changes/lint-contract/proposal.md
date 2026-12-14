<!-- STATUS 2026-12-15: SLICED, not shaped (roadmap: docs/development/roadmap.md). Shape it in a
     fresh session from "Open for shaping". Seeds: ../economy-rules/inputs/. -->

# EPIC: lint-contract — the linter meets its own standard

**Starts after:** `economy-rules` archived

Golden-thread parents: the handbook's "Requirements for the linter and quality checks" (LI-1 to
LI-10) and "The deterministic linter" (`../economy-rules/inputs/seeds/`), audit finding F-8.

## Appetite

**MEDIUM** (provisional). One new capability, a check contract and its harness, with the existing
lint moved onto it only as far as the contract needs.

## Why

The next four EPICs each add checks (types, workflow fields, agent schema, dependencies). Today the
lint is one 2,131-line file whose checks cite no requirement, print text only, and are not proven to
fail: it reports full trigger-probe coverage while six skills have no probe (F-8). New checks added
the old way would multiply that.

## Solution outline

Outcome: every check is a registered unit that cites a requirement id, declares its level and is
proven both ways; one run gives JSON that CI, the anatomy view and future audits read.

1. A check registry: id, requirement id (from `economy-rules`), blocking or advisory, and for an
   advisory check an owner and a date to become blocking or be dropped (LI-2, LI-4).
2. JSON output beside today's report (LI-7); failure messages name the file, the rule and the fix.
3. A fixture pair per check, one passing and one failing; a check without a failing fixture does not
   ship (LI-3). The first failing fixture is the probe-coverage false report (F-8).
4. Deterministic, local, seconds (LI-1, LI-8); quality checks keep no rule text (LI-9).

## Key decisions

- **DEC-1** Requirement checks land with their own EPICs, one requirement one check (LI-5); this EPIC
  ships the contract, not the type, workflow, agent or dependency checks.

## Rabbit-holes

- Rewriting `lint.py` wholesale. Move a check only when the contract needs it.

## No-gos

- No new requirement checks beyond the probe-coverage fix.
- No model call or network in any check.

## Open for shaping

- Do all ~90 existing checks get a requirement id and fixtures now, or only when next touched (with
  an advisory listing the untagged ones)?
- JSON schema of the output: one file per run, or per layer (schema, type, dependency)?
- Is the lint a core asset that projects run (CO-3 "core ships the tooling"), or Skillery-only?

---

## What Changes

- `tools/repo_lint/`: registry, JSON output, fixtures under `tests/`.
- `tests/trigger_probes.yaml` coverage check fixed.

## Capabilities

### New Capabilities

- `lint-contract`: how a catalogue check is declared, proven and reported.

### Modified Capabilities

None known before shaping.

## Impact

Skillery tooling and CI; every later EPIC's checks.
