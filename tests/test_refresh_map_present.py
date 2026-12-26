"""Pins of refresh_map.py: what it reads and says today, on the lines a cleaning changes."""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "skills/test-suite-care/scripts/refresh_map.py"


def load():
    spec = importlib.util.spec_from_file_location("refresh_map_present", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_an_error_line_that_names_a_node_id_is_a_failure_and_not_an_id():
    collected = "ERROR t.py::test_x - boom\nt.py::test_a\n"
    assert load().read_collection(collected) == ({"t.py::test_a"}, True)


@pytest.mark.parametrize(
    ("map_text", "said"),
    [
        ("level,confidence\nx,y\n", "no `test` column in the header"),
        ("test,level\nt.py::test_a\n", "row 2 has 1 of 2 columns"),
    ],
)
def test_a_malformed_map_says_what_is_wrong(map_text, said):
    module = load()
    with pytest.raises(module.MalformedMap) as caught:
        module.refresh(map_text, {"t.py::test_a"})
    assert str(caught.value) == said
