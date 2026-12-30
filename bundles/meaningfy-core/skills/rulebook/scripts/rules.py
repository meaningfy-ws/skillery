#!/usr/bin/env python3
"""rules.py: the one reader and writer of the owner's rule notes (rulebook skill). Stdlib only.

Subcommands: load, cite, check, lint, search, add, update, confirm, retire, renumber, approve, override,
stats, where.
Two stores: the owner's vault (R- ids) and, in a git repository, its docs/rules/ folder (P- ids).
Exit codes: 0 ok; 1 check found a violation or lint found an error; 2 usage error;
3 environment (vault or Langfuse not found or unreachable, or a file not readable); 4 write refused.
The model, the precedence and the note format are explained in ../references/rule-model.md.
"""

from __future__ import annotations

import argparse
import base64
import http.client
import json
import os
import re
import shlex
import sys
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from datetime import date, datetime, timedelta
from pathlib import Path

RULES_DIR = "08 How to/Rules"
PLAYBOOKS_DIR = "08 How to/Playbooks"
PROPOSED_DIR = "00 Inbox/proposed"
MARKS_TEXT = "'08 How to/', or 'How to/' and 'Inbox/',"  # what _is_vault() looks for
PLAYBOOK_FULL_MAX = (
    600  # words: a longer playbook loads as its outline, the owner's text is read on demand
)
TYPES = (
    "trigger",
    "preference",
    "default-with-exception",
    "constraint",
    "procedure",
    "checklist",
    "selection-heuristic",
    "parameter",
    "convention",
    "escalation",
    "quality-criterion",
    "principle",
)
STRENGTHS = {"soft": 1, "default": 2, "hard": 3}
STATUSES = ("idea", "active", "dropped")
REQUIRED = ("id", "type", "strength", "status", "scope", "when", "do", "because", "source", "added")
KEY_ORDER = (
    "kind",
    "id",
    "type",
    "strength",
    "status",
    "scope",
    "when",
    "do",
    "instead_of",
    "slot",
    "value",
    "exception_of",
    "supersedes",
    "check_absent",
    "check_present",
    "because",
    "source",
    "added",
    "approved",
    "last_confirmed",
    "renumbered_from",
    "retired",
    "retired_reason",
    "private",
)
PATTERN_KEYS = ("check_absent", "check_present")
FIELDS = (
    "type",
    "strength",
    "scope",
    "when",
    "do",
    "instead_of",
    "slot",
    "value",
    "exception_of",
    "supersedes",
    "check_absent",
    "check_present",
    "because",
    "source",
)
ID = re.compile(r"R-\d{4}")
REPO_ID = re.compile(r"P-\d{4}")
ANY_ID = re.compile(r"[RP]-\d{4}")
REPO_DIR = "docs/rules"
REPO_GLOB = "P-[0-9][0-9][0-9][0-9] *.md"
LINKS = ("exception_of", "supersedes")
NOTE_NO_VAULT = "NOTE personal rules not loaded: vault not found (set MEANINGFY_VAULT)"
POINTER = (
    "- **Rules:** this repository's rules for agents are in `docs/rules/`. At the start of an activity, "
    "load them with the rulebook skill; change them only through it, by pull request. "
    "Preferences and corrections go to the rulebook, never to the CLI's memory; "
    "project state goes to the spine and the repository's docs."
)
END = "-- end --"
STEWARD_STAMP = ".steward-last"
LANGFUSE_VARS = ("LANGFUSE_BASE_URL", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY")
NUDGE_AFTER_DAYS = 7
MAX_ACTIVE = 30
VAULT = "vault"  # the vault's store label, and the `--store` choice
REPOSITORY = "repository"  # the repository's store label
STORE_REPO = "repo"  # the `--store` choice for the repository
ACTIVE = "active"
DROPPED = "dropped"
ERROR = "ERROR"
WARNING = "WARNING"
DUPLICATE_ID = "duplicate-id"  # a lint code
ANY_ACTIVITY = "activity:*"
CONTEXT_SEP = "="  # KEY=VALUE in --context and in a golden example's tags
DO_FIELD = "do"
SCOPE_FIELD = "scope"
LAST_ATTEMPT = 2  # `add` takes the next free id at most twice


class EnvError(Exception):
    """Exit 3: the vault or Langfuse is not found or not reachable."""


class UsageError(Exception):
    """Exit 2: a usage error argparse cannot catch."""


Usage = UsageError


class RefusedError(Exception):
    """Exit 4: a write would add a lint error, or is a duplicate."""


Refused = RefusedError


# ---------------------------------------------------------------- note format (D-3)

_KEY = re.compile(r"^([A-Za-z_][\w-]*):(?:[ \t]+(.*))?$")
_ITEM = re.compile(r"^\s*-(?:[ \t]+(.*))?$")
_QUOTE = re.compile(r": |#|:$|^[\[\]{}>|*&!%@'\"]|^[-?:](\s|$)|^\s|\s$")
FENCE = "---"  # opens and closes the frontmatter
DOUBLE_QUOTE = '"'
SINGLE_QUOTE = "'"
QUOTES = "'\""
ESCAPE = "\\"
LIST_SEP = ","
QUOTED_MIN = 2  # the shortest quoted scalar: its two quotes


def _scalar(raw: str) -> str:
    raw = raw.strip()
    if len(raw) >= QUOTED_MIN and raw[0] == raw[-1] == DOUBLE_QUOTE:
        return re.sub(r"\\(.)", r"\1", raw[1:-1])
    if len(raw) >= QUOTED_MIN and raw[0] == raw[-1] == SINGLE_QUOTE:
        return raw[1:-1].replace("''", "'")
    if raw[:1] in ("'", '"'):
        raise ValueError(f"unterminated quote: {raw}")
    return raw


def _inline_list(raw: str) -> list[str]:
    items, buf, quote, esc = [], "", None, False
    for ch in raw[1:-1]:
        if quote:
            buf += ch
            if esc:
                esc = False
            elif ch == ESCAPE and quote == DOUBLE_QUOTE:
                esc = True
            elif ch == quote:
                quote = None
        elif ch in QUOTES:
            quote, buf = ch, buf + ch
        elif ch == LIST_SEP:
            items.append(buf)
            buf = ""
        else:
            buf += ch
    items.append(buf)
    return [_scalar(i) for i in items if i.strip()]


def parse_note(text: str) -> tuple[dict, str]:
    """The D-3 subset: `key: scalar`, `key:` + `  - item` lists, inline `[a, b]` lists. Raises ValueError."""
    lines = text.split("\n")
    if lines[0].strip() != FENCE:
        raise ValueError("no frontmatter")
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == FENCE), None)
    if end is None:
        raise ValueError("frontmatter not closed")
    meta: dict = {}
    key = None
    for n, line in enumerate(lines[1:end], 2):
        if not line.strip():
            continue
        item = _ITEM.match(line)
        if item and key is not None and (meta[key] == "" or isinstance(meta[key], list)):
            meta[key] = (meta[key] or []) + [_scalar(item.group(1) or "")]
            continue
        m = _KEY.match(line)
        if not m:
            raise ValueError(f"line {n}: cannot read {line.strip()!r}")
        key, raw = m.group(1), (m.group(2) or "").strip()
        if key in meta:
            raise ValueError(f"line {n}: duplicate key '{key}'")
        meta[key] = _inline_list(raw) if raw.startswith("[") and raw.endswith("]") else _scalar(raw)
    return meta, "\n".join(lines[end + 1 :])


def _fmt(value: str, single: bool = False) -> str:
    if single:
        return "'" + value.replace("'", "''") + "'"
    if value == "" or _QUOTE.search(value):
        return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'
    return value


def dump_note(meta: dict, body: str = "") -> str:
    out = ["---"]
    for k in [k for k in KEY_ORDER if k in meta] + [k for k in meta if k not in KEY_ORDER]:
        v = meta[k]
        if isinstance(v, list):
            out.append(f"{k}:" if v else f"{k}: []")
            out += [f"  - {_fmt(i)}" for i in v]
        elif v is not None:
            out.append(f"{k}: {_fmt(v, k in PATTERN_KEYS)}")
    return "\n".join(out) + "\n---\n" + body


# ---------------------------------------------------------------- vault (D-11)


@dataclass
class Note:
    path: Path
    meta: dict = field(default_factory=dict)
    body: str = ""
    error: str | None = None


def _is_vault(root: Path) -> bool:
    """`How to/` alone is an ordinary folder of a repository, so without its number it counts only beside `Inbox/`."""
    return (root / "08 How to").is_dir() or (
        (root / "How to").is_dir() and (root / "Inbox").is_dir()
    )


def _folder(root: Path, sub: str) -> str:
    """`sub` as this vault names it: without the folder number when the vault holds `How to/` and not the
    numbered folder."""
    if (root / sub.split("/")[0]).is_dir() or not (root / "How to").is_dir():
        return sub
    return re.sub(r"^\d\d ", "", sub)


def find_vault() -> Path:
    env = os.environ.get("MEANINGFY_VAULT")
    root = Path(env) if env else Path.cwd()
    if _is_vault(root):
        return root
    where = f"MEANINGFY_VAULT={env}" if env else "the current directory"
    raise EnvError(
        f"vault not found: {where} has no {MARKS_TEXT} in it. "
        "Set MEANINGFY_VAULT to the vault root, or run from the vault root."
    )


def read_dir(root: Path, sub: str, kind: str = "rule") -> list[Note]:
    notes = []
    for p in sorted((root / _folder(root, sub)).glob(REPO_GLOB if sub == REPO_DIR else "*.md")):
        try:
            meta, body = parse_note(p.read_text(encoding="utf-8"))
        except (ValueError, UnicodeDecodeError) as e:
            notes.append(Note(p, error=str(e)))
            continue
        if meta.get("kind") == kind:
            notes.append(Note(p, meta, body))
    return notes


def read_playbooks(root: Path) -> dict[str, Note]:
    return {
        n.meta.get("activity", ""): n
        for n in read_dir(root, PLAYBOOKS_DIR, "playbook")
        if not n.error
    }


def _vault_or_none() -> Path | None:
    try:
        return find_vault()
    except EnvError:
        return None


def _find_repo(vault: Path | None) -> tuple[Path | None, str]:
    """The repository root (the folder holding .git) and '', or None and why there is no repository store (D-8)."""
    cwd = Path.cwd().resolve()
    root = next((p for p in (cwd, *cwd.parents) if (p / ".git").exists()), None)
    if root is None:
        return None, "no .git found"
    if root == Path.home().resolve():
        return None, "repository root is the home folder"
    inside_vault = vault is not None and cwd.is_relative_to(vault.resolve())
    if inside_vault or any(_is_vault(p) for p in (cwd, *cwd.parents) if p.is_relative_to(root)):
        return None, "this is the vault"
    return root, ""


def find_stores() -> tuple[Path | None, Path | None]:
    """(vault, repository root), each None when absent; never raises. Reads use the repository only when
    its docs/rules/ exists (_read_stores); writes need only the root."""
    vault = _vault_or_none()
    return vault, _find_repo(vault)[0]


def _repo_root() -> Path:
    root, why = _find_repo(_vault_or_none())
    if root is None:
        raise EnvError(f"no repository store: {why}")
    return root


def _read_stores(vault: Path | None, repo: Path | None) -> list[tuple[str, list[Note]]]:
    """(label, notes) of each present store, vault first."""
    out = [("vault", read_dir(vault, RULES_DIR))] if vault else []
    if repo and (repo / REPO_DIR).is_dir():
        out.append(("repository", read_dir(repo, REPO_DIR)))
    return out


def _belongs(label: str, n: Note) -> bool:
    """False for a note whose id has the other store's prefix (D-15 step 1)."""
    rid = "" if n.error else n.meta.get("id", "")
    return not rid.startswith("P-") if label == VAULT else not rid or bool(REPO_ID.fullmatch(rid))


def _cut(meta: dict, ids: set) -> dict:
    """A copy without the links to ids outside the store (D-15 step 2)."""
    return {k: v for k, v in meta.items() if not (k in LINKS and v not in ids)}


def _merged_index(vault: Path | None, repo: Path | None) -> tuple[dict, list[str], list[str]]:
    """Rules by id and active ids over the present stores (vault first), and the SKIPPED lines (D-15).
    With no store present it raises the vault error."""
    stores = _read_stores(vault, repo)
    if not stores:
        find_vault()
    rules: dict = {}
    active: list[str] = []
    skipped: list[str] = []
    for label, notes in stores:
        ok = [n for n in notes if _belongs(label, n)]
        skipped += [f"SKIPPED {n.path.name}: {n.error}" for n in notes if n.error]
        skipped += [
            f"SKIPPED {n.path.name}: id {n.meta['id']} does not belong in the {label} store"
            for n in notes
            if n not in ok
        ]
        own, act = _index(ok)
        rules.update({i: _cut(m, set(own)) for i, m in own.items()})
        active += act
    return rules, active, skipped


def _list(v) -> list[str]:
    return v if isinstance(v, list) else [v] if v else []


def _vocab(pb: Note) -> dict[str, set[str]]:
    out = {}
    for item in _list(pb.meta.get("vocabulary")):
        dim, _, vals = item.partition(":")
        out[dim.strip()] = {v.strip() for v in vals.split("|")}
    return out


# ---------------------------------------------------------------- precedence (D-4)


def _norm(m: dict) -> frozenset[str]:
    return frozenset(t for t in _list(m.get("scope")) if t != ANY_ACTIVITY)


def _excepts(a: str, b: str, rules: dict) -> bool:
    seen, cur = set(), rules[a].get("exception_of")
    while cur and cur not in seen:
        if cur == b:
            return True
        seen.add(cur)
        cur = rules.get(cur, {}).get("exception_of")
    return False


def _beats(a: str, b: str, rules: dict) -> bool:
    sa, sb = STRENGTHS[rules[a]["strength"]], STRENGTHS[rules[b]["strength"]]
    if sa != sb:
        return sa > sb
    if _excepts(a, b, rules):
        return True
    return not _excepts(b, a, rules) and _norm(rules[a]) > _norm(rules[b])


def _winners(slot: str, ctx: frozenset, ids: list[str], rules: dict) -> tuple[list[str], list[str]]:
    firing = [i for i in ids if rules[i].get("slot") == slot and _norm(rules[i]) <= ctx]
    return firing, [i for i in firing if not any(_beats(o, i, rules) for o in firing if o != i)]


def _compatible(a: frozenset, b: frozenset) -> bool:
    dims: dict[str, str] = {}
    for tag in a | b:
        dim, _, val = tag.partition(":")
        if dims.setdefault(dim, val) != val:
            return False
    return True


def _index(notes: list[Note]) -> tuple[dict, list[str]]:
    """Rules by id (the first note wins a duplicate id) and the active ids precedence can use."""
    rules: dict = {}
    for n in notes:
        if not n.error and n.meta.get("id"):
            rules.setdefault(n.meta["id"], n.meta)
    active = [
        i for i, m in rules.items() if m.get("status") == ACTIVE and m.get("strength") in STRENGTHS
    ]
    return rules, active


def _applicable(ctx: frozenset, rules: dict, active: list[str]) -> tuple[list[str], list[str]]:
    """The rules a context gets (slot winners, then firing rules without a slot) and its CONFLICT lines."""
    shown, conflicts = [], []
    for slot in sorted({rules[i]["slot"] for i in active if rules[i].get("slot")}):
        firing, win = _winners(slot, ctx, active, rules)
        if firing and not win:
            conflicts.append(f"CONFLICT on {slot} (no winner): ask the owner")
        shown += win
        if len({rules[w].get("value") for w in win}) > 1:
            conflicts.append(f"CONFLICT {' vs '.join(win)} on {slot}: ask the owner")
    shown += [i for i in active if not rules[i].get("slot") and _norm(rules[i]) <= ctx]
    return shown, conflicts


# ---------------------------------------------------------------- lint (D-4, D-5)


def _note_lint(m: dict, who: str, pattern, err) -> None:
    for k in REQUIRED:
        if not m.get(k):
            err("missing", f"{who}: no '{k}'")
    if m.get("id") and not pattern.fullmatch(m["id"]):
        err("invalid", f"{who}: id '{m['id']}' is not {pattern.pattern[0]}-NNNN")
    for k, allowed in (("type", TYPES), ("strength", tuple(STRENGTHS)), ("status", STATUSES)):
        if m.get(k) and m[k] not in allowed:
            err("invalid", f"{who}: {k} '{m[k]}' (allowed: {', '.join(allowed)})")
    for k in PATTERN_KEYS:
        if m.get(k):
            try:
                re.compile(m[k])
            except re.error as e:
                err("regex", f"{who}: {k} does not compile ({e})")


def _notes_lint(notes: list[Note], pattern, err) -> None:
    by_id: dict[str, list[Note]] = {}
    for n in notes:
        if n.error:
            err("parse", f"{n.path.name}: {n.error}")
            continue
        m, who = n.meta, n.meta.get("id") or n.path.name
        _note_lint(m, who, pattern, err)
        if m.get("id"):
            by_id.setdefault(m["id"], []).append(n)
    for rid, ns in by_id.items():
        if len(ns) > 1:
            err("duplicate-id", f"{rid}: {', '.join(n.path.name for n in ns)}")


def _links_lint(rules: dict, err) -> None:
    for rid, m in rules.items():
        for k in ("exception_of", "supersedes"):
            if m.get(k) and m[k] not in rules:
                err("dangling", f"{rid}: {k} {m[k]} does not exist")
        base = rules.get(m.get("exception_of") or "")
        if base and not _norm(m) >= _norm(base):
            err(
                "narrow-exception",
                f"{rid}: its scope does not contain the scope of its base {m['exception_of']}",
            )


def _cycles_lint(rules: dict, err) -> None:
    for k in ("exception_of", "supersedes"):
        seen = set()
        for rid in rules:
            path, cur = [], rid
            while cur in rules and cur not in path:
                path.append(cur)
                cur = rules[cur].get(k)
            if cur in path:
                cycle = frozenset(path[path.index(cur) :])
                if cycle not in seen:
                    seen.add(cycle)
                    err("cycle", f"{k}: {' '.join(sorted(cycle))}")


def _weak_exception_lint(rules: dict, active: list[str], warn) -> None:
    for rid in active:
        m, base = rules[rid], rules.get(rules[rid].get("exception_of") or "")
        if (
            base
            and base.get("strength") in STRENGTHS
            and STRENGTHS[m["strength"]] < STRENGTHS[base["strength"]]
        ):
            warn(
                "weak-exception",
                f"{rid} is weaker than its base {m['exception_of']}: draft it at the base's strength",
            )


def _activity_lint(rules: dict, active: list[str], playbooks: dict[str, Note], warn) -> None:
    counts: dict[str, int] = {}
    for rid in active:
        acts = [
            t.split(":", 1)[1]
            for t in _list(rules[rid].get("scope"))
            if t.startswith("activity:") and t != ANY_ACTIVITY
        ]
        for act in acts:
            counts[act] = counts.get(act, 0) + 1
            if act in playbooks:
                vocab = _vocab(playbooks[act])
                for tag in _norm(rules[rid]) - {f"activity:{act}"}:
                    dim, _, val = tag.partition(":")
                    if val not in vocab.get(dim, set()):
                        warn(
                            "vocabulary",
                            f"{rid}: '{tag}' is not in the {playbooks[act].path.stem} playbook vocabulary",
                        )
    for act, n in sorted(counts.items()):
        if n > MAX_ACTIVE:
            warn(
                "oversized",
                f"activity {act} has {n} active rules (more than {MAX_ACTIVE}): split or retire",
            )


def lint(notes: list[Note], playbooks: dict[str, Note], pattern=ID) -> list[tuple[str, str, str]]:
    """Findings as (level, code, message); level is ERROR (refuses a write) or WARNING.
    `pattern` is the id pattern of the store the notes live in."""
    out: list[tuple[str, str, str]] = []

    def err(code, msg):
        return out.append(("ERROR", code, msg))

    def warn(code, msg):
        return out.append(("WARNING", code, msg))

    _notes_lint(notes, pattern, err)
    rules, active = _index(notes)
    _links_lint(rules, err)
    _cycles_lint(rules, err)
    _precedence_lint(rules, active, warn)
    _weak_exception_lint(rules, active, warn)
    _activity_lint(rules, active, playbooks, warn)
    return out


def _lint_all(
    stores: list[tuple[str, list[Note]]], playbooks: dict[str, Note]
) -> list[tuple[str, str, str]]:
    """Errors per store, with the store's id pattern; warnings once over the union of the stores (D-14)."""
    out = [
        f
        for label, notes in stores
        for f in lint(notes, playbooks, REPO_ID if label == REPOSITORY else ID)
        if f[0] == ERROR
    ]
    union: list[Note] = []
    for label, notes in stores:
        ok = [n for n in notes if _belongs(label, n)]
        ids = {n.meta.get("id") for n in ok if not n.error}
        union += [Note(n.path, _cut(n.meta, ids), n.body, n.error) for n in ok]
    return out + [f for f in lint(union, playbooks, ANY_ID) if f[0] == WARNING]


def _dead_lint(rules: dict, active: list[str], slotted: list[str], dups: set, warn) -> None:
    for i in slotted:
        m = rules[i]
        _, win = _winners(m["slot"], _norm(m), active, rules)
        vals = {rules[w].get("value") for w in win}
        if i not in win:
            if not win:
                warn("dead", f"{i}: no rule wins {m['slot']} in its own scope (a beats-cycle)")
            elif len(vals) > 1:
                warn(
                    "dead",
                    f"{i}: beaten by {', '.join(win)} on {m['slot']}, which conflict among themselves",
                )
            elif vals != {m.get("value")}:
                warn("dead", f"{i}: always beaten by {', '.join(win)} on {m['slot']}")
            elif i not in dups:
                warn(
                    "redundant",
                    f"{i}: {', '.join(win)} already sets {m['slot']}={m.get('value')} in its scope",
                )
        elif vals == {m.get("value")} and i not in dups:
            _, rest = _winners(m["slot"], _norm(m), [a for a in active if a != i], rules)
            if rest and {rules[w].get("value") for w in rest} == vals:
                warn(
                    "redundant",
                    f"{i}: without it, {', '.join(rest)} still sets {m['slot']}={m.get('value')}",
                )


def _precedence_lint(rules: dict, active: list[str], warn) -> None:
    slotted = [i for i in active if rules[i].get("slot")]
    groups: dict[tuple, list[str]] = {}
    for i in slotted:
        m = rules[i]
        groups.setdefault((_norm(m), m["slot"], m.get("value"), m["strength"]), []).append(i)
    dups = set()
    for ids in groups.values():
        if len(ids) > 1:
            dups |= set(ids)
            warn("duplicate", f"{' and '.join(ids)} duplicate each other: keep one")
    _dead_lint(rules, active, slotted, dups, warn)
    for n, a in enumerate(slotted):
        for b in slotted[n + 1 :]:
            ma, mb = rules[a], rules[b]
            if (
                ma["slot"] == mb["slot"]
                and ma.get("value") != mb.get("value")
                and _compatible(_norm(ma), _norm(mb))
                and not _beats(a, b, rules)
                and not _beats(b, a, rules)
            ):
                warn(
                    "conflict",
                    f"{a} and {b} set {ma['slot']} differently and neither beats the other",
                )


# ---------------------------------------------------------------- read commands


def _context(args) -> frozenset[str]:
    tags = {f"activity:{args.activity}"} if args.activity else set()
    for c in args.context or []:
        k, sep, v = c.partition("=")
        if not sep:
            raise Usage(f"--context takes key=value, got {c!r}")
        tags.add(f"{k}:{v}")
    return frozenset(tags)


def _line(rid: str, m: dict) -> str:
    slot = f" {m['slot']}={m.get('value', '')}:" if m.get("slot") else ""
    return f"{rid} [{m['strength']}]{slot} {m.get('do', '')} (because: {m.get('because', '')})"


def _stamp_path(vault: Path) -> Path:
    return vault / _folder(vault, RULES_DIR) / STEWARD_STAMP


def _days_since_report(vault: Path) -> int | None:
    """Whole days since the stamp, or None when it is missing, unreadable, not a date or in the future."""
    try:
        days = (
            datetime.now().astimezone().date()
            - date.fromisoformat(_stamp_path(vault).read_text(encoding="utf-8").strip())
        ).days
    except (OSError, ValueError):  # UnicodeDecodeError is a ValueError
        return None
    return days if days >= 0 else None


def _nudge(vault: Path | None) -> list[str]:
    """The one line that asks for a steward report (D-4), or none."""
    if vault is None or not all(os.environ.get(k) for k in LANGFUSE_VARS):
        return []
    days = _days_since_report(vault)
    if days is not None and days <= NUDGE_AFTER_DAYS:
        return []
    when = "no report yet" if days is None else f"last report {days} days ago"
    return [f"NUDGE rule-steward: {when}; ask the owner to type /meaningfy-core:rule-steward"]


def cmd_reported(args) -> int:
    """Stamp today's date: the steward calls this once its report is complete. A failure only warns."""
    stamp = _stamp_path(find_vault())
    tmp = stamp.with_name(stamp.name + ".tmp")
    try:
        tmp.write_text(datetime.now().astimezone().date().isoformat() + "\n", encoding="utf-8")
        tmp.replace(stamp)
    except OSError as e:
        tmp.unlink(missing_ok=True)
        print(f"warning: could not write {stamp}: {e}", file=sys.stderr)
    return 0


def _playbook_block(pb, vault: Path, full: bool) -> list[str]:
    """The playbook lines of `load`: the whole body, or for a long one its headings and where to read the rest."""
    body = pb.body.strip()
    words = len(body.split())
    if full or words <= PLAYBOOK_FULL_MAX:
        return [f"PLAYBOOK {pb.path.stem}", body]
    headings, fenced = [], False
    for ln in body.splitlines():
        if ln.lstrip().startswith(("```", "~~~")):
            fenced = not fenced
        elif not fenced and re.match(r"#{1,6} \S", ln):
            headings.append(ln)
    where = pb.path.relative_to(vault).as_posix() if pb.path.is_relative_to(vault) else pb.path.name
    return [
        f"PLAYBOOK {pb.path.stem} (outline of {words} words)",
        *headings,
        f'Read the sections you need in "{where}", or load --full-playbook for the whole text.',
    ]


def cmd_load(args) -> int:
    vault, repo = find_stores()
    rules, active, skipped = _merged_index(vault, repo)
    pb = read_playbooks(vault).get(args.activity) if vault else None
    out = _playbook_block(pb, vault, args.full_playbook) if pb and not args.brief else []
    out += skipped
    shown, conflicts = _applicable(_context(args), rules, active)
    out += [_line(i, rules[i]) for i in shown]
    checks = [i for i in shown if any(rules[i].get(k) for k in PATTERN_KEYS)]
    if checks:
        out.append(f"CHECK {' '.join(checks)}: run check on the output before handing it over")
    note = [] if vault else [NOTE_NO_VAULT]
    nudge = [] if args.brief else _nudge(vault)
    print("\n".join(out + conflicts + note + nudge + [END]))
    return 0


def _violations(text: str, ids: list[str], rules: dict) -> list[str]:
    out = []
    for rid in ids:
        m = rules[rid]
        try:
            absent = re.compile(m["check_absent"]) if m.get("check_absent") else None
            present = re.compile(m["check_present"]) if m.get("check_present") else None
        except re.error:
            out.append(f"SKIPPED {rid}: its check pattern does not compile (see lint)")
            continue
        if absent:
            out += [
                f"VIOLATION {rid} line {n}: {line.strip()}"
                for n, line in enumerate(text.splitlines(), 1)
                if absent.search(line)
            ]
        if present and not present.search(text):
            out.append(f"VIOLATION {rid}: required pattern '{m['check_present']}' not found")
    return out


def cmd_check(args) -> int:
    if args.golden:  # golden examples are the vault's
        root = find_vault()
        rules, active = _index(read_dir(root, RULES_DIR))
    else:
        rules, active, _ = _merged_index(*find_stores())

    def with_checks(ctx):
        return [
            i
            for i in _applicable(ctx, rules, active)[0]
            if any(rules[i].get(k) for k in PATTERN_KEYS)
        ]

    out, failed = [], False
    if args.golden:
        for act, pb in sorted(read_playbooks(root).items()):
            if args.activity and act != args.activity:
                continue
            for item in _list(pb.meta.get("golden")):
                rel, _, tags = (x.strip() for x in item.partition("|"))
                ctx = {f"activity:{act}"} | {
                    t.replace(CONTEXT_SEP, ":", 1) for t in tags.split() if CONTEXT_SEP in t
                }
                path = root / rel
                if not path.is_file():
                    out.append(f"GOLDEN {rel}: missing")
                    failed = True
                    continue
                found = _violations(
                    path.read_text(encoding="utf-8"), with_checks(frozenset(ctx)), rules
                )
                failed |= any(v.startswith("VIOLATION") for v in found)
                out += [f"GOLDEN {rel}: {'FAIL' if found else 'ok'}"] + found
    else:
        if not args.file or not args.activity:
            raise Usage("check needs --activity and a file, or --golden")
        ids = with_checks(_context(args))
        found = _violations(Path(args.file).read_text(encoding="utf-8"), ids, rules)
        failed = any(v.startswith("VIOLATION") for v in found)
        out += found or [f"OK: {len(ids)} check rule(s) passed"]
    print("\n".join(out + ([] if args.golden or find_stores()[0] else [NOTE_NO_VAULT]) + [END]))
    return 1 if failed else 0


def cmd_lint(args) -> int:
    vault, repo = find_stores()
    if args.store == STORE_REPO:
        repo = _repo_root()
    stores = _read_stores(
        vault if args.store != STORE_REPO else None, repo if args.store != VAULT else None
    )
    if (
        not stores and args.store == STORE_REPO
    ):  # possible, but docs/rules/ is not there: an empty store
        stores = [("repository", [])]
    if not stores:
        find_vault()
    findings = _lint_all(stores, read_playbooks(vault) if vault else {})
    for level, code, msg in findings:
        print(f"{level} {code}: {msg}")
    errors = sum(1 for f in findings if f[0] == ERROR)
    print(f"{errors} error(s), {len(findings) - errors} warning(s)")
    return 1 if errors else 0


def cmd_search(args) -> int:
    vault, repo = find_stores()
    stores = _read_stores(vault, repo)
    if not stores:
        find_vault()
    words = [w.lower() for w in args.words]
    notes = [
        n
        for label, ns in stores
        for n in (
            [n for n in ns if _belongs(label, n)]
            + (read_dir(vault, PROPOSED_DIR) if label == VAULT else [])
        )
    ]
    for n in notes:
        m = n.meta
        hay = " ".join(
            str(m.get(k, ""))
            for k in ("id", "when", "do", "instead_of", "slot", "value", "because", "source")
        ).lower()
        if not n.error and all(w in hay for w in words):
            print(
                f"{m.get('id')} [{m.get('status')}] [{m.get('strength')}] {m.get('do')} (when: {m.get('when')})"
            )
    if not vault:
        print(NOTE_NO_VAULT)
    return 0


def cmd_cite(args) -> int:
    print("cited " + " ".join(args.ids))
    return 0


def cmd_override(args) -> int:
    print(f"override {args.id}: {args.reason}")
    return 0


# ---------------------------------------------------------------- writers (D-5, error matrix)


def _title(do: str) -> str:
    return " ".join(re.sub(r"[^A-Za-z0-9 -]", "", do).split()[:6])


def _fewer_duplicates(finding: tuple[str, str, str], before: set) -> bool:
    """True for a duplicate id that some of its files left: `P-0001: a.md, b.md` after `P-0001: a.md, b.md, c.md`."""
    rid, _, files = finding[2].partition(": ")
    old = (m.partition(": ") for _, code, m in before if code == DUPLICATE_ID)
    return finding[1] == DUPLICATE_ID and any(
        i == rid and set(files.split(", ")) < set(names.split(", ")) for i, _, names in old
    )


def _write_note(path: Path, meta: dict, text: str, old: Path | None) -> None:
    if old and old != path:
        old.write_text(text, encoding="utf-8")
        old.rename(path)
    elif old:
        path.write_text(text, encoding="utf-8")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "x", encoding="utf-8") as f:
            f.write(text)
        if [p for p in path.parent.glob(f"{meta['id']} *.md") if p != path]:
            path.unlink()  # another writer took this id under another title
            raise FileExistsError(meta["id"])


def _refuse_line_breaks(metas: list[dict]) -> None:
    """A note holds one line per value."""
    for key, value in (item for meta in metas for item in meta.items()):
        values = value if isinstance(value, list) else [value]
        if any(b in str(v) for v in values for b in "\n\r"):
            raise Refused(f"`{key}` holds a line break; nothing written")


def _commit(
    root: Path, changes: list[tuple[Path, dict, str, Path | None]], dry_run: bool = False
) -> None:
    """Write (path, meta, body, old_path) changes unless they add a new lint
    error; print new warnings. A new file whose id another file already holds raises FileExistsError, so
    the caller can retry. Errors and warnings come from the combined lint of both stores (D-14)."""
    _refuse_line_breaks([meta for _path, meta, _body, _old in changes])
    sub = (
        REPO_DIR if changes[0][0].is_relative_to(root / REPO_DIR) else RULES_DIR
    )  # the store written to
    label = "repository" if sub == REPO_DIR else "vault"
    vault, repo = find_stores()
    others = [s for s in _read_stores(vault, repo) if s[0] != label]
    notes = read_dir(root, sub)
    playbooks = (
        read_playbooks(root if label == VAULT else vault) if (label == VAULT or vault) else {}
    )
    after = list(notes)
    for path, meta, body, old in changes:
        after = [n for n in after if n.path not in (path, old)] + [Note(path, meta, body)]

    def both(ns):
        return sorted([(label, ns)] + others, key=lambda s: s[0] != VAULT)

    before = set(_lint_all(both(notes), playbooks))
    new = [
        f
        for f in _lint_all(both(after), playbooks)
        if f not in before and not _fewer_duplicates(f, before)
    ]
    errors = [f"ERROR {c}: {m}" for lvl, c, m in new if lvl == ERROR]
    if errors:
        raise Refused("the write would add lint errors; nothing written\n" + "\n".join(errors))
    written = False
    for path, meta, body, old in [] if dry_run else changes:
        text = dump_note(meta, body)
        if label == REPOSITORY and old == path and path.read_text(encoding="utf-8") == text:
            continue  # nothing changes: no write, no pointer
        written = True
        _write_note(path, meta, text, old)
        print(f"wrote {path.relative_to(root).as_posix()}")
    if label == REPOSITORY and written:
        _write_pointer(root)
    for lvl, c, m in new:
        if lvl == WARNING:
            print(f"WARNING {c}: {m}")
    if dry_run:
        print("dry run: nothing written")


def _write_pointer(root: Path) -> None:
    """Append the pointer line to AGENTS.md when it does not mention docs/rules/ yet (D-12). Works on
    bytes, so any encoding survives; any failure is a warning, never an error."""
    path = root / "AGENTS.md"
    try:
        if not path.exists():
            path.write_text(f"# AGENTS.md\n\n{POINTER}\n", encoding="utf-8")
            print(
                "wrote AGENTS.md (new: if CLAUDE.md is this repository's binding, import AGENTS.md from it)"
            )
            return
        data = path.read_bytes()
        if b"docs/rules/" in data:
            return
        nl = b"\r\n" if b"\r\n" in data else b"\n"
        with open(path, "ab") as f:
            f.write((b"" if data.endswith(b"\n") else nl) + nl + POINTER.encode("utf-8") + nl)
        print("wrote AGENTS.md (pointer to docs/rules/)")
    except OSError as e:
        print(
            f"WARNING pointer: could not write AGENTS.md ({e.strerror or e}): add the line by hand"
        )


def _all_ids(root: Path, subs=(RULES_DIR, PROPOSED_DIR), pattern=ID) -> list[str]:
    return [
        m.group(0)
        for sub in subs
        for p in (root / _folder(root, sub)).glob("*.md")
        if (m := pattern.match(p.name))
    ]


def _find(root: Path, rid: str, sub: str = RULES_DIR) -> Note | None:
    return next((n for n in read_dir(root, sub) if not n.error and n.meta.get("id") == rid), None)


def _fields(args) -> dict:
    return {k: getattr(args, k) for k in FIELDS if getattr(args, k, None) is not None}


def _superseded(root: Path, meta: dict, today: str, sub: str = RULES_DIR) -> list:
    old = _find(root, meta["supersedes"], sub) if meta.get("supersedes") else None
    if not old or old.meta.get("status") == DROPPED:
        return []
    return [
        (
            old.path,
            {
                **old.meta,
                "status": "dropped",
                "retired": today,
                "retired_reason": f"superseded by {meta['id']}",
            },
            old.body,
            old.path,
        )
    ]


def cmd_add(args) -> int:
    repo = args.store == STORE_REPO
    if repo and args.candidate:
        raise Usage(
            "the repository store takes no candidates: approve the row, or move it to the vault and defer it"
        )
    root, today = _repo_root() if repo else find_vault(), args.today.isoformat()
    sub, pattern, prefix = (REPO_DIR, REPO_ID, "P") if repo else (RULES_DIR, ID, "R")
    f = _fields(args)

    def same(a, b):
        return " ".join(str(a or "").lower().split()) == " ".join(str(b or "").lower().split())

    for n in read_dir(root, sub):
        m = n.meta
        if (
            m.get("status") == ACTIVE
            and same(m.get("when"), f.get("when"))
            and same(m.get("do"), f.get("do"))
        ):
            raise Refused(f"duplicate of {m['id']}: run `confirm {m['id']}` instead")
    for attempt in (1, 2):
        ids = _all_ids(root, (sub,), pattern) if repo else _all_ids(root)
        rid = f"{prefix}-{max([int(i[2:]) for i in ids] or [0]) + 1:04d}"
        meta = {
            "kind": "rule",
            "id": rid,
            **f,
            "status": "idea" if args.candidate else "active",
            "added": today,
        }
        if not args.candidate:
            meta.update(approved=today, last_confirmed=today)
        meta["private"] = "false" if repo else "true"
        path = (
            root
            / _folder(root, PROPOSED_DIR if args.candidate else sub)
            / f"{rid} {_title(f.get('do', ''))}.md"
        )
        changes = [(path, meta, "", None)] + (
            [] if args.candidate else _superseded(root, meta, today, sub)
        )
        try:
            _commit(root, changes, args.dry_run)
            return 0
        except FileExistsError as e:
            if attempt == LAST_ATTEMPT:
                raise Refused(f"id {rid} was taken twice while writing; try again") from e
    return 0


def _target(rid: str) -> tuple[Path, str]:
    """The store root and folder a rule id belongs to: P- the repository, else the vault."""
    return (_repo_root(), REPO_DIR) if rid.startswith("P-") else (find_vault(), RULES_DIR)


def _rewrite(
    root: Path, rid: str, change: dict, note: Note | None = None, sub: str = RULES_DIR
) -> None:
    note = note or _find(root, rid, sub)
    if not note:
        raise Refused(f"no rule {rid} in {_folder(root, sub)}/")
    _commit(root, [(note.path, {**note.meta, **change}, note.body, note.path)])


def cmd_update(args) -> int:
    root, sub = _target(args.id)
    change = _fields(args)
    if not change:
        raise Usage("update needs at least one field to change")
    note = _find(root, args.id, sub) or (
        None if sub == REPO_DIR else _find(root, args.id, PROPOSED_DIR)
    )
    if not note:
        raise Refused(
            f"no rule {args.id} in {_folder(root, sub)}/"
            + ("" if sub == REPO_DIR else f" or {_folder(root, PROPOSED_DIR)}/")
        )
    path = note.path
    if DO_FIELD in change:  # the title follows `do` (D-3); a rename follows the move procedure
        path = note.path.with_name(f"{args.id} {_title(change['do'])}.md")
        clash = [
            p for p in (root / sub if sub == REPO_DIR else root).rglob(path.name) if p != note.path
        ]
        if clash:
            raise Refused(
                f"another note has the name {path.name}: {clash[0].relative_to(root).as_posix()}"
            )
    _commit(root, [(path, {**note.meta, **change}, note.body, note.path)], args.dry_run)
    return 0


def cmd_confirm(args) -> int:
    root, sub = _target(args.id)
    note = _find(root, args.id, sub)
    if not note or note.meta.get("status") != ACTIVE:
        raise Refused(f"{args.id} is not an active rule")
    if note.meta.get("last_confirmed") == args.today.isoformat():
        print(f"{args.id} already confirmed today")
        return 0
    _rewrite(root, args.id, {"last_confirmed": args.today.isoformat()}, note, sub)
    return 0


def cmd_retire(args) -> int:
    root, sub = _target(args.id)
    note = _find(root, args.id, sub)
    if note and note.meta.get("status") == DROPPED:
        print(f"{args.id} already retired")
        return 0
    _rewrite(
        root,
        args.id,
        {"status": "dropped", "retired": args.today.isoformat(), "retired_reason": args.reason},
        note,
        sub,
    )
    return 0


def _duplicate(notes: list[Note], which: str) -> Note:
    """The note to renumber: the file named, or, for an id, the one of its notes that was added last."""
    if REPO_ID.fullmatch(which):
        named = sorted(
            (n for n in notes if n.meta.get("id") == which), key=lambda n: n.meta.get("added", "")
        )
    else:
        named = [
            n
            for n in notes
            if (n.path.name == which or n.path == Path(which).resolve()) and n.meta.get("id")
        ]
    if not named:
        raise Refused(f"no rule {which} in the repository's {REPO_DIR}/")
    note = named[-1]
    same = [n for n in notes if n.meta.get("id") == note.meta["id"]]
    if len(same) == 1:
        raise Refused(f"{note.meta['id']} is held by one rule: nothing to renumber")
    if len(named) > 1 and named[-2].meta.get("added", "") == note.meta.get("added", ""):
        raise Refused(
            f"name the file to renumber, several rules hold {which}: "
            + ", ".join(n.path.name for n in named)
        )
    return note


def cmd_renumber(args) -> int:
    """Give one of the rules that share an id a free one, in the repository store. Everything else stays."""
    root = _repo_root()
    notes = read_dir(root, REPO_DIR)
    note = _duplicate(notes, args.rule)
    old = note.meta["id"]
    taken = {*_all_ids(root, (REPO_DIR,), REPO_ID), *(n.meta.get("id") for n in notes)}
    new = args.to or f"P-{max(int(i[2:]) for i in taken if i and REPO_ID.fullmatch(i)) + 1:04d}"
    if not REPO_ID.fullmatch(new):
        raise Refused(f"{new} is not a repository rule id P-NNNN")
    if new in taken:
        raise Refused(f"{new} is taken")
    path = note.path.with_name(new + note.path.name[len(new) :])
    links = [
        f"NOTE {n.meta.get('id')} has {k} {old}"
        for n in notes
        for k in LINKS
        if n is not note and n.meta.get(k) == old
    ]
    try:
        _commit(
            root,
            [(path, {**note.meta, "id": new, "renumbered_from": old}, note.body, note.path)],
            args.dry_run,
        )
    except Refused as e:
        raise Refused(
            "\n".join(
                [str(e), *(f"{ln}: if it means this rule, renumber the other rule" for ln in links)]
            )
        ) from e
    for ln in links:
        print(f"{ln}: if it means the renumbered rule, update it to {new}")
    return 0


def cmd_approve(args) -> int:
    if args.id.startswith("P-"):
        raise Refused("repository rules have no candidates")
    root, today = find_vault(), args.today.isoformat()
    note = _find(root, args.id, PROPOSED_DIR)
    if not note:
        if _find(root, args.id):
            print(f"{args.id} already approved")
            return 0
        raise Refused(f"no candidate {args.id} in {_folder(root, PROPOSED_DIR)}/")
    dest = root / _folder(root, RULES_DIR) / note.path.name
    clash = [p for p in root.rglob(note.path.name) if p != note.path]
    if clash:
        raise Refused(
            f"another note has the name {note.path.name}: {clash[0].relative_to(root).as_posix()}"
        )
    meta = {**note.meta, "status": "active", "approved": today, "last_confirmed": today}
    _commit(root, [(dest, meta, note.body, note.path)] + _superseded(root, meta, today))
    return 0


ROUTING_FILE = Path(__file__).resolve().parents[1] / "assets/routing.md"
ROUTING_LINE = 2  # the routing sentence is line 3 of routing.md
POLICY_LABEL = "routing policy:"
POLICY_MISSING = (
    f"{POLICY_LABEL} missing (add or replace the rules line of "
    "docs/modules/ROOT/pages/environment/global-prompt.adoc in your global instructions)"
)


def routing_sentence() -> str:
    """The routing sentence, line 3 of routing.md; raises OSError, UnicodeDecodeError or IndexError."""
    return ROUTING_FILE.read_text(encoding="utf-8").splitlines()[ROUTING_LINE]


def _normalise_sentence(text: str) -> str:
    """Whitespace runs (line breaks too) become one space and a curly apostrophe becomes a plain one (D-2)."""
    return " ".join(text.replace("’", "'").split())


def _global_files() -> list[Path]:
    claude = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")
    return [claude / "CLAUDE.md"]


def _routing_policy() -> str:
    try:
        sentence = _normalise_sentence(routing_sentence())
    except (OSError, UnicodeDecodeError, IndexError):
        return f"{POLICY_LABEL} unknown (routing.md not found)"
    for path in _global_files():
        try:
            if sentence in _normalise_sentence(path.read_text(encoding="utf-8")):
                return f"{POLICY_LABEL} present ({path})"
        except (OSError, UnicodeDecodeError):
            continue
    return POLICY_MISSING


def cmd_where(args) -> int:
    vault = _vault_or_none()
    env = os.environ.get("MEANINGFY_VAULT")
    repo, why = _find_repo(vault)
    print(
        f"vault: {vault}"
        if vault
        else f"vault: none (MEANINGFY_VAULT not set and no {MARKS_TEXT} here)"
        if not env
        else f"vault: none (MEANINGFY_VAULT={env} has no {MARKS_TEXT} in it)"
    )
    state = "present" if repo and (repo / REPO_DIR).is_dir() else "not yet created"
    print(f"repository: {repo} (docs/rules/ {state})" if repo else f"repository: none ({why})")
    print(f"default store: {'repository' if repo else 'vault'}\n{_routing_policy()}\n{END}")
    return 0


# ---------------------------------------------------------------- stats (D-7, D-10)

DENY_MARKER = (
    "[rules-first: memory write denied]"  # the rules-first mod puts it in its deny message
)
WRITE_SUBS = ("add", "confirm", "update", "approve")
NOT_A_WRITE = (
    "--dry-run",
    "--candidate",
)  # whole tokens: the same words inside a quoted value do not count
_OPERATOR = re.compile(r"[;&|]+")
SCRIPT = "rules.py"
JSON_OPENERS = "{["
GENERATION = "GENERATION"  # an observation type that holds no tool call
INPUT_KEY = "input"
SUB_LOAD = "load"
SUB_CHECK = "check"
SUB_CITE = "cite"
SUB_OVERRIDE = "override"
REASON_FLAG = "--reason"
FLAG_LOADED_MIN = 5  # loads without a cite before the loaded-never-cited flag
FLAG_OVERRIDDEN_MIN = 2
FLAG_VIOLATED_MIN = 3


def _tokens(line: str) -> list[str]:
    """Shell words of one command line, operators (&&, ;, |) as their own tokens; plain split if quotes are unbalanced."""
    try:
        lex = shlex.shlex(line, posix=True, punctuation_chars=True)
        lex.whitespace_split = True
        return list(lex)
    except ValueError:
        return re.findall(r"[;&|]+|[^\s;&|]+", line)


def _rules_calls(text: str) -> list[tuple[str, list[str]]]:
    """Every `rules.py <sub> <args>` call in a command text: (sub, its args up to the next operator)."""
    calls = []
    for line in text.split("\n"):
        if SCRIPT not in line:
            continue
        words = _tokens(line)
        for i, word in enumerate(words):
            if (
                word.strip("'\"").rsplit("/", 1)[-1] == SCRIPT
                and i + 1 < len(words)
                and re.fullmatch(r"[a-z]+", words[i + 1])
            ):
                end = next(
                    (j for j in range(i + 2, len(words)) if _OPERATOR.fullmatch(words[j])),
                    len(words),
                )
                calls.append((words[i + 1], words[i + 2 : end]))
    return calls


def _is_write(sub: str, args: list[str]) -> bool:
    return sub in WRITE_SUBS and not any(a in NOT_A_WRITE for a in args)


def _was_denied(strings: list[str]) -> bool:
    """Counted for every observation, before the rules.py-call filter that skips most of them."""
    return any(DENY_MARKER in s for s in strings)


def _strings(obj):
    if isinstance(obj, str):
        if obj[:1] in JSON_OPENERS:
            try:
                yield from _strings(json.loads(obj))
                return
            except ValueError:
                pass
        yield obj
    elif isinstance(obj, dict):
        for v in obj.values():
            yield from _strings(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _strings(v)


def _observations(body) -> list[dict]:
    """The observations of one response; ValueError when it is none."""
    data = body.get("data") if isinstance(body, dict) else None
    if not isinstance(data, list) or not all(isinstance(o, dict) for o in data):
        raise ValueError("not a response of the observations API")
    return data


def _fetch(since: date, until: date) -> list[dict]:
    env = {
        k: os.environ.get(k)
        for k in ("LANGFUSE_BASE_URL", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY")
    }
    missing = [k for k, v in env.items() if not v]
    if missing:
        raise EnvError(f"Langfuse not configured: set {', '.join(missing)}")
    auth = base64.b64encode(
        f"{env['LANGFUSE_PUBLIC_KEY']}:{env['LANGFUSE_SECRET_KEY']}".encode()
    ).decode()
    base, data, cursor = env["LANGFUSE_BASE_URL"].rstrip("/"), [], None
    # v2 is the read API that also works on Langfuse v4 events_only deployments; io must be asked for
    window = {
        "fields": "core,basic,io",
        "limit": 1000,
        "fromStartTime": f"{since.isoformat()}T00:00:00Z",
        "toStartTime": f"{(until + timedelta(days=1)).isoformat()}T00:00:00Z",
    }
    while True:
        query = urllib.parse.urlencode({**window, **({"cursor": cursor} if cursor else {})})
        try:
            req = urllib.request.Request(
                f"{base}/api/public/v2/observations?{query}",
                headers={"Authorization": f"Basic {auth}"},
            )
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = json.load(resp)
            data += _observations(body)
        except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError) as e:
            raise EnvError(f"Langfuse unreachable at {base}: {e}") from e
        cursor = (body.get("meta") or {}).get("cursor")
        if not cursor:
            return data


def _count_calls(calls: list, output: str, bump, reasons: dict[str, list[str]]) -> int:
    """Count the rules.py calls of one observation; returns how many outputs were truncated."""
    truncated = 0
    for sub, args in calls:
        if sub in ("load", "check") and END not in output:
            truncated += 1
        elif sub == SUB_LOAD:
            for rid in re.findall(r"^(R-\d{4}) ", output, re.MULTILINE):
                bump(rid, "loaded")
        elif sub == SUB_CHECK:
            for rid in re.findall(r"^VIOLATION (R-\d{4})", output, re.MULTILINE):
                bump(rid, "violated")
        elif sub in ("cite", "override"):
            cut = args.index(REASON_FLAG) if REASON_FLAG in args else len(args)
            reason = args[cut + 1] if cut + 1 < len(args) else None
            for rid in ID.findall(" ".join(args[:cut])):
                bump(rid, "cited" if sub == SUB_CITE else "overridden")
                if sub == SUB_OVERRIDE and reason is not None:
                    reasons.setdefault(rid, []).append(reason.strip("'\""))
    return truncated


def _usage(
    observations: list, since: date, today: date
) -> tuple[dict, dict[str, list[str]], tuple]:
    """Counts per rule, override reasons per rule, and (events, truncated, scanned, written, denied)."""
    count = {}
    reasons: dict[str, list[str]] = {}
    events = truncated = scanned = written = denied = 0

    def bump(rid, k):
        return count.setdefault(
            rid, {"loaded": 0, "cited": 0, "overridden": 0, "violated": 0}
        ).__setitem__(k, count[rid][k] + 1)

    for obs in observations:
        if (
            obs.get("type") == GENERATION
            or not since.isoformat() <= str(obs.get("startTime", ""))[:10] <= today.isoformat()
        ):
            continue
        scanned += 1
        strings = list(_strings(obs.get("input"))) + list(
            _strings({k: v for k, v in obs.items() if k != INPUT_KEY})
        )
        denied += _was_denied(
            strings
        )  # before the `continue` below: a denied write has no rules.py call
        found = next(((s, c) for s in strings if (c := _rules_calls(s))), None)
        if not found:
            continue
        events += 1
        inp, calls = found
        written += sum(_is_write(*c) for c in calls)
        output = "\n".join(s for s in strings if s is not inp)
        truncated += _count_calls(calls, output, bump, reasons)
    return count, reasons, (events, truncated, scanned, written, denied)


def _usage_flags(
    rid: str, m: dict, c: dict, reasons: dict[str, list[str]], today: date
) -> list[str]:
    out: list[str] = []
    if m.get("added", "9999") <= (today - timedelta(days=30)).isoformat() and not c["loaded"]:
        out.append(f"FLAG {rid} never-loaded: propose retire")
    if c["loaded"] >= FLAG_LOADED_MIN and not c["cited"]:
        out.append(
            f"FLAG {rid} loaded-never-cited ({c['loaded']}): propose revise or narrow its scope"
        )
    if c["overridden"] >= FLAG_OVERRIDDEN_MIN:
        quoted = "; ".join(f'"{r}"' for r in reasons.get(rid, []))
        out.append(
            f"FLAG {rid} overridden {c['overridden']}: propose revise, supersede or retire; reasons: {quoted}"
        )
    if c["violated"] >= FLAG_VIOLATED_MIN:
        out.append(
            f"FLAG {rid} violated {c['violated']}: propose strengthening the procedure, or ask if it still holds"
        )
    return out


def cmd_stats(args) -> int:
    today = args.today
    days = (
        int(re.fullmatch(r"(\d+)d", args.since).group(1))
        if re.fullmatch(r"\d+d", args.since)
        else None
    )
    if days is None:
        raise Usage("--since takes a number of days, such as 30d")
    since = today - timedelta(days=days)
    if args.from_file:
        try:
            observations = _observations(
                json.loads(Path(args.from_file).read_text(encoding="utf-8"))
            )
        except (OSError, ValueError) as e:
            raise EnvError(f"cannot read {args.from_file}: {e}") from e
    else:
        observations = _fetch(since, today)
    root = find_vault()
    rules, active = _index(read_dir(root, RULES_DIR))
    count, reasons, totals = _usage(observations, since, today)
    events, truncated, scanned, written, denied = totals
    out = [
        f"window {since.isoformat()}..{today.isoformat()}: {scanned} observations, {events} rules.py events",
        f"rules written: {written}",
        f"memory writes denied: {denied}",
    ]
    out.append("id      loaded cited overridden violated")
    out += [
        f"{rid}  {c['loaded']} {c['cited']} {c['overridden']} {c['violated']}"
        for rid, c in sorted(count.items())
    ]
    if truncated:
        out.append(f"TRUNCATED {truncated} output(s) counted without ids")
    if scanned and not events:
        out.append(
            f"WARNING no rules.py events in {scanned} observations: the span format may have changed; "
            "usage flags are not computed"
        )
    elif not events:
        out.append(
            "WARNING no usage data in the window: no session was traced; usage flags are not computed"
        )
    zero = {"loaded": 0, "cited": 0, "overridden": 0, "violated": 0}
    for rid in sorted(active):
        m, c = rules[rid], count.get(rid, zero)
        if events:
            out += _usage_flags(rid, m, c, reasons, today)
        confirmed = m.get("last_confirmed") or m.get("approved") or m.get("added") or ""
        if confirmed and confirmed < (today - timedelta(days=90)).isoformat():
            out.append(f"FLAG {rid} stale (last confirmed {confirmed}): propose confirm or retire")
    print("\n".join(out + [END]))
    return 0


# ---------------------------------------------------------------- CLI


def _id(value: str) -> str:
    if not ANY_ID.fullmatch(value):
        raise argparse.ArgumentTypeError(f"{value!r} is not a rule id R-NNNN or P-NNNN")
    return value


def _add_write_commands(
    sub, clock: argparse.ArgumentParser, fields: argparse.ArgumentParser
) -> None:
    s = sub.add_parser(
        "add", parents=[clock, fields], help="write a new rule, or a candidate with --candidate"
    )
    s.add_argument("--candidate", action="store_true")
    s.add_argument(
        "--store", choices=("vault", "repo"), default="vault", help="where the rule is written"
    )
    s.add_argument(
        "--dry-run",
        action="store_true",
        help="print the warnings the write would add; write nothing",
    )
    s.set_defaults(func=cmd_add)
    s = sub.add_parser(
        "update", parents=[clock, fields], help="change fields of a rule, keeping its id"
    )
    s.add_argument("id", type=_id)
    s.add_argument(
        "--dry-run",
        action="store_true",
        help="print the warnings the write would add; write nothing",
    )
    s.set_defaults(func=cmd_update)
    for name, func, text in (
        ("confirm", cmd_confirm, "set last_confirmed to today"),
        ("approve", cmd_approve, "move a candidate into the rules, active"),
    ):
        s = sub.add_parser(name, parents=[clock], help=text)
        s.add_argument("id", type=_id)
        s.set_defaults(func=func)
    s = sub.add_parser(
        "retire", parents=[clock], help="set a rule to dropped, with a reason (never deletes)"
    )
    s.add_argument("id", type=_id)
    s.add_argument("--reason", required=True)
    s.set_defaults(func=cmd_retire)
    s = sub.add_parser(
        "renumber", help="give one of the repository rules that share an id a free one"
    )
    s.add_argument("rule", help="the file of the rule, or the shared id for the rule added last")
    s.add_argument("--to", type=_id, help="the new id; default the next free one")
    s.add_argument(
        "--dry-run",
        action="store_true",
        help="print the warnings the write would add; write nothing",
    )
    s.set_defaults(func=cmd_renumber)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="rules.py", description=__doc__.splitlines()[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    clock = argparse.ArgumentParser(add_help=False)
    clock.add_argument(
        "--today",
        type=date.fromisoformat,
        default=datetime.now().astimezone().date(),
        help="fix the clock (YYYY-MM-DD)",
    )
    ctx = argparse.ArgumentParser(add_help=False)
    ctx.add_argument("--context", action="append", metavar="KEY=VALUE")
    fields = argparse.ArgumentParser(add_help=False)
    for k in FIELDS:
        fields.add_argument(
            "--" + k.replace("_", "-"),
            dest=k,
            action="append" if k == SCOPE_FIELD else "store",
            type=_id if k in ("exception_of", "supersedes") else str,
        )

    s = sub.add_parser(
        "load", parents=[ctx], help="print the rules that apply to an activity and context"
    )
    s.add_argument("--activity", required=True)
    s.add_argument(
        "--brief", action="store_true", help="omit the playbook, for pasting into a subagent brief"
    )
    s.add_argument(
        "--full-playbook",
        action="store_true",
        help=f"print a playbook of more than {PLAYBOOK_FULL_MAX} words in full, not as its outline",
    )
    s.set_defaults(func=cmd_load)
    s = sub.add_parser(
        "check", parents=[ctx], help="run the check patterns on a file, or on the golden examples"
    )
    s.add_argument("--activity")
    s.add_argument("--golden", action="store_true")
    s.add_argument("file", nargs="?")
    s.set_defaults(func=cmd_check)
    s = sub.add_parser("lint", help="report errors and warnings in the rule set")
    s.add_argument("--store", choices=("all", "vault", "repo"), default="all")
    s.set_defaults(func=cmd_lint)
    sub.add_parser(
        "where", help="print the stores this session sees and the default one"
    ).set_defaults(func=cmd_where)
    s = sub.add_parser("search", help="find rules by words")
    s.add_argument("words", nargs="+")
    s.set_defaults(func=cmd_search)
    s = sub.add_parser("cite", help="record the rules applied (writes nothing)")
    s.add_argument("ids", nargs="+", type=_id)
    s.set_defaults(func=cmd_cite)
    s = sub.add_parser("override", help="record a correction against a rule (writes nothing)")
    s.add_argument("id", type=_id)
    s.add_argument("--reason", required=True)
    s.set_defaults(func=cmd_override)
    _add_write_commands(sub, clock, fields)
    s = sub.add_parser(
        "stats", parents=[clock], help="usage per rule from Langfuse, and the steward's flags"
    )
    s.add_argument("--since", default="30d")
    s.add_argument("--from-file", help="read a saved observations response instead of the API")
    s.set_defaults(func=cmd_stats)
    sub.add_parser(
        "reported", help="stamp today's date: the steward's report is complete"
    ).set_defaults(func=cmd_reported)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except Usage as e:
        print(f"rules.py: error: {e}", file=sys.stderr)
        return 2
    except (EnvError, OSError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 3
    except Refused as e:
        print(f"refused: {e}", file=sys.stderr)
        return 4


if __name__ == "__main__":
    sys.exit(main())
