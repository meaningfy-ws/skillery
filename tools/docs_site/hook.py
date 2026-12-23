"""MkDocs hook: publish docs/ as it is.

The pages link to files outside docs/ (skills, agents, specs). Such a link, when its target
exists, becomes a link to that file on GitHub at the built commit (DOCS_REF). A link to a missing
file is left alone, so the strict build fails on it. The home page is the repository's README.md.
"""

import os
import posixpath
import re
from pathlib import Path
from urllib.parse import unquote

DOCS = "docs"
HOME = f"{DOCS}/index.md"

_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
# a code span (kept as it is) or the target of an inline link
_INLINE = re.compile(r"(?P<code>(`+).+?\2)|\]\((?P<target>[^()\s]+)(?P<title>\s+\"[^\"]*\")?\)")
_REFERENCE = re.compile(r"^( {0,3}\[[^\]^]+\]:\s+)(\S+)")
_EXTERNAL = re.compile(r"^([a-z][a-z0-9+.-]*:|/|#)", re.IGNORECASE)


def _target(link, source, page, root, repo_url, ref, excluded):
    if _EXTERNAL.match(link):
        return link
    path, hash_, anchor = link.partition("#")
    resolved = posixpath.normpath(posixpath.join(posixpath.dirname(source), unquote(path)))
    file = Path(root, resolved)
    if resolved.startswith("..") or not file.exists():
        return link
    in_docs = resolved.startswith(f"{DOCS}/")
    unpublished = in_docs and excluded(resolved[len(DOCS) + 1:] + ("/" if file.is_dir() else ""))
    if resolved in ("README.md", DOCS):
        resolved = HOME
    elif in_docs and not unpublished and file.is_dir() and (file / "README.md").is_file():
        resolved = f"{resolved}/README.md"
    elif unpublished or file.is_dir() or not in_docs:
        kind = "tree" if file.is_dir() else "blob"
        return f"{repo_url}/{kind}/{ref}/{resolved}{hash_}{anchor}"
    return f"{posixpath.relpath(resolved, posixpath.dirname(page))}{hash_}{anchor}"


def rewrite_links(markdown, source, page, root, repo_url, ref, excluded=lambda path: False):
    """Rewrite the links of `markdown`, written in `source` and published as `page`.

    `excluded` says whether a path inside docs/ (a folder ends in "/") is left out of the site."""

    def inline(match):
        if match["code"]:
            return match[0]
        target = _target(match["target"], source, page, root, repo_url, ref, excluded)
        return f"]({target}{match['title'] or ''})"

    lines, fence = [], None
    for line in markdown.splitlines(keepends=True):
        marker = _FENCE.match(line)
        if fence:
            if marker and marker[1].startswith(fence):
                fence = None
        elif marker:
            fence = marker[1]
        else:
            line = _REFERENCE.sub(
                lambda m: m[1] + _target(m[2], source, page, root, repo_url, ref, excluded), line)
            line = _INLINE.sub(inline, line)
        lines.append(line)
    return "".join(lines)


def _root(config):
    return Path(config["config_file_path"]).parent


def on_files(files, config):
    from mkdocs.structure.files import File

    if not any(files.get_file_from_path(name) for name in ("index.md", "README.md")):
        readme = (_root(config) / "README.md").read_text(encoding="utf-8")
        files.append(File.generated(config, "index.md", content=readme))
    return files


def on_page_markdown(markdown, page, config, files):
    published = f"{DOCS}/{page.file.src_uri}"
    source = "README.md" if page.file.generated_by else published
    spec = config["exclude_docs"]
    return rewrite_links(markdown, source, published, _root(config),
                         config["repo_url"].rstrip("/"), os.environ.get("DOCS_REF", "develop"),
                         spec.match_file if spec else lambda path: False)
