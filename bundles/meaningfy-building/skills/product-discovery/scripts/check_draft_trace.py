"""Check that every element a draft added to a LinkML model quotes words the user typed.

``check_draft_trace.py [--base <schema>] <schema> <words file>...``

Reads the schema and every local file it imports (an import with ``:`` in it is skipped). Each
class, attribute, slot, enumeration, permissible value and entry of a class's ``slots`` list needs
``annotations.source``: a quote of at least two words, found in one words file. Exempt: an
attribute or slot named ``id`` with ``identifier: true``, and what ``--base`` already holds.

Exit: 0 clean, 1 one line per finding, 2 something cannot be read. Read-only.
"""

import argparse
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import NamedTuple

import yaml

PREFIX_SEP = ":"  # an import holding it is no local file
IDENTIFIER = "id"  # the attribute or slot that needs no source when it is the identifier
MIN_WORDS = 2  # a quote of fewer words is too short
NO_SOURCE = "no source"


class UnreadableError(Exception):
    """A schema, base, words file or import that cannot be read."""


Unreadable = UnreadableError  # the name before the rename


class Element(NamedTuple):
    file: Path
    kind: str
    name: str
    quotes: tuple  # the element is sourced when any of these is findable


def mapping(value, path: Path) -> dict:
    if value is None:
        return {}
    if not isinstance(value, dict):
        raise UnreadableError(f"{path}: expected a mapping, got {type(value).__name__}")
    return value


def names(value, path: Path) -> list[str]:
    if value is None:
        return []
    if not isinstance(value, list) or not all(isinstance(name, str) for name in value):
        raise UnreadableError(f"{path}: expected a list of names, got {value!r}")
    return value


def read(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        raise UnreadableError(f"{path}: {error}") from error


def documents(schema: Path) -> Iterator[tuple[Path, dict]]:
    """The schema and its local imports, each file once."""
    pending, seen = [schema], set()
    while pending:
        path = pending.pop()
        if path.resolve() in seen:
            continue
        seen.add(path.resolve())
        try:
            document = mapping(yaml.safe_load(read(path)), path)
        except (yaml.YAMLError, ValueError) as error:  # ValueError: an impossible date
            raise UnreadableError(f"{path}: {' '.join(str(error).split())}") from error
        yield path, document
        pending += [
            path.parent / f"{name}.yaml"
            for name in names(document.get("imports"), path)
            if PREFIX_SEP not in name
        ]


def source(definition: dict, path: Path):
    value = mapping(definition.get("annotations"), path).get("source")
    return value.get("value") if isinstance(value, dict) else value


def is_identifier(name: str, definition: dict) -> bool:
    return name == IDENTIFIER and definition.get("identifier") is True


def _definitions(holder: dict, key: str, path: Path) -> Iterator[tuple[str, dict]]:
    for name, definition in mapping(holder.get(key), path).items():
        yield name, mapping(definition, path)


def _add(found: list, path: Path, kind: str, name: str, definition: dict) -> None:
    found.append(Element(path, kind, name, (source(definition, path),)))


def _class_elements(path: Path, document: dict, found: list, uses: list) -> None:
    """Add the classes and attributes of one file to ``found``, its slot uses to ``uses``."""
    for name, cls in _definitions(document, "classes", path):
        _add(found, path, "class", name, cls)
        for attribute, definition in _definitions(cls, "attributes", path):
            if not is_identifier(attribute, definition):
                _add(found, path, "attribute", f"{name}.{attribute}", definition)
        usage = dict(_definitions(cls, "slot_usage", path))
        for slot in names(cls.get("slots"), path):
            uses.append((path, name, slot, source(usage.get(slot, {}), path)))


def _slot_elements(
    path: Path, document: dict, found: list, slot_quotes: dict, identifiers: set
) -> None:
    """Add the slots of one file to ``found``, with their quotes; identifiers aside."""
    for name, definition in _definitions(document, "slots", path):
        if is_identifier(name, definition):
            identifiers.add(name)
        else:
            _add(found, path, "slot", name, definition)
            slot_quotes.setdefault(name, []).append(source(definition, path))


def _enum_elements(path: Path, document: dict, found: list) -> None:
    """Add the enumerations and permissible values of one file to ``found``."""
    for name, enum in _definitions(document, "enums", path):
        _add(found, path, "enum", name, enum)
        for value, definition in _definitions(enum, "permissible_values", path):
            _add(found, path, "value", f"{name}.{value}", definition)


def elements(schema: Path, held: frozenset = frozenset()) -> list[Element]:
    """Every element and slot use of the schema and its local imports, identifiers aside.

    A slot in ``held`` is not new, so its own quote does not source a use of it.
    """
    found, uses, slot_quotes, identifiers = [], [], {}, set()

    for path, document in documents(schema):
        _class_elements(path, document, found, uses)
        _slot_elements(path, document, found, slot_quotes, identifiers)
        _enum_elements(path, document, found)

    # A use is sourced by its own slot_usage or by the slot it uses.
    for path, cls, slot, own in uses:
        if slot not in identifiers:
            from_slot = [] if ("slot", slot) in held else slot_quotes.get(slot, [])
            found.append(Element(path, "slot use", f"{cls}.{slot}", (own, *from_slot)))
    return found


def normalise(text: str) -> str:
    return " ".join(text.lower().split())


def fault(quote, words: list[str]) -> str | None:
    """Why this quote does not source an element, or None when it does."""
    if not isinstance(quote, str) or not quote.strip():
        return NO_SOURCE
    quote = normalise(quote)
    if len(quote.split()) < MIN_WORDS:
        return "quote too short"
    return None if any(quote in text for text in words) else "quote not found"


def findings(schema: Path, words_files: list[Path], base: Path | None) -> Iterator[str]:
    words = [normalise(read(path)) for path in words_files]
    held = frozenset((e.kind, e.name) for e in elements(base)) if base else frozenset()
    for element in elements(schema, held):
        if (element.kind, element.name) in held:
            continue
        faults = [fault(quote, words) for quote in element.quotes]
        if all(faults):
            # Report the first quote that was given; "no source" only when there is none.
            reason = next((f for f in faults if f != NO_SOURCE), NO_SOURCE)
            yield f"{element.file}: {element.kind} {element.name}: {reason}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", type=Path, help="the model as it was before the draft")
    parser.add_argument("schema", type=Path)
    parser.add_argument("words", type=Path, nargs="+", help="files holding what the user typed")
    args = parser.parse_args(argv)
    try:
        lines = list(findings(args.schema, args.words, args.base))
    except UnreadableError as error:
        print(error, file=sys.stderr)
        return 2
    for line in lines:
        print(line)
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main())
