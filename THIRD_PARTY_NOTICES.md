# Third-Party Notices

This repository is licensed under Apache 2.0 (see `LICENSE`). Individual skills may
carry their own `LICENSE.txt`; where present, that license governs the skill.

## Referenced external skills and plugins

The Meaningfy skills and methodology **reference** (and depend on, but do not vendor)
the following external Claude Code skills/plugins. They are installed separately — see
[`setup.adoc`](docs/modules/ROOT/pages/environment/setup.adoc). Each remains under its own
license held by its respective owner:

| Component | Role here | Source |
|-----------|-----------|--------|
| `superpowers` 7.0.2 (MIT; `obra/superpowers`) | Source of the three wrappers `test-driven-development`, `systematic-debugging` and `verification-before-completion`, rewritten in our words and shipped in `meaningfy-core`; the plugin itself is optional, for contributors (`writing-skills`) | claude-plugins-official |
| `stream-coding` | Documentation-first delivery methodology | external skill |
| `commit-commands` | Commit / push / PR mechanics | claude-plugins-official |
| `code-review` | Read-only PR review command | claude-plugins-official |
| `gitnexus-*` | Code intelligence / impact analysis | external plugin |
| `context7` | Up-to-date library documentation (MCP) | external plugin |

No source code from these components is copied into this repository; Meaningfy skills
reference them by name. If attribution requirements change, update this file.

## Classification frameworks

The files in `skills/concept-classification/assets/frameworks/` encode published classification
frameworks as data. Each file states its own source, licence and changes under `attribution`, and
that licence governs the file.

- **`d3.yaml`**: D3, the DOLCE Decision Diagram, copied from `tree.js` of
  [`mkeet/D3App`](https://github.com/mkeet/D3App) at commit
  `eb2fd16ab2d1e69cbb8402224171e8bf39439ffe`, under GPL-3.0. That repository states no copyright
  line. Its README asks to cite the FORZA paper: Keet, C.M., Khan, M.T., Ghidini, C. Ontology
  Authoring with FORZA. CIKM'13, ACM, pp. 569-578, 2013. https://doi.org/10.1145/2505515.2505539
- **`ufo-ontouml.yaml`**: derived from the
  [OntoUML specification](https://ontouml.readthedocs.io/en/latest/) by the OntoUML contributors,
  [`OntoUML/OntoUML`](https://github.com/OntoUML/OntoUML) at commit
  `a5eaeeab2eff10b59a9bbd21a894b19dfb530cdf`. That repository states no licence, so none of its text
  is copied: the file is our own wording, under this skill's GPL-3.0, and keeps only the names of
  the stereotypes, notions and constraints.
- **`rea.yaml`**: adapted from
  ["Resources, events, agents"](https://en.wikipedia.org/w/index.php?title=Resources,_events,_agents&oldid=1384521645)
  by the Wikipedia contributors, revision 1384521645, under
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The notions of the article were
  turned into questions and categories, in our own wording and with invented examples. The
  adaptation is shipped under GPL-3.0, a licence that CC BY-SA 4.0 allows for it. The contributors
  have not endorsed it.
- **`gist.yaml`**: adapted from "gist: A Minimalist Upper Ontology for the Enterprise" by Semantic
  Arts, Inc., [`semanticarts/gist`](https://github.com/semanticarts/gist), tag v14.1.0, commit
  `c73068bfe779db2643b1e43c920cc8039b15a013`, under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). A selection of its classes was turned
  into questions and categories of our own, in our own wording and with invented examples; none of
  them is a term of gist. The adaptation is shipped under this skill's GPL-3.0. Semantic Arts has
  not endorsed it.
- **`ontoclean.yaml`**: derived from Guarino, N., Welty, C.A.
  ["An Overview of OntoClean"](https://www.loa.istc.cnr.it/wp-content/uploads/2020/03/OverviewOntoClean-compresso.pdf),
  Handbook on Ontologies, chapter 8, © Springer-Verlag Berlin Heidelberg 2004; the chapter states no
  licence. None of its text is copied: the file is our own wording, under this skill's GPL-3.0, and keeps
  only the names of the notions.
