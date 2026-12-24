# Conversion of the pages from Markdown to AsciiDoc

## Rehearsal result (task 5.2)

Run on a clone of `feature/architecture-as-docs` at `3ed91bfa`, in a temporary folder.

| Check | Result |
|---|---|
| Pages | 99 in, 99 out; `catalogue-architecture.class.puml` moved to `images/development/` |
| Unmapped links, anchors, images | 0 |
| Strict build (`--log-failure-level=warn`) | exit 0 |
| Pages fixed by hand | 0 (RISK-2 threshold: 30) |
| Headings | 670, same count per page on both sites; 58 anchors change |
| Wording, code blocks, code spans, bold, italic, tables, diagrams, ordered numbers | kept; the differences are listed under "Source against result" |
| Broken anchor in the built site | 1, in an architecture page that the conversion does not touch (see "Left to later tasks") |

## Commands

The image is that of `inputs/kramdoc-trial/Dockerfile` (`ruby:3.3-slim` and `kramdown-asciidoc`,
`kramdoc` 2.1.1). Build it only if `docker images` does not list it:

```bash
docker build -t aad-kramdoc:local openspec/changes/architecture-as-docs/inputs/kramdoc-trial
```

Save the script below as `convert.py` in an empty folder outside the repository. `<repo>` is the
tree to convert (the rehearsal used a clone; 5.3 uses the worktree, clean). `docs/node_modules` must
exist (`npm ci --prefix docs`). The container runs with the caller's user id and no network.

```bash
python3 -I -B <folder>/convert.py <repo>
cd <repo> && npx --prefix docs antora --log-failure-level=warn docs/antora-playbook.local.yml
```

Expected output of the first command:

```text
pages 99 moved ['development/catalogue-architecture.class.puml'] unmapped 0
```

The rehearsal built in a clone with `docs/node_modules` linked in, as task 5.1 did; a build from a
linked git worktree was not tried.

## Script

```python
"""Throwaway (D-11): convert docs/ to the Antora ROOT module, in place.

usage: python3 -I -B convert.py <repo>
Needs docker and the image aad-kramdoc:local (inputs/kramdoc-trial/Dockerfile).
Writes the .adoc pages, removes the .md sources, moves the .puml, prints what it could not map.
"""
import collections
import os
import re
import shutil
import subprocess
import sys
import tempfile

GH = "https://github.com/meaningfy-ws/skillery"
ROOT = "docs/modules/ROOT"
repo = os.path.abspath(sys.argv[1])
docs = os.path.join(repo, "docs")
pagesdir = os.path.join(repo, ROOT, "pages")
imagesdir = os.path.join(repo, ROOT, "images")

pages = []
for d, dirs, fs in os.walk(docs):
    rel = os.path.relpath(d, docs)
    dirs[:] = [x for x in dirs if os.path.normpath(os.path.join(rel, x)) not in
               ("rules", "modules", "node_modules", "supplemental-ui", "build",
                os.path.join("development", "usage-reports"))]
    pages += [os.path.normpath(os.path.join(rel, f)) for f in fs if f.endswith(".md")]
pages.sort()
FENCE = re.compile(r"^\s*(?:>\s*)?(`{3,}|~{3,})")


def newname(rel):
    base = os.path.basename(rel)
    name = "index" if base == "README.md" else base[:-3]
    if name == "opsx-runbook":
        name = "openspec-runbook"
    return os.path.normpath(os.path.join(os.path.dirname(rel), name + ".adoc"))


def prose_lines(text):
    """(line, in_fence) for every line."""
    fence = None
    for line in text.split("\n"):
        m = FENCE.match(line)
        if fence:
            yield line, True
            if m and m.group(1).startswith(fence):
                fence = None
        elif m:
            fence = m.group(1)
            yield line, True
        else:
            yield line, False


def old_id(h):
    h = re.sub(r"<[^>]+>", "", h).strip().lower()
    return re.sub(r"[^\w\- ]", "", h).replace(" ", "-")


def new_id(h):
    """Asciidoctor with idprefix '' and idseparator '-' (the playbooks)."""
    h = re.sub(r"<[^>]+>|[^ \w\-.]+", "", h.strip().lower())
    return re.sub(r"-{2,}", "-", re.sub(r"[ .\-]+", "-", h)).strip("-")


def anchors():
    """page -> {old anchor: new anchor}; '' for the page title, which gets no id."""
    result = {}
    for rel in pages:
        table, old_seen, new_seen = {}, collections.Counter(), collections.Counter()
        text = open(os.path.join(docs, rel), encoding="utf-8").read()
        for line, fenced in prose_lines(text):
            h = None if fenced else re.match(r"^(#{1,6})\s+(.*?)\s*#*$", line)
            if not h:
                continue
            title = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h.group(2))
            title = title.replace("`", "").replace("*", "")
            fixed = re.search(r"\{#([\w-]+)\}$", title)
            if fixed:  # `## Title {#id}`: the same id on both sites
                table[fixed.group(1)] = fixed.group(1)
                continue
            a, b = old_id(title), new_id(title)
            key = f"{a}_{old_seen[a]}" if old_seen[a] else a
            old_seen[a] += 1
            if len(h.group(1)) == 1:
                table[key] = ""
                continue
            new_seen[b] += 1
            table[key] = b if new_seen[b] == 1 else f"{b}-{new_seen[b]}"
        result[rel] = table
    return result


# Private-use characters carry through kramdoc what it would rewrite; post() puts them back.
KEPT = {"\ue002": "md", "\ue004": "{vbar}", "\ue005": "{plus}", "\ue006": "\u2013", "\ue007": "\u2014"}
SPAN = re.compile(r"(?<![`\\])(`+)(?!`)((?:(?!\n[ \t>]*\n)[\s\S])+?)(?<!`)\1(?!`)")
DELIMITER = re.compile(r"^\s*(>\s*)?\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
COMMENT = re.compile(r"^\s*<!--.*-->\s*$")
SPECIAL = re.compile(r"""[*_#^~+{<\[\]'"\\|]|\.\.\.|->|=>|<-|<=|--|\((?:C|R|TM)\)|&#?\w+;|://""")


def table_lines(lines):
    found = set()
    for i, line in enumerate(lines):
        if "|" in line and "-" in line and DELIMITER.match(line):
            j = i - 1
            while j < len(lines) and (j <= i or "|" in lines[j]):
                found.add(j)
                j += 1
    return found


def code_span(inner, before, after, in_table):
    """One AsciiDoc code span that shows `inner` letter for letter."""
    if in_table:
        inner = inner.replace("\\|", "|").replace("|", "\\|")
    special = SPECIAL.search(inner)
    edge = inner != inner.strip()
    # AsciiDoc opens no constrained span after ; : } (and a `+` becomes {plus}, which ends in })
    tight = any(c.isalnum() or c in "\"'`" for c in (before, after) if c) or before in tuple(";:}+")
    if not (special or edge or tight):
        return f"`{inner}`"
    if not (edge or tight) and "+" not in inner:
        return f"`+{inner}+`"
    if not (special or edge):
        return f"``{inner}``"
    return "``pass:c[" + inner.replace("]", "\\]") + "]``"


def protect(chunk, spans):
    """Prose between two fences, made safe for kramdoc."""
    chunk = "\n".join(f"\n{l}\n" if COMMENT.match(l) else l for l in chunk.split("\n"))
    tables = table_lines(chunk.split("\n"))

    def hold(m):
        if "<!--" in chunk[chunk.rfind("\n", 0, m.start()) + 1:m.start()]:
            return m.group(0)
        inner = re.sub(r"\n[ \t]*(?:> ?)?", " ", m.group(2))
        if len(m.group(1)) > 1 and inner[:1] == " " == inner[-1:]:
            inner = inner[1:-1]
        row = chunk.count("\n", 0, m.start())
        spans.append((m.group(0), code_span(
            inner, chunk[m.start() - 1:m.start()], chunk[m.end():m.end() + 1], row in tables)))
        return f"\ue100{len(spans) - 1}\ue101"

    held = SPAN.sub(hold, chunk)
    tables = table_lines(held.split("\n"))
    out = []
    for i, line in enumerate(held.split("\n")):
        if not COMMENT.match(line):
            if i not in tables:  # a `|` in wrapped prose would start a table
                line = line.replace("|", "\ue004")
            line = re.sub(r" \+$", " \ue005", line)  # else a hard line break
            line = re.sub("(?<=\ue101)\\+|\\+(?=\ue100)", "\ue005", line)  # `a`+`b` opens a passthrough
            line = line.replace("\u2013", "\ue006").replace("\u2014", "\ue007")
            line = re.sub(r"^(#{1,6} .*?) *\{#([\w-]+)\}\s*$", "\\1 \ue008\\2\ue009", line)
        out.append(line)
    text = "\n".join(out)
    # kramdoc renames `x.md` to `x.adoc` in a link's text too
    text = re.sub(r"\[[^\[\]]*\](?=\()", lambda m: m.group(0).replace(".md", ".\ue002"), text)
    return re.sub(r"<(?!br>|!--|https?:)(?=[A-Za-z/])", "&lt;", text)


def pre(indir):
    held = {}
    for rel in pages:
        lines = open(os.path.join(docs, rel), encoding="utf-8").read().split("\n")
        out, start = [], 0
        if lines[0] == "---":
            start = lines.index("---", 1) + 1
            out = lines[:start]
        spans, chunk = [], []
        for line, fenced in prose_lines("\n".join(lines[start:])):
            if not fenced:
                chunk.append(line)
                continue
            if chunk:
                out.append(protect("\n".join(chunk), spans))
                chunk = []
            out.append(line)
        if chunk:
            out.append(protect("\n".join(chunk), spans))
        held[rel] = spans
        t = os.path.join(indir, rel)
        os.makedirs(os.path.dirname(t), exist_ok=True)
        open(t, "w", encoding="utf-8").write("\n".join(out))
    return held


def kramdoc(work):
    subprocess.run(
        ["docker", "run", "--rm", "--network", "none", "--user", f"{os.getuid()}:{os.getgid()}",
         "-v", f"{work}:/work", "-w", "/work/in", "aad-kramdoc:local", "sh", "-ec",
         'find . -name "*.md" | sort | while read -r f; do mkdir -p "/work/adoc/$(dirname "$f")"; '
         'kramdoc --wrap preserve -o "/work/adoc/${f%.md}.adoc" "$f"; done'],
        check=True)


LINK = r"\b(xref|link):(?!:)([^\[\]\s#`]*[^\[\]\s#`:])(?:#([^\[\]\s`]*))?\["
BLOCKS = r"(^----$.*?^----$|^\.\.\.\.$.*?^\.\.\.\.$)"


def post(adocdir, held):
    table = anchors()
    lost, moved = [], []
    # non-page files beside a page move to the images of its section (D-12)
    for d, dirs, fs in os.walk(docs):
        rel = os.path.relpath(d, docs)
        dirs[:] = [x for x in dirs if x not in ("modules", "node_modules", "supplemental-ui", "rules", "build")]
        for f in fs:
            if f.endswith((".puml", ".svg", ".png", ".jpg")):
                src = os.path.normpath(os.path.join(rel, f))
                dst = os.path.join(imagesdir, src)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                shutil.move(os.path.join(docs, src), dst)
                moved.append(src)

    for rel in pages:
        here = os.path.dirname(rel)
        text = open(os.path.join(adocdir, rel[:-3] + ".adoc"), encoding="utf-8").read()

        def frag_of(target, frag):
            if not frag:
                return ""
            if frag not in table.get(target, {}):
                lost.append(f"{rel}: anchor {target}#{frag}")
                return "#" + frag
            new = table[target][frag]
            return "#" + new if new else ""

        def link(m):
            path, frag = m.group(2), m.group(3) or ""
            if path.startswith(("http", "mailto:")):
                return m.group(0)
            if m.group(1) == "xref" and path.endswith(".adoc"):
                path = path[:-5] + ".md"
            target = os.path.normpath(os.path.join(here, path))
            index = os.path.normpath(os.path.join(target, "README.md"))
            if target == ".":
                target = "index.md"
            elif index in pages:
                target = index
            if target in pages:
                return f"xref:{newname(target)}{frag_of(target, frag)}["
            if target in moved:
                full = f"{ROOT}/images/{target}"
                kind = "blob"
            else:
                full = os.path.normpath(os.path.join("docs", target))
                if full.startswith("..") or not os.path.exists(os.path.join(repo, full)):
                    lost.append(f"{rel}: missing target {full}")
                kind = "tree" if os.path.isdir(os.path.join(repo, full)) else "blob"
            return f"link:{GH}/{kind}/develop/{full}{'#' + frag if frag else ''}["

        def token(m):
            if m.group("link"):
                return link(re.match(LINK, m.group("link")))
            return "<<" + frag_of(rel, m.group("self")[2:-1])[1:] + ","

        chunks = re.split(BLOCKS, text, flags=re.M | re.S)
        for i, chunk in enumerate(chunks):
            listing = i % 2
            if not listing:
                chunk = re.sub(rf"(?P<link>{LINK})|(?P<self><<[^,<>\s`]+,)", token, chunk, flags=re.M)
                chunk = re.sub(r"^(=+ .*?) *\ue008([\w-]+)\ue009$", r"[#\2]\n\1", chunk, flags=re.M)
            # a span inside a listing block goes back as the source wrote it
            chunk = re.sub("\ue100(\\d+)\ue101", lambda m: held[rel][int(m.group(1))][0 if listing else 1], chunk)
            for mark, was in KEPT.items():
                chunk = chunk.replace(mark, {"{vbar}": "|", "{plus}": "+"}.get(was, was) if listing else was)
            chunks[i] = chunk
        text = "".join(chunks)

        def image(m):
            target = os.path.normpath(os.path.join(here, m.group(1)))
            if not os.path.exists(os.path.join(imagesdir, target)):
                lost.append(f"{rel}: missing image {target}")
            return f"image:{m.group(0)[6:].split(m.group(1))[0]}{target}["

        text = re.sub(r"image::?([^\[\s]+)\[", image, text)
        t = os.path.join(pagesdir, newname(rel))
        os.makedirs(os.path.dirname(t), exist_ok=True)
        open(t, "w", encoding="utf-8").write(text)
        os.remove(os.path.join(docs, rel))

    print("pages", len(pages), "moved", moved, "unmapped", len(lost))
    for x in lost:
        print("  ", x)
    return table


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="aad-convert.") as work:
        held = pre(os.path.join(work, "in"))
        kramdoc(work)
        post(os.path.join(work, "adoc"), held)
```

## Defects found and how the script treats each

All are handled by the script; none needs a hand fix. "Trial" marks a defect that
`inputs/kramdoc-trial/` had already found.

| Defect of a plain `kramdoc` run | Treatment | Found |
|---|---|---|
| `.md` links: relative `xref:` or `link:…md#a`, which Antora rejects | module-relative `xref:`, `README.md` to `index.adoc` | trial |
| Link to a file outside the site: a dead `xref` | GitHub address on `develop` | trial |
| Anchor ids differ between MkDocs and Antora | map below; a page's title has no id, so the fragment is dropped | trial |
| `<placeholder>` in prose becomes a garbled passthrough | `<` escaped before `kramdoc` | trial |
| Code spans lose `_ * # +`, spaces at an edge, `<<…>>`, `...`, `->`; a `\|` in one splits a cell | every span is held back from `kramdoc` and written as `` `x` ``, `` `+x+` `` or `pass:c[]` | trial, widened |
| Table glued to a comment stays Markdown | blank lines round comments | trial |
| Em dash and en dash both become `--` | held back, restored as written | new (en dash) |
| `kramdoc` renames `x.md` to `x.adoc` in a link's text | held back | new |
| Explicit heading id `{#verb-roster}` is lost | written as `[#verb-roster]` | new |
| A line ending in ` +` becomes a hard line break and loses the `+` | written `{plus}` | new |
| `+` between two code spans opens a passthrough (backticks show) | written `{plus}`, the spans unconstrained | new |
| Wrapped prose holding `\|` becomes a false table (`creating-skills`) | written `{vbar}` outside tables | trial hand fix |
| `# -- <reason>` leaves a stray passthrough (`upgrading-to-5`) | covered by the code span rule | trial hand fix |

## Source against result

Method: built the old site with MkDocs (the repository's `.venv`) and the new one with Antora from
the same commit, then compared each article page by page: words and punctuation in order, code
blocks, inline code spans, bold, italic, quotes, list items, tables, links, images, diagrams, the
numbers of ordered items, and in-site anchors. The comparison was a throwaway check and is not
needed to replay the conversion.

Code blocks, code spans, bold, italic, tables, images, diagrams and ordered numbers are equal on all
99 pages. What differs:

| Difference | Pages | Judgement |
|---|---|---|
| Straight apostrophe shows curly; `...` and `->` in prose may show as one glyph (Asciidoctor typography; ignored by the comparison) | many | same words |
| `- ` and `1. ` lines that MkDocs showed as literal text are now lists, with the source's numbers | `architecture-records`, `conformance-and-drift`, `navigator`, `meaningfy-sales/index`, `upgrading-to-5`, `coding-prompt`, `stream-coding-notes` | source intent |
| `<situation>` and other placeholders that MkDocs swallowed as HTML now show | `skill-template` | source intent |
| Bare web addresses are now links | `langfuse-deployment-spec`, `project-structure` | gain |
| Two quote blocks separated by a blank line stay two (MkDocs merged them) | four `playbooks` | source intent |
| Theme footer text of MkDocs | `skill-template` | not page text |

Not verified: how GitHub renders the `.adoc` pages and their anchors, and the look of the pages in a
browser.

## Map of old to new anchors

The 58 anchors that change, read from the two built sites; the other 612 are unchanged. Paths are
the old ones under `docs/` (new paths by D-12). Format: `old -> new`.

`bundles/meaningfy-sales/sales-agent.md`
- `your-sales-configyaml -> your-sales-config-yaml`

`development/README.md`
- `3-lifecycle--skills -> 3-lifecycle-skills`
- `4-lifecycle--agents -> 4-lifecycle-agents`
- `5-documentation-standard--what-every-skill-and-agent-must-carry -> 5-documentation-standard-what-every-skill-and-agent-must-carry`

`development/epic-change-memory-mapping.md`
- `epic--openspec-change-r12 -> epic-openspec-change-r12`
- `memory--orientation-r10-q24--decided -> memory-orientation-r10-q2-4-decided`
- `migration-claudememoryepics--spine-r10 -> migration-claudememoryepics-spine-r10`

`development/external-dependencies.md`
- `external-skill-packs--plugins -> external-skill-packs-plugins`

`development/hook-bindings.md`
- `git-mechanism--one-shared-implementation -> git-mechanism-one-shared-implementation`
- `ci-mechanism--one-shared-pr-check -> ci-mechanism-one-shared-pr-check`
- `agent-mechanism--declared-not-projected -> agent-mechanism-declared-not-projected`
- `mod-mechanism--a-hooks-module-shipped-in-a-bundle -> mod-mechanism-a-hooks-module-shipped-in-a-bundle`

`development/hooks.md`
- `catalogue-63-intents-73-bindings--full-detail-in-inventoryyaml -> catalogue-63-intents-73-bindings-full-detail-in-inventory-yaml`

`development/orca-bot.md`
- `soulmd -> soul-md`

`development/skill-template.md`
- `boundary--related-skills -> boundary-related-skills`

`development/upgrading-to-5.md`
- `the-three-breaking-changes-of-500 -> the-three-breaking-changes-of-5-0-0`
- `from-2x -> from-2-x`
- `from-3x -> from-3-x`
- `from-4x -> from-4-x`
- `move-to-openspec-242 -> move-to-openspec-2-4-2`
- `what-changed-in-the-agentsmd-template -> what-changed-in-the-agents-md-template`
- `the-5x-end-state-element-by-element -> the-5-x-end-state-element-by-element`

`development/workflows.md`
- `build-tier-per-epic--the-spines-main-loop -> build-tier-per-epic-the-spines-main-loop`
- `work-shaping-seed--gated-plan -> work-shaping-seed-gated-plan`
- `command--driving-meaningfy-discipline -> command-driving-meaningfy-discipline`
- `superpowers--spine -> superpowers-spine`

`environment/mcp-setup.md`
- `step-1--decide-what-you-need -> step-1-decide-what-you-need`
- `step-2--open-the-config-file -> step-2-open-the-config-file`
- `step-3--install-the-package-if-any-and-add-its-block -> step-3-install-the-package-if-any-and-add-its-block`
- `step-4--verify -> step-4-verify`

`environment/openspec-setup-guide.md`
- `3-claude-memory-is-a-regenerable-index--the-truth-is-openspecspecs -> 3-claude-memory-is-a-regenerable-index-the-truth-is-openspecspecs`
- `4-agentsmd-canonical--claudemd-is-a-thin-pointer -> 4-agents-md-canonical-claude-md-is-a-thin-pointer`

`environment/setup.md`
- `step-1--check-node -> step-1-check-node`
- `step-2--add-the-skillery-marketplace -> step-2-add-the-skillery-marketplace`
- `step-3--install-the-bundles-for-your-role -> step-3-install-the-bundles-for-your-role`
- `step-4--install-the-external-skills-of-your-bundles -> step-4-install-the-external-skills-of-your-bundles`
- `step-5--meet-the-prerequisites-of-your-bundles -> step-5-meet-the-prerequisites-of-your-bundles`
- `step-6--verify -> step-6-verify`
- `optional--recommended -> optional-recommended`

`practice/ai-coding/dod-quality-gates.md`
- `delivery--release -> delivery-release`

`practice/ai-coding/openspec-runbook.md`
- `3-the-seed--epic--plan-authoring-flow -> 3-the-seed-epic-plan-authoring-flow`
- `4-archive--lifecycle -> 4-archive-lifecycle`

`practice/ai-sales/sales-runbook.md`
- `2-discovery--onboarding-discovery-workshop-or-proof-of-value -> 2-discovery-onboarding-discovery-workshop-or-proof-of-value`

`practice/engineering-standards/coding-prompt.md`
- `2-folder--layering-conventions -> 2-folder-layering-conventions`
- `21-root-modules-and-sub-modules -> 2-1-root-modules-and-sub-modules`
- `22-layers-inside-a-sub-module -> 2-2-layers-inside-a-sub-module`
- `23-additional-module-boundary-rules -> 2-3-additional-module-boundary-rules`
- `24-anti-patterns-to-avoid -> 2-4-anti-patterns-to-avoid`
- `3-design-principles-clean-code--solid -> 3-design-principles-clean-code-solid`
- `41-unit-tests-per-layer -> 4-1-unit-tests-per-layer`
- `42-bdd--gherkin-tests -> 4-2-bdd-gherkin-tests`
- `5-tooling--cicd-expectations -> 5-tooling-cicd-expectations`
- `51-schema-based-code-generation -> 5-1-schema-based-code-generation`
- `52-recommended-developer-workflow -> 5-2-recommended-developer-workflow`

`practice/engineering-standards/references/stream-coding-notes.md`
- `-the-clarity-gate-mandatory-between-phase-2--3 -> the-clarity-gate-mandatory-between-phase-2-3`
- `phase-4-quality--iteration-5-of-time -> phase-4-quality-iteration-5-of-time`

`practice/engineering-standards/testing-standard.md`
- `test-data--conftest-conventions -> test-data-conftest-conventions`

`practice/philosophy/art-of-coding-with-an-llm.md`
- `treat-the-llm-as-a-guided-peer--not-a-fast-junior -> treat-the-llm-as-a-guided-peer-not-a-fast-junior`

## Left to later tasks

Links from outside `docs/` whose anchor changes (the script does not touch these files):

| Where | Old | New anchor |
|---|---|---|
| `AGENTS.md:44` | `docs/development/workflows.md#superpowers--spine` | `superpowers-spine` |
| `CONTRIBUTING.md:39` | `docs/development/README.md#3-lifecycle--skills` | `3-lifecycle-skills` |
| `tools/skill_inventory.py:828` | `environment/setup.md#step-6--verify` | `step-6-verify` |

- `architecture/modules/architecture/pages/index.adoc:137` links to `docs/development/README.md`
  by a relative path. The strict build passes, but the built link is broken. It needs an `xref:`.
- `docs/modules/ROOT/pages/development/index.adoc` names
  `docs/development/catalogue-architecture.class.puml` in a code span; the file moves to
  `docs/modules/ROOT/images/development/`.
- `mkdocs.yml`, the drift tests of the generators and the lint rules that read `docs/**/*.md` will
  not hold between 5.3 and the tasks that change them (5.4 to 5.16).
- 5.3's `find docs -name '*.md'` also lists files under `docs/node_modules/`: exclude that folder.

## Real run (task 5.3)

Run on the clean worktree at `28e538bc`, with the script copied verbatim from "Script" above into a
temporary folder. `docs/` pages are unchanged since the rehearsal's `3ed91bfa`.

| Check | Result |
|---|---|
| Script | `pages 99 moved ['development/catalogue-architecture.class.puml'] unmapped 0` |
| Pages | 99 in, 99 `.adoc` out; `index.adoc` replaced the stub of task 5.1 |
| `.md` under `docs/` (without `node_modules/`) | only in `docs/rules/` and `usage-reports/` |
| Strict build, in a throwaway copy of the worktree with its own repository | exit 0, before and after the hand fix |
| Pages rejected and fixed by hand | 0 |

The wording comparison of "Source against result" was not run again.

Hand fix, in `architecture/modules/architecture/pages/index.adoc` (not a converted page), for two
links the conversion broke without a build warning:

- line 106, the `.puml` link: now the GitHub address of the file under
  `docs/modules/ROOT/images/development/`;
- line 137: now `xref:ROOT:development/index.adoc#8-where-things-live`.

Still broken on the same page, and in no file list of `inputs/path-files.txt`: the links to `.md`
paths under `docs/` on lines 101, 130, 133 (two), 135, 186, 213 and 219.
