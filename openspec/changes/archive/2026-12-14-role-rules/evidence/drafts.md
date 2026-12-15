# Drafts (task 1.17): not posted

Nothing here leaves the repository before the owner's yes. Each draft is posted as written,
or as the owner changes it. PR numbers and the release are filled in when posted.

## 1. Issue: switch the spawn and bypass rules from warn to deny

**Title:** navigator: switch spawn-model and sandbox-bypass from warn to deny

**Kind:** change to the development method (the navigator mod, the role inventory)

**The job, in one sentence:** once one delivered EPIC shows the two role rules warn rarely enough,
set their mode to `deny`, so a spawn without a model and a bypass outside the role's families are
refused instead of only noted.

**Why it waits:** `role-rules` turned the rules on in mode `warn` (D-10 of `agent-runtime`; the
switch is out of that EPIC's scope). A replay over 600 past sessions, before the rules were on,
gave 401 `spawn-model` and 31 `sandbox-bypass` warnings in 2,016 calls
(`openspec/changes/role-rules/evidence/role-rules-replay.md`). Those sessions predate the rules
and the fork-reason line, so they do not measure behaviour with the rules on.

**The measure:** switch only after one delivered EPIC of at least 20 spawns in which the warnings
of the two rules stay under 5 % of its spawns (`agent-runtime` D-10). Count with
`skills/session-retrospective/scripts/agent_audit.py agents` over that EPIC's sessions: its last
line counts only `spawn-model` and `sandbox-bypass` markers, not the inventory notes
(`role-rules` D-14).

**The change when the measure holds:**
- `skills/guardrails/assets/role-inventory.json`: `modes` becomes
  `{"spawn-model": "deny", "sandbox-bypass": "deny"}`.
- The two `hooks.yaml` intents and `docs/environment/navigator.md` say deny.
- One CHANGELOG line for the installer.

**Undo:** set the two modes back to `warn`.

## 2. Closing note for #327

`role-rules` (PR <n>, released in <version>) enforces the hard rows of the role inventory that
`agent-runtime` shipped. The navigator hook now reads `role-inventory.json` (shipped in the
bundle's `data/`, replaceable per repository only in a known role's `deny_commands`). It runs four
rules: inventory notes; denied commands for subagents, with the pattern kill always denied; a
warning on a spawn with no model; and a warning on a sandbox bypass outside the role's command
families. A replay over 600 past sessions set the families before the rules were turned on.

Still open, tracked in <switch issue>: the spawn and bypass rules warn and do not deny yet.
The switch waits for the measure in that issue.

Proposed: close.

## 3. Closing note for #441

`role-rules` (PR <n>, released in <version>) closes the wrapper gap. A subagent's denied command
is now denied under every wrapper the shell reader knows (`timeout`, `env`, `nice`, `sudo`,
`bash -c` and `zsh -c`, groups, `$( )` and more), checked as a property in the navigator's tests.
When a command is nested too deep to read whole, the raw text is matched too, so a nested
`pkill -f` is still denied. The rule texts now reach the model: a deny carries the rule's text and
any inventory notes, and an allowed call carries warnings and notes as context, which the hook
dropped before. Rules reaching subagents at their start is `agent-runtime`'s rules-first hook.

Still open: the spawn and bypass rules warn and do not deny yet (<switch issue>).

Proposed: close.

## 4. Closing note for #446

`role-rules` (PR <n>, released in <version>) adds the spawn-model rule. A spawn of an agent whose
role asks for a model, or of an agent no role lists (such as `general-purpose`), that passes no
model gets a warning; `model: inherit` counts as no model. A fork needs a `fork-reason:` line,
which `guardrails` now asks for. The model per role is the role inventory's, from `agent-runtime`.

Still open: the rule warns and does not deny yet. The switch waits for one delivered EPIC of at
least 20 spawns with warnings under 5 % (<switch issue>).

Proposed: close.

## 5. Upstream issue in meaningfy-ws/rdf-persistence (stage 2, D-28)

Title: `test-control pulls all of rdf-persistence`

Why: a project that wants only the run queue and the testmon selection installs
`rdf-persistence-test-control`, which depends on `rdf-persistence==<same version>` and through it
`linkml-runtime==1.12.1`. A project that pins an older `linkml` (`click<8.2`) cannot resolve. Seen
in skillery's `project-setup --test-queue` profile, now fixed there by moving its `linkml` pin.

Ask: can `rdf_persistence_test_control` drop the `rdf-persistence` dependency, or move it to an
extra, if the queue and the selection do not import it? If they do, which modules need it?

Trace: skillery `role-rules` D-28.
