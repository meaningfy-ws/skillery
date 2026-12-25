"""Per page: tables and code blocks in Markdown vs built HTML, and words lost."""
import collections
import html
import os
import re
import sys

repo, build = sys.argv[1], sys.argv[2]
docs = os.path.join(repo, "docs")
FENCE = re.compile(r"^\s*(?:>\s*)?(`{3,}|~{3,})")
lost_total, n, esc = [], 0, []
for d, _, fs in os.walk(docs):
    rel = os.path.relpath(d, docs)
    if rel.split(os.sep)[0] == "rules" or "usage-reports" in rel:
        continue
    for f in fs:
        if not f.endswith(".md"):
            continue
        r = os.path.normpath(os.path.join(rel, f))
        name = "index" if f == "README.md" else f[:-3].replace("opsx-runbook", "openspec-runbook")
        out = os.path.join(build, os.path.dirname(r), name + ".html")
        n += 1
        md = open(os.path.join(d, f), encoding="utf-8").read()
        md = re.sub(r"\A---\n.*?\n---\n", "", md, flags=re.S)
        prose, code, fence, blocks = [], [], None, 0
        for line in md.split("\n"):
            m = FENCE.match(line)
            if fence:
                if m and m.group(1).startswith(fence):
                    fence = None
                else:
                    code.append(line)
            elif m:
                fence = m.group(1)
                blocks += 1
            else:
                prose.append(line)
        tables = sum(1 for l in prose if re.match(r"^\s*(>\s*)?\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)+\|?\s*$", l))
        src = re.sub(r"<!--.*?-->", " ", "\n".join(prose), flags=re.S) + "\n" + "\n".join(code)
        src = re.sub(r"\]\([^)\n]*\)", "] ", src)
        src = re.sub(r"<br>|\{[#:][^}]*\}", " ", src)
        page = open(out, encoding="utf-8").read()
        art = re.search(r"<article.*?</article>", page, re.S).group(0)
        art = re.split(r'<nav class="pagination"', art)[0]
        t2 = len(re.findall(r'<table class="tableblock', art))
        b2 = len(re.findall(r"<pre", art))
        if "&amp;lt;" in art:
            esc.append((r, art.count("&amp;lt;")))
        text = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"</?(code|strong|em|a|span|b)\b[^>]*>", "", art)))
        w = lambda s: collections.Counter(re.findall(r"[A-Za-z0-9]{3,}", re.sub(r"[`*]", "", s)))
        missing = w(src) - w(text)
        if tables != t2 or blocks != b2:
            print("COUNT", r, "tables", tables, t2, "blocks", blocks, b2)
        if missing:
            lost_total.append((sum(missing.values()), r, list(missing)[:8]))
print("pages", n, "pages with words missing", len(lost_total), "double-escaped", esc)
for x in sorted(lost_total, reverse=True)[:30]:
    print("  ", *x)
