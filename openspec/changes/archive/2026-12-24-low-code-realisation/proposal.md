# EPIC: Low-code realisation

**Parents:** seeds `inputs/seeds/2026-12-24-owner-seeds.md`; failure case `inputs/failure-case.md` F-4, F-5; `openspec/changes/archive/2026-12-24-development-styles/proposal.md#key-decisions` DEC-5
**Starts after:** none. Edits the same files as `one-session-discovery` (`development-style`): the second to land rebases.

## Why

A repository can be recorded as `low-code` since 5.2.0, but the work stops after discovery: platform
setup, build and operation have no owner (F-4). Today everything on Appsmith, NocoDB and n8n is done
by hand, and git does not hold what runs there (F-5). The owner wants low-code cycles that are faster
than engineered ones, usable by a colleague with minimal technical skill.

## Appetite

VERY LARGE: a new skill, a state tool for three platforms, a proof against running instances,
changes to the style's phases, a user page and a measured trial. Delivered in stages.

## Kind

general: a change to the method and its assets, with the tool they need.

## Solution outline

- A person and the agent build an application on Appsmith, NocoDB and n8n that the organisation
  runs: one data set in NocoDB, screens in Appsmith, processes in n8n.
- After every change, git holds files that recreate the application on empty instances.
- A change is safe: secrets never enter git, and a live target is changed only on the person's yes.
- At every point where the agent waits, the person sees where they are, what is done, what is next
  and the options.
- Setup, build and operation of the platform, and the n8n workflow prototype, have an owning skill.
- A short page tells a new user what to say first.
- The time and the operations of a low-code cycle are measured against the engineered cycle.

What each platform can export and load back is proven first; anything git cannot recreate is named to
the person, never claimed.

## Success measure

Inputs: one neutral trial case, written before the build. Baseline: the same case on release 5.2.0
through the engineered lifecycle; on 5.2.0 the low-code lifecycle stops at platform setup. Measured
from the first message to a demonstrated running application: elapsed time and number of operations,
each on both lifecycles. Passed when low-code is lower on both and the application is recreated from
git on empty instances. Not used to reach it: a case changed after the baseline, help beyond the
skills, or work done before the clock starts.

## Demo

The owner asks for the trial application in a fresh `low-code` repository, sees at each stop where
the work stands, sees it run on the platforms, then sees it recreated from git on empty instances.

## Key decisions

- **DEC-1** The platform is Appsmith, NocoDB and n8n; one skill, `platform-realisation`, owns setup, build and operation on them, with one reference per platform. Because: the owner named them and they are built together. So: no other platform and no platform knowledge in another skill.
- **DEC-2** Git holds the latest platform state as files that load back: the structure and configuration of all three, and demo data made from the model's example instances. Live business data and secret values are never in git. Because: the invariant asks to recreate the application, and data and secrets in git cannot be taken back. So: connections are listed by name, and the person supplies their secrets when recreating. Not: database dumps in git; they carry people's data and secrets.
- **DEC-3** A person and the agent change the platforms through one cycle: capture, change, load, check, capture, commit. A load is refused while the platform holds a change git has not captured. Because: the owner edits by hand too, and a blind load would erase that. So: every session starts with a drift check.
- **DEC-4** Proof before promise: the first stage runs a capture and reload of each platform on disposable instances. What a platform cannot recreate is written in the repository and said to the person; a platform that cannot be recreated at all re-shapes this EPIC. Because: RISK-3, and no vendor documents a full round trip. So: no later stage starts before the trial's result.
- **DEC-5** Nothing enters the repository's platform folder unscanned: exports keep only named fields, a literal value under a secret-like name is refused, and `gitleaks` must pass. Because: RISK-1. So: no `gitleaks`, no capture.
- **DEC-6** Each target is declared `test` or `live`, and an undeclared one is `live`. A live load needs the person's yes each time; records are never written to or removed from a live target; removing structure needs a confirmation per item. Because: RISK-2.
- **DEC-7** In `low-code`, screens and workflows are built and corrected one by one on the platform, under `product-discovery`'s rule that nothing is invented, with no separate React prototype; the n8n workflow prototype belongs to `platform-realisation` in every style that has it. Because: a React prototype would be built twice, against the wish for faster cycles. So: platform setup comes before the screens.
- **DEC-8** The status block of a `low-code` repository is produced from the phase data and a progress file, not composed from memory. Because: invariant 1 must hold in a new session too. So: a script prints it.
- **DEC-9** A short page under the building bundle tells a business owner what to say first; the agent guides from there. Because: the owner asked for both. So: no terminal command is asked of that person without the agent running it or spelling it out.
- **DEC-10** "Faster" is the elapsed time and the operations (agent tool calls plus the person's messages and approvals) from the first message to the demonstrated application, on one case, both lifecycles. Because: the owner asked for both against the engineered lifecycle.
- **DEC-11** This EPIC holds the low-code path only. `one-session-discovery`, `prototype-first-workflow` and `static-page-medium` are their own EPICs. Because: the whole was HUGE.
- **DEC-12** The state tool is engineered code (rule P-0013: layers, tests first); platform configuration is proven by functional demos and end-to-end checks. Because: `openspec/changes/archive/2026-12-24-development-styles/proposal.md#key-decisions` DEC-9.

## Rabbit-holes

- **Byte-exact exports.** Recreation is judged on a normalised comparison and a working application.
- **Automatic capture.** A hand edit is seen at the next drift check; no scheduler or webhook here.
- **Merging platform changes.** Two editors of one object are not merged; git shows the difference and a person decides.
- **Migrating live data** between schema versions is not solved; such a change is refused or confirmed per item.

## No-gos

- No installing, hosting, upgrading or backing up the platforms' servers.
- No live business data and no secret value in git.
- No other low-code platform.
- No change to the engineered path, the setup questions, the gates or the default tiers.
- No new agent.
- No one-round discovery (`one-session-discovery`), narrative-to-model workflow or static mock-ups.

---

## What Changes

- New skill `platform-realisation` with its state tool (DEC-1 to DEC-6, DEC-12).
- `development-style`: phase owners, the low-code screens rule, the status block (DEC-7, DEC-8).
- A user page, and a measured trial (DEC-9, DEC-10).

## Capabilities

### New Capabilities
- `platform-realisation`: the change cycle on Appsmith, NocoDB and n8n, the state in git, its safety rules.

### Modified Capabilities
- `development-styles`: platform phases are owned, low-code builds screens on the platform, the status block.

## Impact

- Files: see `tasks.md`. Low-code repositories gain `platform/` and `development-progress.toml`.
- Users of the building bundle need `gitleaks` for low-code work.
- Roadmap: the row `low-code-style` is replaced by this EPIC.
