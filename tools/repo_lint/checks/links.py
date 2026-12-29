"""Link checks: AsciiDoc pages, broken links, the purpose of a groomed spec, and the fixer of spec
links. Each check is `(repo: Path) -> list[str]`, [] when clean."""

from __future__ import annotations

import os
import re
from collections.abc import Callable, Iterator
from functools import partial
from pathlib import Path
from urllib.parse import unquote

from tools import skill_inventory
from tools.repo_lint.reading import _ADOC_SUFFIX, _MD_LINK, _adoc_prose, _iter_text_files

# Authoring/illustrative docs whose "links" are placeholder examples, not
# navigation: the skill template, the authoring guides, and skill reference
# files. Navigational docs (README, docs/, SKILL.md, plan files) are still
# checked — that is where a moved file leaves a real dangling link.
_TEMPLATE_DIR, _REFERENCES_DIR = "template", "references"


def _is_illustrative(rel_parts: tuple[str, ...]) -> bool:
    # templates carry placeholder links (`references/<question-it-answers>.md`)
    return (
        rel_parts[0] == _TEMPLATE_DIR
        or rel_parts[-1].endswith("-template.md")
        or _REFERENCES_DIR in rel_parts
    )


# ------------------------------------------------- AsciiDoc pages (architecture-as-docs D-13)
_ADOC_CODE_SPAN = re.compile(r"(`+)(?:(?!\n\n).)+?\1", re.DOTALL)
# `xref:target[`, `<<target>>`, `<<target,text>>`
_ADOC_REF = re.compile(r"\bxref:([^\[\s]+)\[|<<([\w.:/#$@-]+)(?:>>|,)")
_ADOC_FILE_LINK = re.compile(r"\blink:(?!:)([^\[\s]+)\[")
_ADOC_ID = re.compile(
    r"\[\[([\w.:-]+)|\[[\w]*#([\w.:-]+?)(?=[\]%,.])|\[id=\"?([\w.:-]+)|\banchor:([\w.:-]+)\["
)
_ADOC_HEADING = re.compile(r"^={2,6}[ \t]+(.+?)[ \t]*$")


def _adoc_section_id(title: str) -> str:
    """The id Asciidoctor gives a heading with `idprefix: ''` and `idseparator: '-'` (the playbooks)."""
    title = re.sub(r"(?:\b(?:xref|link|pass):|\bhttps?://)[^\s\[]*\[([^\]]*)\]", r"\1", title)
    title = re.sub(r"\{(?:vbar|plus)\}|(?<!\w)_+|_+(?!\w)|&#?\w+;", "", title.lower())
    title = re.sub(r"[^ \w\-.]+", "", title)
    return re.sub(r"[ .\-]+", "-", title).strip("-")


def _adoc_anchors(text: str) -> set[str]:
    """Every id a page offers: the ones it writes, and one per section heading that has none."""
    prose = _adoc_prose(text)
    ids = {next(filter(None, m.groups())) for m in _ADOC_ID.finditer(prose)}
    previous = ""
    seen: dict[str, int] = {}
    for line in prose.splitlines():
        heading = _ADOC_HEADING.match(line)
        if heading and not _ADOC_ID.match(previous):
            slug = _adoc_section_id(heading[1])
            seen[slug] = seen.get(slug, 0) + 1
            ids.add(slug if seen[slug] == 1 else f"{slug}-{seen[slug]}")
        if line.strip():
            previous = line
    return ids


_XREF_UNRESOLVED_MARKS = ("$", "@")  # a resource family (`attachment$`), a version (`2.0@`)
_ANTORA_MODULES = "modules"


def _xref_pages(page: Path, target: str) -> list[Path] | None:
    """The files an xref target may name; None for a resource this check does not resolve (another
    component, a version, an attachment). A module's pages may sit in several components' folders."""
    *prefix, path = target.split(":")
    if len(prefix) > 1 or any(mark in target for mark in _XREF_UNRESOLVED_MARKS):
        return None
    parts = page.parts
    if _ANTORA_MODULES not in parts or path.startswith("./"):
        return [page.parent / path]
    at = len(parts) - 1 - parts[::-1].index(_ANTORA_MODULES)
    component = Path(*parts[:at])
    module = prefix[0] if prefix else parts[at + 1]
    return [p / path for p in sorted(component.parent.glob(f"*/modules/{module}/pages"))]


# A link to a file or a folder of this repository, by its address on GitHub; the punctuation of a
# sentence around a bare address is not part of it.
_REPO_LINK = re.compile(
    rf"{re.escape(skill_inventory.GITHUB)}/(blob|tree)/develop/"
    r"""([^\s\[\]()<>"'*|#?]*[^\s\[\]()<>"'*|#?.,;:!_])(?:[#?][^\s\[\]()<>"'*|]*)?"""
)
_FILE_ADDRESS = "blob"  # GitHub's address of a file; `tree` is a folder's


def _broken_repo_links(repo: Path, text: str) -> list[str]:
    """The addresses on GitHub in `text` that name no file (`blob`) or no folder (`tree`) of this repository."""
    return [
        m[0]
        for m in _REPO_LINK.finditer(text)
        if not (
            (repo / unquote(m[2])).is_file()
            if m[1] == _FILE_ADDRESS
            else (repo / unquote(m[2])).is_dir()
        )
    ]


def _broken_adoc_refs(
    skillery: Path, page: Path, anchors: dict[Path, set[str]], place: Callable[[Path], Path]
) -> list[str]:
    """The targets of a page that name no file, or an anchor the file lacks. Antora's strict build
    checks neither an anchor nor a page outside the site."""
    prose = _ADOC_CODE_SPAN.sub("", _adoc_prose(page.read_text(encoding="utf-8")))
    out = _broken_repo_links(skillery, prose)
    out += [
        t
        for t in _ADOC_FILE_LINK.findall(prose)
        if not re.match(r"[a-z]+:|\{", t)
        and not place(page.parent / unquote(t.split("#")[0])).exists()
    ]
    for m in _ADOC_REF.finditer(prose):
        target = m[1] or m[2]
        if m[2] and re.fullmatch(r"[A-Z][A-Z0-9_]*", target):
            continue  # `<<PROJECT_NAME>>`: a template's placeholder
        path, mark, fragment = target.partition("#")
        if not mark and not path.endswith(".adoc"):
            path, fragment = "", path  # `<<id>>`, `xref:id[]`: an anchor of this page
        files = _xref_pages(page, path) if path else [page]
        if files is None:
            continue
        found = next((f for f in map(place, files) if f.is_file()), None)
        if found is not None and fragment and found not in anchors:
            anchors[found] = _adoc_anchors(found.read_text(encoding="utf-8"))
        if found is None or (fragment and fragment not in anchors[found]):
            out.append(target if path else f"#{fragment}")
    return out


def broken_targets(
    repo: Path, skillery: Path, place: Callable[[Path], Path] = lambda path: path
) -> Iterator[tuple[Path, str]]:
    """Each broken link under `repo` as (file, target); an address on GitHub is looked up in the
    checkout `skillery`, any other target where `place` says that its path really is."""
    anchors: dict[Path, set[str]] = {}
    for md in _iter_text_files(repo):
        if _is_illustrative(md.relative_to(repo).parts):
            continue
        if md.suffix == _ADOC_SUFFIX:
            yield from ((md, t) for t in _broken_adoc_refs(skillery, md, anchors, place))
            continue
        for target in _MD_LINK.findall(md.read_text(encoding="utf-8")):
            yield from ((md, t) for t in _broken_repo_links(skillery, target))
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            rel = unquote(target.split("#")[0])
            if rel and not place(md.parent / rel).exists():
                yield md, target


def broken_links(repo: Path) -> list[str]:
    """A link to a file of this repository that does not exist: Markdown links, and in AsciiDoc pages
    `xref:`, `<<…>>` and `link:`, whose anchors are checked too (D-13). An address on GitHub counts
    when it names `develop`."""
    return [f"{file.relative_to(repo)} -> {target}" for file, target in broken_targets(repo, repo)]


# Top-level repo dirs a spec may link into; bounds the auto-fixer so it never
# rewrites an incidental same-named sibling file.
_LINKABLE_TOPDIRS = {"skills", "docs", "openspec", "agents", "tools", "tests", "architecture"}
_ARCHIVE_PLACEHOLDER = "TBD - created by archiving"  # the Purpose `openspec archive` writes


def groomed_spec_purpose(repo: Path) -> list[str]:
    """Archived specs must have their Purpose groomed, not left as the archive
    placeholder. The `openspec archive` step writes a `TBD - created by archiving`
    Purpose that `validate --strict` does not catch; this does."""
    specs = repo / "openspec" / "specs"
    if not specs.exists():
        return []
    return [
        f"{s.relative_to(repo)}: Purpose still holds the archive placeholder"
        for s in sorted(specs.glob("**/spec.md"))
        if _ARCHIVE_PLACEHOLDER in s.read_text(encoding="utf-8")
    ]


_REL_LINK = re.compile(r"\]\(((?:\.\./)+)([^)#]+?)(#[^)]*)?\)")


def normalize_spec_links(repo: Path) -> list[str]:
    """Auto-fix: rewrite `(../)+<topdir>/...` links under openspec/specs/ to the
    correct depth for the file's location. `openspec archive` copies a delta's
    relative links verbatim, so a delta two levels deeper than its merged home
    leaves over-deep links; this recomputes them. Returns the fixes applied and
    writes them in place."""
    specs = repo / "openspec" / "specs"
    if not specs.exists():
        return []
    fixes: list[str] = []

    def repl(spec: Path, m: re.Match[str]) -> str:
        up, rest, anchor = m.group(1), m.group(2), m.group(3) or ""
        if rest.split("/")[0] not in _LINKABLE_TOPDIRS:
            return m.group(0)
        target = repo / rest
        if not target.exists():
            return m.group(0)
        correct = os.path.relpath(target, spec.parent)
        if correct != up + rest:
            fixes.append(f"{spec.relative_to(repo)}: {up}{rest} -> {correct}")
        return f"]({correct}{anchor})"

    for spec in sorted(specs.glob("**/spec.md")):
        text = spec.read_text(encoding="utf-8")
        new = _REL_LINK.sub(partial(repl, spec), text)
        if new != text:
            spec.write_text(new, encoding="utf-8")
    return fixes
