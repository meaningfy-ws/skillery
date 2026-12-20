# Decisions log: shape-kinds

## Shaping and planning

2026-12-19 · DEC-3 · the lint checks the kind only; Success measure and Demo go to the readiness check · round 1 Q3, main session default shown to the owner
2026-12-19 · DEC-5 · `Assurance tier` and `Protected changes` dropped to a no-go · round 1 Q2, owner
2026-12-19 · D-6 · `roadmap-dates` gets a bare kind and loses one history clause to stay within its budget · plan attack 4
2026-12-20 · D-6 · closing round · answered: owner chose option A for `roadmap-dates`; task 2.2 reduced to a check, the siblings carry their kind

## Delivery decisions

2026-12-20 · D-1 · net-zero rule kept; more cuts · tasks 1.3 and 1.4 were over (+423, about +500) after D-3's lists, so D-2's paragraphs were shortened and further prose cut in the same SKILL.md files (Related parentheses, restated lines, examples); undo: restore the cut lines from the parent commits
2026-12-20 · D-2 · nine coding-contracts changes get a kind by D-6's rule · they landed after the PLAN with no `## Kind`; a bare kind each after `## Appetite`, no exemption; undo: remove the section. `assurance-profile` general (a skill, its data, scaffold flag); `conformance-and-drift` development (two scripts, two targets); `contracts-in-code` general (a skill, PLAN cells, lens regions); `integrity-guard` development (one check script and its registry row); `mutation-on-changed-code` general (a tester step and method); `port-contract-tests` general (templates and references of two skills); `rules-to-checks` development (Semgrep rules, a Ruff pass, a binding check); `strict-typing` general (scaffold templates and references); `test-setup-lanes` general (templates and references)
2026-12-20 · D-2 · cut in `assurance-profile` · the clause " with `strict-typing` and `test-setup-lanes`" in the Starts-after line (the sibling names the same shared files); needed 13 bytes for the Kind section
2026-12-20 · D-2 · cut in `strict-typing` · DEC-1's "Because: G1; one line per error is the cheapest signal." (the title and Why say it); needed 17 bytes for the Kind section
2026-12-20 · D-3 · stage 2 review findings rejected under the floor · correctness and design critical=0, checker pass; the LOW notes (a capital after a semicolon in `roadmap-dates`, an empty-word message, a trailing-space test, table kinds not lowercased) stay as follow-up lines; undo: none needed
