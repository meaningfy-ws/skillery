# Cold read: the move to one settings file

On 2026-12-30 a fresh agent got only the new row of `upgrading-to-5.adoc` and the section it links to, at
`526340065`, and a throwaway Critical repository scaffolded by 5.5.2. It reached the end state: neither
old file is left and `make check-style check-profile` passes. No finding was Critical.

| Step | What it did | Where it got stuck or guessed | Fix |
|---|---|---|---|
| Row and link | Opened the linked section | Nothing | None |
| 1, copy the scripts | Copied the `*.py` files | Which files of the folder are "the newer scripts" | The step names them |
| 1, scaffold | Ran it with `--skip-existing` from the project root | Neither its path nor the place to run it from was given | The step names both |
| 1, decision lines | Wrote one line per file; `make check-integrity` passes | Where the decision id comes from; it invented one | The step says so |
| 1, `AGENTS.md` lines | Both were there | The default tier of a style is not given | None: the new checks report a missing line |
| 2, move | One file written, two deleted, eight comments and two lines named | Nothing | None |
| 2, `AGENTS.md` and `Makefile` | Corrected the named lines and four help texts | Nothing | None |
| 2, the warning | Did not apply: two merges were made | What `stage-check` is | The step says so |

The corrected text was not read cold a second time. Its writer followed it to the end state in two more
repositories: a product scaffolded by 5.0.0 and a doc-only one scaffolded by 5.5.2.
