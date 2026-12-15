# skillery-roadmap

Generates a roadmap from a repo's `openspec/roadmap.yaml` and its change folders: a markdown page, or
one self-contained HTML page (inline CSS and script, no external resource). Nothing is typed, so the
page cannot disagree with the spine.

## Install

```bash
pip install "git+https://github.com/meaningfy-ws/skillery.git@releases#egg=skillery-roadmap"
```

In this repo: `pip install -e .` gives the same command.

## Use

Run it at the root of a repo that has `openspec/roadmap.yaml`.

```bash
skillery-roadmap                                   # docs/development/roadmap.md and roadmap.html
skillery-roadmap --format html                     # only the HTML page, in its usual place
skillery-roadmap --format html --out roadmap.html  # one file, anywhere
skillery-roadmap --repo ../other-repo --format html --out site/roadmap.html
```

| Option | Meaning |
|---|---|
| `--repo PATH` | The repo to read; default the current directory. |
| `--format md\|html\|both` | Which page; default both. |
| `--out FILE` | Write this one file; needs `--format md` or `html`. Links into the repo are rebased to where the file sits. |
| `--base-url URL` | Prefix every link into the repo with this URL (for a page published away from the repo). Without `--out` it also rewrites the links of the default pages, so use it with `--out`. |

Exit codes: 0 written; 1 the source is wrong (errors printed, nothing written); 2 a bad call.

`python -m tools.roadmap` (and `make roadmap`) is the same command inside this repo.
