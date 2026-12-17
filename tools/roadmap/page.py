"""The HTML roadmap page: presentation of a derived view, nothing else.

`tools/roadmap/derive.py` derives the `View` (`tools/roadmap/view.py`) from openspec/roadmap.yaml and the
change folders; this module turns it into one self-contained page (inline CSS from `page.css` and the
script from `page.js`, no external resource). A pure function of the view, so the same tree gives the same bytes (INV-6).
"""
from __future__ import annotations

import re
from html import escape
from pathlib import Path

from .view import Chip, EpicRow, Group, IssueRow, Section, View

CSS_PATH = Path(__file__).with_name("page.css")
JS_PATH = Path(__file__).with_name("page.js")

STATES = ("done", "build", "ready", "wait")
_STATE_LABEL = {"done": "done", "build": "being built", "ready": "ready to start", "wait": "waiting"}


def _text(value: str) -> str:
    """Escaped text; a backtick pair becomes `<code>` (the yaml notes are written in markdown)."""
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", escape(str(value)))


def _percent(part: int, whole: int) -> int:
    return round(part / whole * 100) if whole else 0


def _chip(chip: Chip) -> str:
    head = f"{chip.label} " if chip.label else ""
    detail = f"<small>{_text(chip.detail)}</small>" if chip.detail else ""
    return f'<div class="chip {chip.state}"><em>{escape(head)}{_text(chip.title)}</em>{detail}</div>'


def _epic_cell(row: EpicRow) -> str:
    name = f'<a href="{escape(row.href)}">{escape(row.id)}</a>' if row.href else escape(row.id)
    pct = _percent(row.stages_done, row.stages_total)
    progress = f'<span class="pc">{row.stages_done}/{row.stages_total}</span>' if row.stages_total else ""
    after = f"<small>after {', '.join(map(escape, row.after))}</small>" if row.after else ""
    size = f" · {escape(row.appetite)}" if row.appetite else ""
    state = f'<p class="state">{_text(row.state)}</p>' if row.state else ""
    return (
        f'<th scope="row" class="ep">{progress}<b>{name}</b><small>{escape(row.position)}{size}</small>'
        f"<p>{_text(row.summary)}</p>{state}{after}"
        f'<div class="mini"><i style="width:{pct}%"></i></div></th>'
    )


def _row(row: EpicRow, waves: int) -> str:
    cells = []
    for wave in range(1, waves + 1):
        chips = "".join(_chip(c) for c in row.chips) if wave == row.wave else ""
        cells.append(f"<td>{chips}</td>")
    return f"<tr>{_epic_cell(row)}{''.join(cells)}</tr>"


def _table(rows: list[EpicRow], waves: int) -> str:
    head = "".join(f'<th scope="col">Wave {w}</th>' for w in range(1, waves + 1))
    body = "".join(_row(e, waves) for e in rows)
    return (
        f'<div class="scroll"><table><thead><tr><th scope="col">EPIC</th>{head}</tr></thead>'
        f"<tbody>{body}</tbody></table></div>"
    )


def _count(n: int, noun: str) -> str:
    """`1 EPIC`, `2 EPICs`."""
    return f"{n} {noun}" if n == 1 else f"{n} {noun}s"


def _stage_sum(rows: list[EpicRow]) -> str:
    done, total = sum(e.stages_done for e in rows), sum(e.stages_total for e in rows)
    pct = f' · <b class="pct">{_percent(done, total)}%</b>' if total else ""
    return f"{_count(len(rows), 'EPIC')} · {done}/{total} stages done{pct}"


def _issue(issue: IssueRow) -> str:
    number = f"#{issue.number}" if issue.number else ""
    ref = f'<a href="{escape(issue.href)}">{number}</a>' if issue.href else number
    return f"<li>{ref + ' ' if ref else ''}{_text(issue.title)}</li>"


def _group(group: Group, waves: int) -> str:
    """One priority group of an initiative: a table of its EPICs or a list of its issues, open without the
    script. The caller leaves out an empty group."""
    if group.kind == "issues":
        summary = _count(len(group.issues), "issue")
        body = f"<ul class=notes>{''.join(_issue(i) for i in group.issues)}</ul>"
    else:
        summary = _stage_sum(group.epics)
        body = _table(group.epics, waves)
    return (
        f'<details class="grp" open><summary>{_text(group.title)}<span class="sum">{summary}</span></summary>'
        f"{body}</details>"
    )


def _implemented(rows: list[EpicRow], waves: int) -> str:
    """The archived EPICs of an initiative, folded: the one group that starts closed."""
    if not rows:
        return ""
    return (
        f'<details class="grp implemented"><summary>Implemented EPICs<span class="sum">'
        f"{_stage_sum(rows)}</span></summary>{_table(rows, waves)}</details>"
    )


def _section(section: Section, waves: int) -> str:
    """An initiative: its notes and branch, then its non-empty groups, then its implemented EPICs."""
    init = section.initiative
    title = _text(init.title) if init else "General"
    branch = f"<p>Branch: <code>{escape(init.branch)}</code></p>" if init and init.branch else ""
    tip = "\n".join(f"• {n.replace('`', '')}" for n in init.notes) if init else ""
    tip = f' title="{escape(tip)}"' if tip else ""
    rows = [e for g in section.groups for e in g.epics] + section.implemented
    issues = sum(len(g.issues) for g in section.groups)
    summary = " · ".join(part for part in (_stage_sum(rows) if rows else "", _count(issues, "issue") if issues else "") if part)
    groups = "".join(_group(g, waves) for g in section.groups if g.epics or g.issues)
    return (
        f'<details class="grp init" open><summary{tip}>{title}<span class="sum">{summary}</span></summary>'
        f"{branch}{groups}{_implemented(section.implemented, waves)}</details>"
    )


def _figures(view: View) -> str:
    items = [
        ("c", f"{_percent(view.stages_done, view.stages_total)}%", "stages done (every task ticked)"),
        ("", f"{view.stages_done} / {view.stages_total}", "stages done of those planned"),
        ("", str(view.stages_building), "stages being built"),
        ("", f"{view.epics_archived} / {view.epics_total}", "EPICs archived"),
    ]
    return '<div class="figs">' + "".join(
        f'<div class="fig {css}"><b>{value}</b><span>{label}</span></div>' for css, value, label in items
    ) + "</div>"


def _progress(view: View) -> str:
    waiting = view.stages_total - view.stages_done - view.stages_building - view.stages_ready
    parts = [("done", view.stages_done), ("build", view.stages_building), ("ready", view.stages_ready), ("wait", waiting)]
    bar = "".join(f'<i class="{s}" style="width:{_percent(n, view.stages_total)}%"></i>' for s, n in parts)
    legend = "".join(f'<span><i class="dot {s}"></i><b>{n}</b> {_STATE_LABEL[s]}</span>' for s, n in parts)
    return f'<div class="pbar">{bar}</div><div class="plab">{legend}</div>'


def _controls(view: View) -> str:
    """The buttons the script brings to life; hidden, so a page without script shows no dead button."""
    return (
        '<div class="bar" hidden>'
        '<button class="tall">Expand all groups</button>'
        '<button class="tnone">Collapse all groups</button></div>'
    )


def _log(view: View) -> str:
    """The archive, newest first; each date is the archive folder's. Nothing without an archived change."""
    if not view.log:
        return ""
    items = "".join(
        f'<li><time>{escape(e.date)}</time> <a href="{escape(e.href)}">{escape(e.id)}</a>'
        f"{f' · {_text(e.summary)}' if e.summary else ''}</li>"
        for e in view.log
    )
    return (
        f'<details class="grp archive-log"><summary>Archive log<span class="sum">{len(view.log)} changes, '
        f"dated by their archive folder</span></summary><ul class=notes>{items}</ul></details>"
    )


def _key() -> str:
    chips = "".join(f'<i class="chip {s}">{_STATE_LABEL[s]}</i>' for s in STATES)
    return f'<div class="key">{chips}<span>"after …" names the EPICs a row waits for.</span></div>'


def render_html(view: View, css: str | None = None, js: str | None = None) -> str:
    """The roadmap page for a view."""
    style = css if css is not None else CSS_PATH.read_text(encoding="utf-8")
    script = js if js is not None else JS_PATH.read_text(encoding="utf-8")
    sections = "".join(_section(section, view.waves) for section in view.sections)
    heading = escape(f"{view.name} roadmap" if view.name else "roadmap")
    return (
        '<!DOCTYPE html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{heading}</title>"
        f"<style>\n{style}</style></head><body><main class=\"band\">\n"
        f"<h1>{heading}</h1>\n"
        "<p class=\"lede\">Generated by <code>make roadmap</code> from <code>openspec/roadmap.yaml</code> "
        "and the change folders; do not edit. Columns are waves derived from the dependencies: they give "
        "order, not dates. A stage is done when every task in it is ticked.</p>\n"
        f"{_figures(view)}\n{_progress(view)}\n{_key()}\n{_controls(view)}\n{sections}\n{_log(view)}\n{_controls(view)}\n</main>"
        f"<script>\n{script}</script></body></html>\n"
    )
