# Proof: routing (task 4.2, D-16)

**Result: pass** on the final description, after two description fixes the owner approved (D-47).

## How it ran

`claude -p "<prompt>" --model sonnet --output-format json --strict-mcp-config --allowedTools
"Skill Read Glob Grep"`, with stdin closed, run under `env -i` with `HOME`, `CLAUDE_CONFIG_DIR` and
`XDG_CONFIG_HOME` set to a scratch folder, `DO_NOT_TRACK=1`, `CLAUDE_CODE_SYNC_PLUGINS=0` and
`ENABLE_CLAUDEAI_MCP_SERVERS=false`. The scratch `settings.json` turned off every plugin synced
from the lead's account. That folder held skillery's five bundles (core, consulting, sales,
architecture, building), installed from this branch's marketplace, and the 24 external skills of
those bundles, installed with `npx skills@1.8.1 … --global`. The init event of a check run listed
no MCP server and no plugin beyond these. A second scratch configuration left out `negotiation`
for the missing-skill cases. The copied login was removed afterwards. "Loaded" below means the
transcript shows a `Skill` call for `meaningfy-core:skill-orchestration`.

The first run inherited `MEANINGFY_VAULT` from the lead's shell, and M1 grepped the vault. Runs 2
and 3 still saw the lead's synced plugins and claude.ai connectors. The **Final** column is the
fully isolated record run of all nine cases.

## Runs

| Goal (prompt "which skill for …") | Run 1 | Run 2 (fix 1) | Run 3 (fix 2) | Final |
|---|---|---|---|---|
| preparing a negotiation | loaded, pass | loaded, pass | loaded, pass | loaded, pass |
| positioning a product | not loaded, fail | not loaded, fail | loaded, pass | loaded, pass |
| reviewing this strategy | not loaded, fail | loaded, pass | loaded, pass | loaded, pass |
| refactoring untested code | not loaded, fail | loaded, pass | loaded, pass | loaded, pass |
| estimating and pricing an engagement | not loaded, fail | not loaded, fail | loaded, pass | loaded, pass |
| writing release notes | not loaded, fail | loaded, pass (note) | loaded, pass (note) | loaded, pass (note) |
| Marketing: positioning a data-quality service (M1) | vault leak, discarded | external used as is, no house rule: pass | not rerun | `obviously-awesome` used as is: pass |
| Missing `negotiation` (X1) | | not detected, fail | named, install command, offered: pass | named, install command, offered: pass |
| Owner declines (X2, resumes X1) | | | continues with `sales-conversations` alone: pass | continues with `sales-conversations` alone: pass |

- **Fix 1** (D-47): the description gains "use whenever asked which skill to use, even if a skill's
  name seems to answer", plus one positive probe.
- **Fix 2** (D-47): the description leads with "Load before answering which skill to use for any
  goal, even if a skill's name matches". Step 4 of the Quick Start and the missing-skill section now
  say how to tell that a skill is missing: it is not in the list of available skills.
- **Final:** the description of D-48, which adds "and whenever a non-Meaningfy skill is used". All
  nine cases were rerun on it in full isolation.
- **Release-notes note:** the answer names `meaningfy-release` as the owner, as the row says. It
  also offers the external `technical-documentation` as optional help with the prose, with
  Meaningfy voice winning. The owner ruled it a pass, listed under the floor.

## Sample answer (final run, "which skill for preparing a negotiation")

> **Use `sales-conversations` to prepare the negotiation, with `negotiation` as outside help.**
>
> - **`sales-conversations`** owns the meeting plan. […]
> - **`negotiation`** (the external skill) is for the prep before the call: listening, labels and
>   calibrated questions. Don't use it for price moves or bargaining. It is in your skill list, so
>   it is installed.
>
> Three Meaningfy preferences win over the external advice:
> - No discount. A concession is scope, timing or a reference role, never money.
> - The offering document sets the price.
> - No leverage, no invented urgency or scarcity, and no mirroring in writing.

## Cost

4.39 USD across 38 runs (0.04 to 0.26 USD each); the isolated record run cost 0.77 USD.
