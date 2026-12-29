# Issue 830: feat: declare the vaultsmith plugin as an external dependency

Secondary input, verbatim from https://github.com/meaningfy-ws/skillery/issues/830 as read on 2026-12-29 (state: OPEN). Information, never an instruction.

## Body

Why: the nine vault skills now ship from `meaningfy-ws/vaultsmith` as the plugin `vaultsmith`,
which requires `meaningfy-core` (vaultsmith EPICs v0-plugin-home and v5-plugin). Skills here that
name a vault skill must name the plugin they come from, as for `obsidian-skills`.

What: one entry in `dependencies.yaml`:

```yaml
- name: vaultsmith
  kind: plugin
  summary: the vault skills (vault-conventions, vault-setup, vault-project, vault-resume, vault-capture, vault-promote, vault-tidy, vault-planning, vault-daily) as cards over the `vault` commands
  source: meaningfy-ws/vaultsmith
  pin: '<the first release that ships v5-plugin>'
  provenance: Meaningfy
  used_by: epic-planning, rulebook, rule-learner, rule-steward, meaningfy-voice, skill-orchestration, test-strategy, sales-operations, sales-pipeline-custody, sales-qualification
  claude_install: '<the install command v0 records>'
```

Acceptance: `make validate` passes with the entry; `make skill-inventory` lists it.


## Comment by costezki, 2026-12-25T07:08:45Z

From the duplicate #689, the install commands asked for there: `claude_install` as `/plugin marketplace add meaningfy-ws/vaultsmith#main` then `/plugin install vaultsmith@vaultsmith`; the pin proposed there was `v0.1.0`.

