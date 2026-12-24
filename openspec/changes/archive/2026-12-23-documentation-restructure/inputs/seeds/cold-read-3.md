# Cold read of skillery docs, origin/develop 135bb059

**Verdict.** Installing is well documented; "what do I do next" is good for a developer and an architect and weak for sales.
The published site returned 404 on 2026-12-23 (home, `latest/`, setup), and release v5.0.0 has no `index.md`, bundle pages or glossary, so I read the sources.
**Scores (1-10):** A developer **6** · B sales **4** · C architect **6** · (D contributor **6**)

Paths are under `docs/` unless they start at the root. "Clear / Effort / No" = answered clearly, with effort, not answered.

## A. Developer (7 pages: index → bundles/README → building → setup → core → build-lifecycle → working-with-agents)
| Q | Result | Evidence or where I got lost |
|---|---|---|
| 1 which bundle | Clear | "The delivery / developer role (also needs `meaningfy-architecture`)" index.md:16 |
| 2 install, check | Effort | Commands clear (building:32-35); the rest is split over building:40-114 and setup steps 4-6 |
| 3 first thing | Clear | "start the planner and give it your seeds" building:118 |
| 4 what, when | Effort | Tables and examples exist; several "What it does" cells are agent trigger text |
| 5 way of working | Effort | building:205-221 is good, but mixes `claude --agent` sessions with `/opsx` verbs and disagrees on where the gate runs |
| 6 update, remove | Clear | setup.md:235-237, :260-262; the bundle page links neither |

## B. Sales colleague (7 pages: index → sales → setup → consulting → sales-agent → mcp-setup → sales-runbook)
| Q | Result | Evidence or where I got lost |
|---|---|---|
| 1 which bundle | Clear | "Commercial work: proposals, estimates..." sales:11 |
| 2 install, check | Effort | Needs a terminal, Node, `npx`, three long commands; no help for a non-programmer |
| 3 first thing | Clear | "Write your first proposal... type for example" sales:56-71 (the best passage in the docs for B) |
| 4 what, when | Effort | sales:96-135 |
| 5 start to finish | No | "Per deal" lists skills (sales:133-136); the runbook only links into skill files (sales-runbook:19-57) |
| 6 update, remove | Effort | Only on setup.md:229-274, which the sales page links for Step 6 only |

## C. Architect (7 pages: index → architecture → setup → building → architecture-records → practice/README → playbook)
| Q | Result | Evidence or where I got lost |
|---|---|---|
| 1 which bundle | Effort | index.md:15 lists no requirement; "install that bundle too" for decision records, architecture:11 |
| 2 install, check | Effort | Clear for architecture; recording decisions adds building, ponytail, OpenSpec, stream-coding |
| 3 first thing | Clear | "start a session with Ana the architect and describe the system" architecture:77-81 |
| 4 what, when | Clear | architecture:101-134 |
| 5 way of working | Clear | Phase and output table, architecture:87-95; how to scaffold first is only on the building page |
| 6 update, remove | Clear | setup.md:229-274 |

## D. Contributor (5 pages: README → CONTRIBUTING → development/README → creating-skills → releasing)
| Q | Result | Evidence or where I got lost |
|---|---|---|
| 7 set up, change, check, release | Effort | "`make install`... `make validate`" CONTRIBUTING.md:9-11; release steps releasing.md:35-54. Gaps in findings 8-9 |

## Findings, worst first
1. **Site is not there.** https://meaningfy-ws.github.io/skillery/ is 404, though README.md:241 says pages are published per release. Fix: publish (releasing.md:77-79) or say it starts with the next release.
2. **"Read-only" cannot be done.** "Run one close day by hand, read-only first... say 'close day'" (sales:84, sales-agent.md:104). No way to make it read-only is given, and the evening run writes to Odoo (sales-agent.md:127-128). Fix: give the exact read-only prompt, or drop the words and warn that it writes.
3. **Two accounts of where the PLAN is gated.** The planner derives and gates it while shaping (building:146, :206, :124); "An epic session finishes and gates the PLAN" (build-lifecycle.md:80-82, working-with-agents.md:28). Fix: state one.
4. **Sales has no end-to-end way of working.** The playbooks and runbook send the reader to `skills/.../engagement-lifecycle.md`. Fix: one short docs page: lead → qualify → meet → offer → contract, with what to type.
5. **Sales setup dead ends.** Odoo URL, database, account and the Google endpoint "are set per deployment by the operator" (mcp-setup.md:68, :83); nobody is named, and `${ODOO_PROFILE}` is never said to be set. It also needs a vault "as for vault-assistant" (sales-agent.md:17). Fix: say whom to ask and how to set it.
6. **README "What do I reach for" has no "write a proposal" row for sales** (README.md:163-169); it sits under Consultants (:160) without saying `meaningfy-sales` is needed. Fix: add the row and the requirement.
7. **Architecture's need for building is told three ways.** "Also needs —" (bundles/README.md:13), "Nothing is required" (architecture:64), "install that bundle too" (:11). Fix: "optional: building, to keep decision records" in all three, with what to type to scaffold.
8. **CONTRIBUTING omits steps.** No `make skill-inventory` (required after a skill change, AGENTS.md Maintain) and no CHANGELOG line; `make validate` also builds the docs (Makefile:8), not said at CONTRIBUTING.md:11. Fix: add all three.
9. **CONTRIBUTING cannot be started cold.** No clone URL, no Python or Node version (:7; package.json wants Node >=22.6, navigator 23.6), no way to try a change from a fork (releasing.md:81-84). Fix: add them.
10. **Install order on bundle pages.** "Then verify the install" (building:76) comes before "Prerequisites" (:79), which holds the real commands for ponytail and stream-coding ("plugin marketplace", :46). Fix: put every command in order, verify last.
11. **Spine preparation reads out of order.** `openspec update` (building:107-111) comes before the step that creates the `meaningfy` schema (:113), and First use says `project-setup` scaffolds an empty folder (:118). I did not run it. Fix: one numbered path for a new repo, one for an existing one.
12. **Commands that do not work as written off Linux.** PowerShell users are told to "set the variable first" without how (setup.md:160); stream-coding uses `/tmp` and `cp` (building:99-101). Fix: give PowerShell lines.
13. **No removal or update command for external skills** ("follow each tool's own documentation", setup.md:253, :273), though the docs gave the `npx skills add` line. Fix: give the matching commands.
14. **Which app?** "CLI, desktop or IDE" (setup.md:12-13), then Claude Desktop reads unreleased work (:43-45), and `claude --agent` needs a terminal. Fix: one line for non-programmers: use X.
15. **Core and sales list dependencies with no Required/Optional split** (core:39-45: Langfuse, Vale look mandatory to a sales person). Fix: split, as building does.
16. **Two role sets.** Bundle "hats" (README.md:27-33) against six project roles (roles-and-raci.md:12-48); no mapping, and playbooks name no bundle except the architect's. Fix: one mapping table.
17. **Contributor routed two ways.** setup.md:7-8 sends extenders to AGENTS.md; index.md:27 to CONTRIBUTING. Fix: use CONTRIBUTING.
18. **Stale or confusing lines.** "from the release after 3.3.0" (README.md:97, setup.md:41); "Moved:" note (README.md:72).

**Loops.** sales:83 → sales-agent.md:102 (setup Steps 1-6) → setup Step 5 → sales Prerequisites → sales-agent.md. Bundle page → setup Step 6 → back to bundle prerequisites.

**Terms used before explained.** Not in the glossary: skill, agent (explained at README.md:105-114, index.md:4 only briefly), bundle, mod, hook, marketplace, worker, workflow, OpenSpec, MCP, Odoo, vault, company memory, C4, drivers, Decision Package, SoW (explained inline), Gherkin, brownfield, Shape-Up, run note. In the glossary: spine, EPIC, appetite, ADR, gated PLAN, lead, seeds, MEDDPICC, five Ps, presale, ADLC, MDLC-lite. Glossary "Defined in" links mostly lead to skill files.

**Too long to find the answer in.** README.md (275 lines, table cells of a paragraph each, rows 45-53); setup.md (350, update and uninstall at the bottom); development/README.md (364, the §8 register is 90 lines before Definition of Done); skill-inventory.md (1215, offered for "requirements").

## Keep
- One install page with "where you type it", per-bundle skill/agent counts to verify (they match v5.0.0) and the `#releases` warning.
- Bundle pages with one shape: purpose, install, first use, "To / Type / What happens".
- "Write your first proposal" (sales:56-75): needs no setup, says what to have ready and what comes back.
- The architecture phase → output table (architecture:87-95).
- working-with-agents.md "What you decide, and when"; the glossary; CONTRIBUTING's brevity.

## Not read
No SKILL.md, agent files, source, tests, openspec or changelog. Not read: skill-inventory, rules.md, communication.md, the devops, legal, vault and navigator pages, upgrading-to-5, most other development pages. Read in part: creating-skills, architecture-records, build-lifecycle, opsx-runbook, roles-and-raci, use-cases. No command was run as a user would run it. I checked the Makefile, package.json, git branches and the site URL outside the docs. I was not fully cold: the session preloads this repo's AGENTS.md.
