# Cold read of the skillery docs (origin/develop, 7bf50eed)

## Verdict
- **A, developer: 6/10.** Install and first command are findable; the pieces are spread over three or four pages that disagree in places.
- **B, sales: 3/10.** Finds the bundle, but not how to prepare a proposal; setup assumes a terminal, MCP JSON and reading skill internals.
- **C, architect: 6/10** (contributor: 7/10). A good first command; where decisions end up is unclear and the records tooling needs a bundle they did not install.

## Questions per reader
Paths (pages opened):
- **A (7):** README → setup → building → architecture → core → developer playbook → working-with-agents.
- **B (7):** README → sales → setup → consulting → sales-agent → mcp-setup → UC-W8.
- **C (6):** README → setup → architecture → architecture-records → solution-architect playbook → workflows.
- **Contributor (5):** README → CONTRIBUTING → development/README → creating-skills → releasing.

Marks: **C** clear, **E** with effort, **N** not answered. Short paths: `setup` = docs/environment/setup.md; `building`, `sales`, `architecture` = docs/bundles/meaningfy-*/README.md.

| Q | A developer | B sales | C architect |
|---|---|---|---|
| 1 What, which bundle | **C** "Builders / developers" README:24 | **C** "Sales people" README:27 | **C** "Architects / modellers" README:25 |
| 2 Install, verify | **E** six steps setup:16-84, plus building:56-90; the `/opsx` check fails as written | **E/N** commands clear (sales:28-31); npx, Node, Odoo and MCP are not for a non-programmer | **C** setup:16-84, architecture:28-29 (verify: "shows as **enabled**" setup:78) |
| 3 First thing to do | **C** `claude --agent meaningfy-building:epic-planner` building:97 | **N** for proposals: only "say \"close day\"" sales:52 | **C** `claude --agent ...:system-architect` architecture:61 |
| 4 What I get, when | **E** good tables (building:105-145), 18 skills with no "when" guide beyond Way of working | **E** sales:66-95; no phrase to type for `proposal-writer` | **C** architecture:73-100 |
| 5 Start to finish | **E** building:150-168; who types what after shaping is missing | **N** one bullet, "The offer" (sales:92); no steps, inputs or output place | **E** architecture:97-100; no outputs or file locations |
| 6 Update, uninstall | **C** setup:214-259 (external tools excluded, setup:237-238) | **C** setup:220-247, though "in your shell" | **C** setup:214-259 |

| Q7 contributor | Mark | Evidence |
|---|---|---|
| Set up | **C** | "`make install`: creates `.venv`..." CONTRIBUTING.md:9 (no Python or Node versions) |
| Change a skill | **E** | creating-skills.md:20-32, but it sends you to README §2 and §3 and to external method sites |
| Check | **C** | "Run `make validate` until it is green." CONTRIBUTING.md:30 |
| Try it in a session | **E/N** | only "push a throwaway branch" (releasing.md:57); nothing for a fork without push rights |
| Release | **C** maintainer, **N** contributor | releasing.md:35-50; nothing says when a merged change reaches users |

## Findings, worst first

| # | Where | Finding | Suggested fix |
|---|---|---|---|
| 1 | sales/README.md:49-57, 92 | No way to start a proposal: First use is only the pipeline agent; no invocation for `proposal-writer` anywhere in README or docs. | Add "Write your first proposal": what to have ready, the sentence to type, what comes back, where. |
| 2 | sales-agent.md:18-24; sales/README.md:47 | The config keys and example files live inside skills (`references/configuration.md`, `assets/...`), with no path an installed user can open. | Put the seven keys and both examples on the page, or have the agent create them by interview. |
| 3 | mcp-setup.md:69, 80, 108 | Cannot be done as written: `<google-mcp-endpoint>` placeholder, an Odoo `--profile` never explained, templates "illustrative defaults". | Give the real Meaningfy values or name who provides them; show profile creation. |
| 4 | README.md:175-177 and most "when to use" links | "Find the agent or skill that does your job, then its Quick Start": Quick Starts exist only in SKILL.md, so the Use door leads into skill files. So do sales-runbook.md:19-49 and both playbooks. | Give each bundle page one worked example per main job. |
| 5 | setup.md:105,116 vs building/README.md:44,70 | OpenSpec is pinned to 1.4.1 (Node 20.19) on one page; the other installs the latest (needs 22.20). | Use `@fission-ai/openspec@1.4.1` in both. |
| 6 | setup.md:83-84 | "also run `/opsx:propose`" fails unless a repository was already prepared with `openspec update` and `project-setup` (building:81-90). | Move the check after per-repository setup, and say so. |
| 7 | releasing.md:18-19 vs README.md:86-87 | README says `develop` "is not installable"; releasing says Claude Desktop reads `develop`. setup.md:13 offers desktop with no warning. | State on setup what desktop users get and how to get released bundles. |
| 8 | README.md:81-83 vs setup.md:67-70, 201-212 | "You shouldn't need to go looking for any other doc", yet Step 5 sends you to each bundle page, which sends you back to setup (building:38, 58). A loop. | Generate prerequisites into setup, or drop the claim. |
| 9 | architecture/README.md:99; architecture-records.md:3,9 | Records need a repository "scaffolded by `project-setup`", which is in meaningfy-building; the architect installed only core and architecture. | Say so on the architecture page and give the unscaffolded route. |
| 10 | architecture/README.md:64 | "a second one records the decisions": where, in what format and how to start that second session are not said. | List each phase's output file and the sentence that resumes it. |
| 11 | building/README.md:92-98, 154 | Only the planner has a start command. None for `team-lead` or `release-manager`, and no sentence to hand a gated PLAN over. | Add one command and one example sentence per lead. |
| 12 | building/README.md:167 vs opsx-runbook.md:20-22 | The loop uses `/opsx:verify`; the runbook says `verify` is opt-in and not in the shipped core profile. | Remove the verb or say how to enable it. |
| 13 | setup.md:19-30 | Never says where to type: terminal and Claude Code commands are both `bash` blocks; no word on opening Claude Code. | Label "in a terminal" and "in Claude Code"; add a non-programmer route. |
| 14 | README.md:75, 114, 124; building:94, 123 | Used before explained, or never: "seeds", "appetite", "gate", "lead", "projected", "package document" (sales:47), five Ps, MEDDPICC, C4, "drivers". | Add a short glossary and link it from README and bundle pages. |
| 15 | building/README.md:40-53 | Twelve "dependencies" in one table, mixing what a user must install with skillery-only and optional tools. | Split into required, optional, and contributor only. |
| 16 | README.md (234 lines); 118-153 | The "What do I reach for?" table has 36 rows mixing all roles, install guides, bots and theory; lines 141-142 and 140 are noise for a newcomer. | Group by role; move bot and engine rows to the Develop door. |
| 17 | development/README.md (362 lines) | A contributor's answer is buried: a 66-row file register (244-318) and unexplained ids (R-0033, D-40, X-12). | Move the register out; drop or link the ids. |
| 18 | sales-agent.md:8-9 vs sales/README.md:64-79 | Page says the bundle ships one agent and five skills; the bundle page lists two agents and seven skills. | "The agent uses five of the bundle's skills." |
| 19 | README.md:124 | "the loop below": the loop is on another page (README:155-156). | Link it in the row. |
| 20 | UC-W8:27 (not on sales page) | "the company-style PDF is not built yet": a sales user learns this only from a use-case file. | State the limit on the sales page. |
| 21 | creating-skills.md:26; README.md:182, 186; practice/README.md:19 vs workflows.md:140 | Stale link name `skill-repo-governance.md`; doors that link bare folders; "Sales (simple)" vs "Sales (provisional)". | Fix the name, link pages, pick one label. |

## Keep
- One role list at the top of README (22-30) and "Install `meaningfy-core` plus your role(s)".
- One `releases`-branch rule with the reason, and the repair steps for the wrong branch (README:96-98).
- Verify step with exact skill and agent counts (setup:78-82): the best "did it work" answer.
- Update, uninstall and conflicts tables, including what they do not cover (setup:214-274).
- Bundle pages with one shape: what for, install, first use, tables, way of working.
- The architect and planner First use: one command and plain words about what happens.
- Skill versus agent rule of thumb (README:102-111); developer playbook "Working with the lead"; sales-agent "Your day and your week" and "What it will not do".
- CONTRIBUTING: 53 lines, ordered, one checklist by reference.

## Not read
No SKILL.md, agent files, tests, openspec, changelog or code, and I did not use the technical-writing skill. I grepped the Makefile and `pyproject.toml` only for contributor requirements. I did not open the devops, legal, vault or navigator pages, roles-and-raci (grep only), most engineering-standards and consulting pages, or most use cases; several pages above were read only in part. Nothing was installed or run, so "fails as written" rests on what the pages say. The three readers were simulated by one reader in one session, not with separate memories.
