"""The present behaviour of ``prepare_model.py`` in the lines its cleaning changes.

The mutation run of ``own-code-shipped-scripts`` D-3 left one mutant alive in a changed line: the
text that lists the reserved domain names. Each name is refused today; this file says so.
"""

import importlib.util
from pathlib import Path

import pytest

SCRIPT = (
    Path(__file__).resolve().parents[1]
    / "skills/product-discovery/assets/template/scripts/prepare_model.py"
)
_spec = importlib.util.spec_from_file_location("prepare_model_present", SCRIPT)
prepare_model = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(prepare_model)

CANNOT_RUN = 2
RESERVED = [
    "arguments",
    "await",
    "break",
    "case",
    "catch",
    "class",
    "const",
    "continue",
    "debugger",
    "default",
    "delete",
    "do",
    "else",
    "enum",
    "eval",
    "export",
    "extends",
    "false",
    "finally",
    "for",
    "function",
    "if",
    "implements",
    "import",
    "in",
    "instanceof",
    "interface",
    "let",
    "mode",
    "new",
    "null",
    "package",
    "private",
    "protected",
    "public",
    "return",
    "static",
    "super",
    "switch",
    "this",
    "throw",
    "true",
    "try",
    "typeof",
    "undefined",
    "var",
    "void",
    "while",
    "with",
    "yield",
]


@pytest.mark.parametrize("name", RESERVED)
def test_a_reserved_word_is_no_domain_name(tmp_path, name):
    (tmp_path / name).mkdir()

    with pytest.raises(prepare_model.Stop) as stopped:
        prepare_model.domain_switch(tmp_path)

    assert stopped.value.code == CANNOT_RUN
    assert stopped.value.lines == (f"prepare-model: {name}: not a domain name",)


def test_the_reserved_words_are_these_and_no_other():
    assert frozenset(RESERVED) == prepare_model.RESERVED
