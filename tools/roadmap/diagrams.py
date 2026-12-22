"""The Mermaid texts of the roadmap page: pure functions of the view."""
from __future__ import annotations

from tools.roadmap.view import EpicRow, View


def _lanes(view: View) -> list[tuple[str, list[EpicRow]]]:
    """The title and EPICs of each section that has an initiative and at least one EPIC: the groups' in
    order, then the implemented ones."""
    lanes = [
        (s.initiative.title, [e for g in s.groups for e in g.epics] + s.implemented)
        for s in view.sections
        if s.initiative
    ]
    return [(title, epics) for title, epics in lanes if epics]


def dependency_graph(view: View) -> str:
    """One subgraph per lane, one node per EPIC and one edge per `after` id."""
    lanes = _lanes(view)
    epics = [e for _, rows in lanes for e in rows]
    node = {e.id: f"n{i}" for i, e in enumerate(epics)}
    out = ["flowchart LR"]
    for s, (title, rows) in enumerate(lanes):
        out.append(f'  subgraph g{s}["{title.replace(chr(34), chr(39))}"]')
        out += [f'    {node[e.id]}["{e.id}<br/>{e.position}"]' for e in rows]
        out.append("  end")
    out += [f"  {node[d]} --> {node[e.id]}" for e in epics for d in e.after]
    return "\n".join(out)
