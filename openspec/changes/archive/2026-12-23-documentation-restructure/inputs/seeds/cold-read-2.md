# Cold read: how easy is it to learn to use skillery?

Read: `origin/develop` at `95f31993`. Line numbers refer to that commit.

## Verdict

- **A, developer: 7/10.** Install and first commands are clear; the way of working is told differently on three pages.
- **B, sales, not a programmer: 4/10.** Needs a terminal, Node, `.mcp.json` and a YAML file, with terms never explained.
- **C, architect: 7/10.** A very good first-use table; keeping decision records needs a second bundle, said late. Contributor: **6/10**.

## Paths followed

| Reader | Pages | Count |
|---|---|---|
| A | README → setup → building bundle → architecture bundle → working-with-agents, opsx-runbook, build-lifecycle | 4 to start, 7 for the whole way of working |
| B | README → setup → sales bundle → mcp-setup → sales-agent → consulting bundle → sales runbook | 7 |
| C | README → setup → architecture bundle → architecture-records → Solution Architect playbook | 5 |
| Contributor | README → CONTRIBUTING → development/README → creating-skills → releasing | 5 |

## Questions

C = answered clearly, E = with effort, N = not answered.

| Question | A | B | C |
|---|---|---|---|
| 1 What is it, which bundle | E / C | E / C | E / C |
| 2 Install, type, verify | C | E | C |
| 3 First thing to do | C | E | C |
| 4 Skills, agents, workflows | C | E | C |
| 5 Way of working | E | E | E |
| 6 Update / uninstall | C (external skills N) | E (external N) | C (external N) |

- **1.** Bundle: "install `meaningfy-core` plus your role(s)" (README.md:22), clear. What skillery is: "The company-wide home for working with LLM agents **consistently**" (README.md:3), then jargon (README.md:10-18).
- **2.** "This is the one install page" (setup.md:5); steps 1-6 with a check (setup.md:85-97).
- **3.** A: `claude --agent meaningfy-building:epic-planner` (building:110). B: `use the proposal-writer agent to write a proposal…` (sales:71). C: `claude --agent meaningfy-architecture:system-architect` (architecture:68).
- **4.** Generated Skills, Agents and Workflows tables on each bundle page. For B the "when" is weak for custody and accounts.
- **5.** A: "One EPIC at a time" (building:192), but see finding 2. B: "Every day / Per deal / The offer" (sales:120-122), but see finding 3. C: four numbered steps (architecture:126-129).
- **6.** "refresh the marketplace and then update each bundle" (setup.md:231-232); uninstall (setup.md:259-263). External tools: "this page gives no update command" (setup.md:252).

| Contributor question 7 | Result | Where |
|---|---|---|
| Set up | C | "`make install`: creates `.venv`…" (CONTRIBUTING.md:9); no Python or Node version given |
| Change a skill | E | CONTRIBUTING → method (362 lines) → creating-skills (279 lines) |
| Check it | E | `make validate` is clear; how to run a probe or baseline is delegated to external pages |
| Get it released | C | PR into `develop` (CONTRIBUTING.md:31); release steps (releasing.md:35-50) |

## Findings, worst first

1. **Claude Desktop users get unreleased work, and the pages disagree.** setup.md:43-45 and releasing.md:19 say claude.ai installs from `develop`; README.md:84-86 and releasing.md:11 say `develop` "is not installable". *Fix: one sentence in README and on the sales page: "Do not install from Claude Desktop settings; use…", with the exact clicks.*
2. **The developer's build order differs.** building:206-207 and 212 put the BDD scenarios before the clarity gate; build-lifecycle.md:68-70 and opsx-runbook.md:36-37 put them after. *Fix: correct the two practice pages.*
3. **The sales order differs.** README.md:128 has coach → decision package → proposal; consulting:72-73 has offer the paid stage first, then the decision package inside it. *Fix: reorder README.md:128.*
4. **A non-programmer cannot finish the sales-agent setup as written.** mcp-setup.md:69 has a `<google-mcp-endpoint>` placeholder; mcp-setup.md:80-81 needs `ODOO_PROFILE` and `ODOO_API_KEY` without saying how to create either; setup.md never says how to open a terminal. *Fix: a "ask <who> to set this up" line, or a filled Meaningfy example without secrets.*
5. **The sales page buries the job a salesperson came for.** "First use" (sales:49-57) is the sales agent, Odoo and YAML; "Write your first proposal" comes after (sales:59). The page does not say whether a proposal needs Odoo or an offer catalogue. *Fix: proposal first, headed "needs nothing else" if that is true.*
6. **Contributor told to hand-edit a generated block.** creating-skills.md:236-237 says edit the README "What's inside" cell and count; that table is between `GENERATED` markers (README.md:39-51) and rendered by `tools/skill_inventory.py`. *Fix: replace step 3 with "run `make skill-inventory`; update only the count".*
7. **The developer is not told consistently who merges.** building:136 says delivery "merges its pull request"; developer.md:31 and working-with-agents.md:84 say the lead commits only with consent. The bundle page never mentions consent. *Fix: add the consent rule to building "First use".*
8. **The architect's "record its decisions" needs `meaningfy-building`.** It is said only at step 3 of "Way of working" (architecture:128), while Install lists only core and architecture (architecture:27-30). The first-use table assumes a `project-setup` repository (architecture:73). *Fix: say it under "What it is for" and in the install block.*
9. **The second architect session has no prompt.** "Start the second architect session with the same command" (architecture:85). What to say to record decisions is missing. *Fix: give the sentence.*
10. **Bundle pages install only part of what setup.md installs.** Their block stops at the plugins: no Node check, no verify, no update or uninstall link, and the building page lists only its own external skills, not those of core or architecture (building:40-47 vs setup.md:77-78). *Fix: end each block with "then verify, setup.md Step 6".*
11. **Core's "First use" leads into unexplained machinery.** core:48 says point your global instructions at your rules "as setup.md describes"; setup.md has this only as a troubleshooting note (setup.md:210-213) after `MEANINGFY_VAULT` and Langfuse. "Vault" is not explained on that path. Every role installs core. *Fix: an "optional: your rules" heading with three numbered steps.*
12. **Loop between setup and bundle pages.** setup.md:80-83 and 125 send you to the bundle page; building:70 sends you back to setup for versions; building:38 back again. *Fix: make each bundle page complete for its own prerequisites.*
13. **External skills have no update or removal.** setup.md:252-253 and 272-274. *Fix: give the two `npx skills` commands.*
14. **`openspec update` in the dependency table is not runnable where it appears.** building:46 gives it as a machine install; building:93-99 says it runs in each repository. *Fix: drop it from the table cell.*
15. **stream-coding has a guess in the command.** "adjust the source path if the repo's layout differs" (building:90). *Fix: pin a commit and give the real path.*
16. **`sales-agent.md` "Start" skips install steps.** It points to "Step 3" only (sales-agent.md:102), skipping Node and the marketplace. It also comes after the prerequisites. *Fix: "Steps 1-6".*
17. **Terms used before, or without, an explanation.** No glossary on any page read.
    - README: binding templates (4), spine and forked schema (15-17), EPIC (75, explained only as a file name), hat (22).
    - A: lead, seeds (building:107), gated (113), stage (119), appetite (135), lens, golden thread.
    - B: package and package document (sales:47, 64), MEDDPICC, five Ps, dossier (86), rot (98), presale (68), MCP, HALT, decision card.
    - C: C4, ADR (expanded only in architecture-records), "the change's `evidence/`" (architecture:83), ADLC, MDLC-lite, White/Blue use case (playbook).
    - *Fix: a one-screen glossary linked from README and every bundle page.*
18. **README is too hard to scan.** The bundle table cells are paragraphs (README.md:42-50) and "What do I reach for?" has 34 rows mixing all roles with contributor and bot topics (117-152). The bundle chooser (`docs/bundles/README.md`) is first linked at README.md:180. *Fix: put "pick your role → your page" at the top; move the rest down.*
19. **The sales runbook and Solution Architect playbook only point elsewhere**, mostly into skill files and RACI cells; they did not answer question 5. *Fix: link the bundle page first, or add the steps.*

## What works well, keep it

- One install page with numbered steps, "terminal" or "Claude Code" labels, expected skill and agent counts, and sources with dates (setup.md).
- One page per role with the same shape: what you can do, install, first use, worked examples ("type this / this happens"), way of working.
- The architecture "what each phase leaves" table (architecture:75-83).
- "Write your first proposal": what to have ready, what comes back, "Nothing is sent to the client" (sales:59-74).
- Generated reference tables; skill and agent counts in setup.md agree with the bundle pages checked (core, sales, architecture, building).
- The `#releases` warning with a recovery command; a single Definition of Done.
- No broken relative links in the 96 doc pages checked, apart from a template placeholder (skill-template.md:33).

## Not read

- `SKILL.md`, agent files, source, tests, openspec and changelog: not opened to answer anything. Bundle pages link to them often, but the three start-up paths do not require them.
- One exception: I searched `tools/skill_inventory.py` to confirm finding 6, and the `Makefile` for target names.
- Not read: devops, legal, vault and navigator material (apart from a few lines), skill-inventory, use-cases, most `docs/development` pages, the other playbooks, philosophy and engineering standards. `rules.md` and `architecture-records.md` only in part.
- No command was run or installed; "cannot carry out" findings come from reading.
