# Documentation: the matrix

Checks on docs, how-tos, tutorials and references.

| Question | Check | Technique owner | Tool | Moment | Decided by | Status |
|---|---|---|---|---|---|---|
| VAL | CHK-33 Cold reader, can a reader act on the page | `technical-writing` | fresh agent given only the page | a how-to or tutorial changed; docs stage | the developer | exists |
| VER | CHK-34 Documentation workflow verify | `technical-writing` | snippets run, docs gate | docs stage | the verifier | exists |
| VER | CHK-13 Review lens `correctness`, spec correctness and tests, docs agree with the code | `meaningfy-code-review` | reviewer subagent | per stage, on the PR | the verifier | exists |
| VER | CHK-35 Docs-owed inventory | `technical-writing` | the inventory phase | docs stage | the verifier | exists |
| ADQ | CHK-154 A planted bad page through the docs gate | `technical-writing` | the project's docs gate on a page with a broken link and a stale fact | verify, once per project and when the gate changes | the checker | exists |
| ROB | CHK-155 Old wording search | `technical-writing` | search of the docs and bindings for the old wording | inventory, when a change alters a rule, behaviour or command | the adversary | exists |
| CLR | CHK-32 Lightweight clarity gate | `clarity-gate` | the five-point check | any doc written | the cold reader | exists |
| CLR | CHK-33 Cold reader | `technical-writing` | fresh agent given only the page | a how-to or tutorial changed; docs stage | the cold reader | exists |
| CLR | CHK-34 Documentation workflow verify | `technical-writing` | `evidence/cold-read.md` | docs stage | the cold reader | exists |
| CLR | CHK-156 Vale prose style check, report-only | `technical-writing` | Vale with `quality/vale/vale.ini` | verify | the cold reader | exists |
| RSK | CHK-157 The scrub of public pages | `technical-writing` | reading each changed public page | publish | the adversary | exists |
