"""The Mermaid texts of the roadmap page, written from the view."""

from tests.test_roadmap import _change, _doc, _epic, _issue
from tools.roadmap import derive as roadmap, diagrams


def test_dependency_graph_pinned(tmp_path):
    _change(tmp_path, "a", archived="2026-01-02")
    doc = _doc(issues=[_issue()])  # the issue names no initiative: a "General" section
    doc["initiatives"] = [
        {"id": "one", "title": 'The "first"', "group": "normal",
         "epics": [_epic("a"), _epic("b", after=["a"]), _epic("d", group="critical")]},
        {"id": "none", "title": "No EPICs", "group": "normal", "epics": []},
        {"id": "two", "title": "Second", "group": "normal", "epics": [_epic("c", after=["a", "b"])]},
    ]
    view = roadmap.view(tmp_path, doc, roadmap.changes(tmp_path))

    assert diagrams.dependency_graph(view) == "\n".join(
        [
            "flowchart LR",
            "  subgraph g0[\"The 'first'\"]",
            '    n0["d<br/>candidate"]',  # groups in order, then the implemented EPICs
            '    n1["b<br/>candidate"]',
            '    n2["a<br/>archived 2026-01-02"]',
            "  end",
            '  subgraph g1["Second"]',
            '    n3["c<br/>candidate"]',
            "  end",
            "  n2 --> n1",
            "  n2 --> n3",
            "  n1 --> n3",
        ]
    )
