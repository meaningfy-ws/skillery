---
kind: rule
id: P-0016
type: procedure
strength: default
status: active
scope:
  - activity:delivery
when: an EPIC with a gated PLAN is ready to build
do: hand its delivery to the repository's lead bot instead of building it in the main session
because: the owner executes with the bot
source: 2026-12-20 'Remember that you execute with the bot so delegate'
added: 2026-12-20
approved: 2026-12-20
last_confirmed: 2026-12-20
private: false
---
