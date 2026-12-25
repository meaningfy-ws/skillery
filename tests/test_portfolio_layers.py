"""The portfolio facts package keeps its layers (epic-portfolio-review D-11, rule P-0013)."""

import ast
import dataclasses
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).parent.parent / "skills/epic-portfolio-review/scripts"
sys.path.insert(0, str(SCRIPTS))

# layer -> the package layers it may import (D-11: entrypoint -> render, services, adapters -> ports -> models)
ALLOWED = {
    "models": set(),
    "ports": {"models"},
    "adapters": {"ports", "models"},
    "services": {"ports", "models"},
    "render": {"models"},
}


def imported_layers(path):
    """The `portfolio.<layer>` names a module imports."""
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        names = (
            [node.module or ""]
            if isinstance(node, ast.ImportFrom)
            else ([a.name for a in node.names] if isinstance(node, ast.Import) else [])
        )
        for name in names:
            parts = name.split(".")
            if parts[0] == "portfolio" and len(parts) > 1:
                found.add(parts[1])
    return found


def modules():
    for path in sorted((SCRIPTS / "portfolio").rglob("*.py")):
        layer = path.relative_to(SCRIPTS / "portfolio").parts[0].removesuffix(".py")
        yield layer, path


def test_layers_import_downward():
    seen = list(modules())
    assert {layer for layer, _ in seen} >= {"models", "ports"}
    for layer, path in seen:
        outside = imported_layers(path) - {layer}  # a layer may import itself
        assert outside <= ALLOWED[layer], f"{path.name} imports {outside}"


def test_there_is_no_init_file():
    assert not list((SCRIPTS / "portfolio").rglob("__init__.py"))


def test_models_are_frozen():
    from portfolio import models

    flag = models.Flag("PF-1", "a", "f:1", "d")
    with pytest.raises(dataclasses.FrozenInstanceError):
        flag.check = "PF-2"


def test_flags_and_changes_sort_as_d2_says():
    from portfolio import models

    flags = [
        models.Flag("PF-2", "a", "x", ""),
        models.Flag("PF-1", "b", "x", ""),
        models.Flag("PF-1", "a", "y", ""),
    ]
    assert [(f.check, f.change) for f in sorted(flags)] == [
        ("PF-1", "a"),
        ("PF-1", "b"),
        ("PF-2", "a"),
    ]
    changes = [models.Change(id="b"), models.Change(id="a")]
    assert [c.id for c in sorted(changes)] == ["a", "b"]


def test_unavailable_carries_its_reason():
    from portfolio import models

    assert models.Unavailable("no git").reason == "no git"


def test_ports_name_every_method_of_d11():
    from portfolio import ports

    expected = {
        "SpineReader": {
            "changes",
            "header",
            "ticks",
            "last_run_line",
            "recommendation_lines",
            "scope_text",
            "handover_next",
            "folders_without_proposal",
            "archived",
            "skill_names",
            "agent_names",
            "mod_names",
        },  # mod_names: D-4 names mods among the siblings it subtracts
        "GitHistory": {"shaped", "last_touch", "trace_commits", "trace_count", "deleted_lines"},
        "RoadmapReader": {"issues", "position"},
    }
    for name, methods in expected.items():
        port = getattr(ports, name)
        assert {m for m in vars(port) if not m.startswith("_")} == methods
