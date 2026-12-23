"""Check built HTML: broken in-site anchors, leaked AsciiDoc/Markdown syntax, table counts."""
import html
import os
import re
import sys

root = sys.argv[1]
files = {}
for d, _, fs in os.walk(root):
    if "/_" in d:
        continue
    for f in fs:
        if f.endswith(".html") and f != "404.html":
            p = os.path.join(d, f)
            files[os.path.normpath(p)] = open(p, encoding="utf-8").read()
ids = {p: set(re.findall(r'\bid="([^"]+)"', t)) for p, t in files.items()}
bad, leaks, tables = [], [], 0
for p, t in files.items():
    art = re.search(r"<article.*?</article>", t, re.S)
    if not art:
        continue
    a = art.group(0)
    for href in re.findall(r'href="([^"]*#[^"]*)"', a):
        if href.startswith(("http", "mailto:")):
            continue
        path, frag = href.split("#", 1)
        q = os.path.normpath(os.path.join(os.path.dirname(p), path)) if path else p
        if path.endswith("/"):
            q = os.path.join(q, "index.html")
        if frag and frag not in ids.get(q, set()):
            bad.append((os.path.relpath(p, root), href))
    tables += len(re.findall(r"<table", a))
    bare = re.sub(r"<(pre|code)\b.*?</\1>", "", a, flags=re.S)
    text = html.unescape(re.sub(r"<[^>]+>", "", bare))
    for m in re.finditer(r"xref:|link:\S|\|===|\[#[\w-]+\]|<<[\w-]+,|\+\+\+|\*\*\w|\]\([^)]*\)|^\|.*\|.*$|\{blank\}|&lt;", text, re.M):
        leaks.append((os.path.relpath(p, root), text[max(0, m.start() - 40):m.end() + 40].replace("\n", " ")))
print("html pages", len(files), "tables", tables)
print("broken anchors", len(bad))
for b in bad[:30]:
    print("  ", *b)
print("leaks", len(leaks))
for x in leaks[:30]:
    print("  ", *x)
