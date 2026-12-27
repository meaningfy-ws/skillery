"""Lean-standard checks: the prose budget of a skill and the pointers to its references. Each
check is `(repo: Path) -> list[str]`, [] when clean."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import unquote

import yaml

from tools.repo_lint.reading import (
    _FENCE,
    _FRONTMATTER,
    _HEADING,
    PROSE_BUDGET,
    SKILL_BUDGET_FILE,
    _body,
    _skill_dirs,
    _skill_paths,
)

# ------------------------------------------------- the lean standard (lean-skills D-3 to D-5)
_BUDGET_CHECK, _POINTERS_CHECK = "budget", "pointers"
_EXEMPTIONS = (_BUDGET_CHECK, _POINTERS_CHECK)
_HEADING_BLOCK = "heading"  # a block's kind; every other block is "text"
_URL_MARK = "://"
_QUOTE = re.compile(r"^\s*>\s?")
_LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
_TABLE_SEP = re.compile(r"^\s*\|?\s*:?-{3,}")
# One pass in reading order: a link, else a code span, else a path-like word.
_MENTION = re.compile(
    r"\[[^\]]*\]\((?P<link><[^>]*>|(?:[^()]|\([^()]*\))+)\)"
    r"|(?P<tick>`+)(?P<code>.+?)(?P=tick)|(?P<bare>[\w./-]+)"
)
_SENTENCE_END = re.compile(r"[.!?](?=\s|$)")
_CLOSING_LIST = re.compile(
    r"\b(references|see also|further reading|resources|supporting materials?)\b", re.I
)
_PTR, _OTHER = "\x01", "\x02"  # placeholders: a pointer; any other link or code span
_POINTER_FORM = re.compile(
    rf"^(read|open) {_PTR}(, {_PTR})*( and {_PTR})? (when|if|before|after|while|once|whenever|until|unless) "
    r".+?: it (adds|gives|holds) .+$",
    re.I,
)
_POINTER_RULE = '"Read <file> when <situation>: it adds <what>."'


def _skill_budget(repo: Path) -> tuple[dict[str, list[str]], dict[str, str], str | None]:
    """skill-budget.yaml as (pending, over_budget, the malformed-file error); empty when absent."""
    path = repo / SKILL_BUDGET_FILE
    if not path.exists():
        return {}, {}, None
    try:
        doc = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (yaml.YAMLError, UnicodeDecodeError) as e:
        return {}, {}, f"not valid YAML ({str(e).splitlines()[0]})"
    doc = {} if doc is None else doc
    if not isinstance(doc, dict):
        return {}, {}, "the top level is not a mapping of pending and over_budget"
    extra = sorted(str(k) for k in doc if k not in ("pending", "over_budget"))
    if extra:
        return {}, {}, f"unknown top-level key {extra[0]}"
    pending, over = doc.get("pending") or {}, doc.get("over_budget") or {}
    if not isinstance(pending, dict) or not isinstance(over, dict):
        return {}, {}, "pending and over_budget must be mappings"
    bad = _budget_entry_error(pending, over)
    if bad:
        return {}, {}, bad
    return (
        {str(k): v for k, v in pending.items()},
        {str(k): (v or "").strip() for k, v in over.items()},
        None,
    )


def _budget_entry_error(pending: dict[str, object], over: dict[str, object]) -> str | None:
    """The first malformed entry of skill-budget.yaml, the pending ones before the over_budget ones."""
    for name, checks in pending.items():
        if not isinstance(checks, list) or not checks:
            return f"{name}: pending needs a non-empty list of checks"
        unknown = [c for c in checks if c not in _EXEMPTIONS]
        if unknown:
            return f"{name}: {unknown[0]} is not a check (budget, pointers)"
        if len(set(checks)) != len(checks):
            return f"{name}: a check is named twice"
    for name, reason in over.items():
        if reason is not None and not isinstance(reason, str):
            return f"{name}: the reason for its exception is not text"
    return None


def _prose_size(skill_md: Path) -> tuple[int, int]:
    """(body bytes, bytes of every file under references/): D-1, sized by bytes, never decoded."""
    refs = skill_md.parent / "references"
    ref_bytes = (
        sum(p.stat().st_size for p in refs.rglob("*") if p.is_file()) if refs.is_dir() else 0
    )
    return len(_body(skill_md.read_text(encoding="utf-8")).encode()), ref_bytes


_Block = tuple[str, list[tuple[int, str]]]  # (kind, [(file line, text)])


def _unquoted(line: str) -> str:
    """The line without its blockquote markers."""
    while q := _QUOTE.match(line):
        line = line[q.end() :]
    return line


def _closed(cur: list[tuple[int, str]]) -> list[_Block]:
    """The text block of the lines gathered so far; none when there are none."""
    return [("text", cur)] if cur else []


def _cell_blocks(n: int, line: str) -> list[_Block]:
    """One text block per cell of a table line; none for the separator line."""
    if _TABLE_SEP.match(line):
        return []
    return [("text", [(n, cell)]) for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def _body_blocks(text: str) -> list[_Block]:
    """The body's blocks (D-5) as (kind, [(file line, text)]): a heading, a paragraph, a list item with
    its continuation lines, or a table cell. Fenced code is skipped, blockquote markers stripped."""
    m = _FRONTMATTER.match(text)
    base = text[: m.end()].count("\n") + 1 if m else 1  # file line of the body's first line
    body = text[m.end() :] if m else text
    blocks: list[_Block] = []
    cur: list[tuple[int, str]] = []
    fence = None
    for i, raw in enumerate(body.split("\n")):
        n = base + i
        line = _unquoted(raw)
        if fence:  # closed only by a run of the same character, at least as long
            fence = (
                None
                if re.fullmatch(rf"\s*{re.escape(fence[0])}{{{len(fence)},}}\s*", line)
                else fence
            )
            continue
        f, h, li = _FENCE.match(line), _HEADING.match(line), _LIST_ITEM.match(line)
        if f or h or li or not line.strip() or line.lstrip().startswith("|"):
            blocks += _closed(cur)
            cur = []
        if f:
            fence = f.group(1)
        elif h:
            blocks.append((_HEADING_BLOCK, [(n, h.group(1))]))
        elif line.lstrip().startswith("|"):
            blocks += _cell_blocks(n, line)
        elif li:
            cur = [(n, line[li.end() :])]
        elif line.strip():
            cur.append((n, line))
    return blocks + _closed(cur)


def _sentences(text: str) -> list[str]:
    """Split on `.`, `!`, `?` followed by whitespace or the end, never after `e.g` or `i.e`."""
    out, pos = [], 0
    for m in _SENTENCE_END.finditer(text):
        if not re.search(r"\b(e\.g|i\.e)$", text[: m.start()], re.I):
            out.append(text[pos : m.end()])
            pos = m.end()
    return out + [text[pos:]]


@dataclass(frozen=True)
class _OwnReferences:
    """The files under one skill's references/ folder, as resolved paths and as bare names."""

    skill_dir: Path
    own: frozenset[Path]
    names: frozenset[str]

    def holds(self, target: str) -> bool:
        rel = unquote(target.split("#")[0]).strip()
        return bool(rel) and _URL_MARK not in rel and (self.skill_dir / rel).resolve() in self.own


def _marked_line(n: int, line: str, found: list[tuple[int, str]], refs: _OwnReferences) -> str:
    """The line with each pointer replaced by `_PTR` and noted in `found` as (line, path as written),
    and every other link or code span replaced by `_OTHER`."""

    def ptr(path: str) -> str:
        found.append((n, path))
        return _PTR

    def mention(m: re.Match[str]) -> str:
        if m["link"] is not None:
            raw = m["link"]
            target = raw[1:-1] if raw.startswith("<") else (raw.split() or [""])[0]
            return ptr(target.split("#")[0]) if refs.holds(target) else _OTHER
        if m["code"] is not None:
            c = m["code"].strip()
            return ptr(c) if c in refs.names or refs.holds(c) else _OTHER
        tok = m["bare"]
        core = tok.rstrip(".")
        return ptr(core) + tok[len(core) :] if core in refs.names or refs.holds(core) else tok

    return _MENTION.sub(mention, line)


def _pointer_errors(repo: Path, skill: str) -> list[str]:
    """D-5: every mention of a file in the skill's own references/ sits in a sentence "Read P when
    <situation>: it adds <what>."; no heading closes the body with a list of references."""
    skill_md = _skill_paths(repo)[skill]
    folder = skill_md.parent / "references"
    own = frozenset(p.resolve() for p in folder.rglob("*")) if folder.is_dir() else frozenset()
    refs = _OwnReferences(skill_md.parent, own, frozenset(p.name for p in own if p.is_file()))
    out: list[str] = []
    for kind, lines in _body_blocks(skill_md.read_text(encoding="utf-8")):
        found: list[tuple[int, str]] = []  # (line, path as written), in reading order
        marked = [_marked_line(n, line, found, refs) for n, line in lines]
        if kind == _HEADING_BLOCK:
            heading = lines[0][1]
            out += [f"{skill}: line {n}: pointer to {p} is not {_POINTER_RULE}" for n, p in found]
            if _CLOSING_LIST.search(marked[0]):  # its words, not a path it names
                out.append(
                    f'{skill}: line {lines[0][0]}: heading "{heading}" closes the body with a list '
                    "of references"
                )
            continue
        text = re.sub(r"\s+", " ", re.sub(r"\*+|(?<!\w)_+|_+(?!\w)", "", " ".join(marked))).strip()
        for sentence in _sentences(text):
            k = sentence.count(_PTR)
            here, found = found[:k], found[k:]
            if k and not _POINTER_FORM.match(sentence.strip()):
                out += [
                    f"{skill}: line {n}: pointer to {p} is not {_POINTER_RULE}" for n, p in here
                ]
    return out


def prose_budget(repo: Path) -> list[str]:
    """D-3/D-4: body plus references within PROSE_BUDGET unless exempt in skill-budget.yaml; this
    check owns every error about that file, so a stale or unknown entry cannot stay."""
    pending, over, bad = _skill_budget(repo)
    if bad:
        return [f"{SKILL_BUDGET_FILE}: {bad}"]
    paths = _skill_paths(repo)
    out = [
        f"{SKILL_BUDGET_FILE}: {n} is not a skill" for n in sorted({*pending, *over} - set(paths))
    ]
    out += [
        f"{SKILL_BUDGET_FILE}: {n} is exempt from the budget twice (pending and over_budget)"
        for n in sorted(set(pending) & set(over))
        if _BUDGET_CHECK in pending[n]
    ]
    for name, md in paths.items():
        body, refs = _prose_size(md)
        total, exempt = body + refs, pending.get(name, [])
        if name in over:
            if not over[name]:
                out.append(f"{SKILL_BUDGET_FILE}: {name} has no reason for its exception")
            elif total <= PROSE_BUDGET:
                out.append(
                    f"{SKILL_BUDGET_FILE}: {name} is within budget ({total} bytes); remove its exception"
                )
        stale = [
            c
            for c in _EXEMPTIONS
            if c in exempt
            and (total <= PROSE_BUDGET if c == _BUDGET_CHECK else not _pointer_errors(repo, name))
        ]
        if stale:
            out.append(
                f"{SKILL_BUDGET_FILE}: {name} passes {', '.join(stale)}; remove it from pending"
            )
        if total > PROSE_BUDGET and _BUDGET_CHECK not in exempt and name not in over:
            out.append(
                f"{name}: prose is {total} bytes (body {body}, references {refs}); budget {PROSE_BUDGET}"
            )
    return out


def reference_pointers(repo: Path) -> list[str]:
    """D-5 on every skill not pending for `pointers`; silent while skill-budget.yaml is malformed
    (prose_budget reports that once)."""
    pending, _, bad = _skill_budget(repo)
    if bad:
        return []
    return [
        e
        for name in _skill_dirs(repo)
        if _POINTERS_CHECK not in pending.get(name, [])
        for e in _pointer_errors(repo, name)
    ]
