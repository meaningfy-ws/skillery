"""Throwaway prototype.  pre <repo> <indir>  |  post <repo> <adocdir> <pagesdir> <imagesdir>"""
import collections
import os
import re
import shutil
import sys

GH = "https://github.com/meaningfy-ws/skillery"
mode, repo = sys.argv[1], sys.argv[2]
docs = os.path.join(repo, "docs")
pages = []
for d, _, fs in os.walk(docs):
    rel = os.path.relpath(d, docs)
    if rel.split(os.sep)[0] == "rules" or "usage-reports" in rel:
        continue
    pages += [os.path.normpath(os.path.join(rel, f)) for f in fs if f.endswith(".md")]
pages.sort()
FENCE = re.compile(r"^\s*(?:>\s*)?(`{3,}|~{3,})")


def pymd(h):
    h = re.sub(r"<[^>]+>", "", h).strip().lower()
    return re.sub(r"[^\w\- ]", "", h).replace(" ", "-")


def adoc(h):
    h = re.sub(r"<[^>]+>|[^ \w\-.]+", "", h.strip().lower())
    return re.sub(r"[ .\-]+", "-", h).strip("-")


def pre(indir):
    for rel in pages:
        lines = open(os.path.join(docs, rel), encoding="utf-8").read().split("\n")
        out, fence = [], None
        start = 0
        if lines[0] == "---":
            start = lines.index("---", 1) + 1
            out = lines[:start]
        for line in lines[start:]:
            m = FENCE.match(line)
            if fence:
                if m and m.group(1).startswith(fence):
                    fence = None
                out.append(line)
                continue
            if m:
                fence = m.group(1)
                out.append(line)
                continue
            if re.match(r"^\s*<!--.*-->\s*$", line):
                out += ["", line, ""]
                continue
            out.append(line)
        # escape <placeholder> outside fences and code spans (a span may wrap over two lines)
        parts = re.split(
            r"(^[ \t>]*(?:```|~~~)[\s\S]*?^[ \t>]*(?:```|~~~)[`~]*[ \t]*$|``.+?``|`(?:[^`\n]|\n(?!\s*\n))*`)",
            "\n".join(out[start:]), flags=re.M)
        for i in range(0, len(parts), 2):
            parts[i] = re.sub(r"<(?!br>|!--|https?:)(?=[A-Za-z/])", "&lt;", parts[i])
        for i in range(1, len(parts), 2):
            # a wrapped span whose second line starts with <name> reads as an HTML block
            if parts[i].startswith("`") and not parts[i].startswith("```") and "<" in parts[i]:
                parts[i] = re.sub(r"\n[ \t]*", " ", parts[i])
        out = out[:start] + ["".join(parts)]
        t = os.path.join(indir, rel)
        os.makedirs(os.path.dirname(t), exist_ok=True)
        open(t, "w", encoding="utf-8").write("\n".join(out))
    print("pre", len(pages))


def anchors():
    result = {}
    for rel in pages:
        table, sp, sa, fence = {}, collections.Counter(), collections.Counter(), None
        for line in open(os.path.join(docs, rel), encoding="utf-8").read().split("\n"):
            m = FENCE.match(line)
            if fence:
                if m and m.group(1).startswith(fence):
                    fence = None
                continue
            if m:
                fence = m.group(1)
                continue
            h = re.match(r"^#{1,6}\s+(.*?)\s*#*$", line)
            if h:
                text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h.group(1)).replace("`", "").replace("*", "")
                a, b = pymd(text), adoc(text)
                key = a if not sp[a] else f"{a}_{sp[a]}"
                sp[a] += 1
                sa[b] += 1
                table[key] = b if sa[b] == 1 else f"{b}-{sa[b]}"
        result[rel] = table
    return result


def newname(rel):
    base = os.path.basename(rel)
    name = "index" if base == "README.md" else base[:-3]
    if rel.endswith("opsx-runbook.md"):
        name = "openspec-runbook"
    return os.path.normpath(os.path.join(os.path.dirname(rel), name + ".adoc"))


LINK = r"\b(xref|link):(?!:)([^\[\]\s#`]+)(?:#([^\[\]\s`]*))?\["


def post(adocdir, pagesdir, imagesdir):
    table = anchors()
    lost = []
    for rel in pages:
        here = os.path.dirname(rel)
        text = open(os.path.join(adocdir, rel[:-3] + ".adoc"), encoding="utf-8").read()

        def frag_of(target, frag):
            if not frag:
                return ""
            if frag not in table.get(target, {}):
                lost.append(f"{rel}: {target}#{frag}")
            return "#" + table.get(target, {}).get(frag, frag)

        def link(m):
            path, frag = m.group(2), m.group(3) or ""
            if path.startswith(("http", "mailto:")):
                return m.group(0)
            if m.group(1) == "xref" and path.endswith(".adoc"):
                path = path[:-5] + ".md"
            target = os.path.normpath(os.path.join(here, path))
            index = os.path.normpath(os.path.join(target, "README.md"))
            if index in pages:
                target = index
            if target in pages:
                r = newname(target)  # module-relative page id
                return f"xref:{r}{frag_of(target, frag)}["
            full = os.path.normpath(os.path.join("docs", target))
            if not os.path.exists(os.path.join(repo, full)):
                lost.append(f"{rel}: missing {full}")
            kind = "tree" if os.path.isdir(os.path.join(repo, full)) else "blob"
            return f"link:{GH}/{kind}/develop/{full}{'#' + frag if frag else ''}["

        # Leave listing blocks and code spans alone: they hold AsciiDoc and link examples.
        chunks = re.split(r"(^----\n.*?^----$|^\.\.\.\.\n.*?^\.\.\.\.$|`[^`\n\[\]]*(?:\[[^`\n]*)?`(?!\]))", text, flags=re.M | re.S) if False else re.split(r"(^----$.*?^----$|^\.\.\.\.$.*?^\.\.\.\.$)", text, flags=re.M | re.S)
        for i in range(0, len(chunks), 2):
            def literal(span):
                """`x__y__` would lose its underscores to AsciiDoc formatting: pass it through."""
                inner = span[span.index("`") + 1:-1]
                if not inner.startswith("+") and re.search(r"__|\*\*|##|\*[^ `]+\*", inner):
                    return span[: span.index("`") + 1] + f"+{inner}+`"
                return span

            def token(m):
                if m.group("label"):
                    return literal(m.group("label"))
                if m.group("link"):
                    return link(re.match(LINK, m.group("link")))
                if m.group("self"):
                    return "<<" + frag_of(rel, m.group("self")[2:-1])[1:] + ","
                if m.group("code"):
                    # <<NAME>> inside a code span would become a cross reference
                    return literal(m.group("code").replace("<<", "\\<<"))
                return "\u2014"

            chunks[i] = re.sub(
                rf"(?P<link>{LINK})|(?P<self><<[^,<>\s`]+,)|(?P<label>\[`[^`\n]*`)|(?P<code>`[^`\n]*`)|(?P<dash>(?<= )--(?= |$)|(?<=^\| )--$)",
                token, chunks[i], flags=re.M)
        text = "".join(chunks)

        def image(m):
            target = os.path.normpath(os.path.join(here, m.group(1)))
            os.makedirs(os.path.dirname(os.path.join(imagesdir, target)), exist_ok=True)
            shutil.copy(os.path.join(docs, target), os.path.join(imagesdir, target))
            return f"image::{target}["

        text = re.sub(r"image::([^\[]+)\[", image, text)
        t = os.path.join(pagesdir, newname(rel))
        os.makedirs(os.path.dirname(t), exist_ok=True)
        open(t, "w", encoding="utf-8").write(text)
    print("post", len(pages), "lost anchors/targets", len(lost))
    for x in lost:
        print("  ", x)


if mode == "pre":
    pre(sys.argv[3])
else:
    post(*sys.argv[3:6])
