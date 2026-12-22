# Cold read: docs/development/conformance-and-drift.md

A fresh agent (haiku), given only the page and a scratch scaffolded project, carried it out.

| Step | What it did | Stuck | Fix |
|---|---|---|---|
| `make check-profile` | Ran it; output matched the page's example | `make` exits non-zero, not the script's 1 | Page now says the exit codes are the script's |
| `make check-setup` | Ran it; curl 404 on the manifest URL, exit 2 | 404 and the offline route not covered | Page now names HTTP errors and the direct `check_setup.py MANIFEST` call |
| direct `check_setup.py` | Ran with a local manifest; the profile line appeared once | Manifest argument not named | Same fix |
| `FAN=1` | Direct `--fan` printed the fan lines, exit unchanged | Reachable only via a working download | Same fix |
| `RUBRIC=1` | Direct `--rubric` printed 16 rows | Page said rows are marked `profile:`; none are | Page now describes the real `enforced, <n> findings` rows |

Open (not a page defect): the manifest URL returned 404 because the `releases` branch has not
published `quality/setup-manifest.json` yet (the change is not released). The page now says what
that looks like. The page was not re-read: every stuck point was a stated fact, fixed in place.
