# skillery-roadmap

Generates a roadmap from a repo's `openspec/roadmap.yaml` and its change folders: one HTML page with
inline CSS and script. To draw the dependency graph and the Gantt the page loads Mermaid from the
network (a pinned version, checked by its hash); without it the diagrams show as text. Nothing is typed,
so the page cannot disagree with the spine.

## Install

```bash
pip install "git+https://github.com/meaningfy-ws/skillery.git@releases#egg=skillery-roadmap"
```

In this repo: `pip install -e .` gives the same command.

## Use

Run it at the root of a repo that has `openspec/roadmap.yaml`.

```bash
skillery-roadmap                      # docs/development/roadmap.html
skillery-roadmap --out roadmap.html   # the same page, anywhere
skillery-roadmap --repo ../other-repo --out site/roadmap.html
```

| Option | Meaning |
|---|---|
| `--repo PATH` | The repo to read; default the current directory. |
| `--out FILE` | Write the page to this file. Links into the repo are rebased to where the file sits. |
| `--base-url URL` | Prefix every link into the repo with this URL (for a page published away from the repo). Without `--out` it also rewrites the links of the default page, so use it with `--out`. |

Exit codes: 0 written; 1 the source is wrong (errors printed, nothing written); 2 a bad call.

`python -m tools.roadmap` (and `make roadmap`) is the same command inside this repo.
