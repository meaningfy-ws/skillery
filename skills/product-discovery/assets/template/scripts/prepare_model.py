"""Turn the model's example instances into the prototype's JSON and TypeScript types.

``prepare_model.py <prototype.json> <output folder>``. ``prototype.json`` is
``{"schema": "<path>", "instances": [{"class": "<C>", "file": "<path>"}]}``, its paths relative to
it; an empty ``schema`` means no model yet. Exit 1: an instance breaks the model. Exit 2: the step
cannot run. The output folder is named ``generated``; any other target is refused untouched. After
any other failure it is gone, so no gate reads old data.

``prepare_model.py --static <prototype.json> <path>/data.js`` writes that one file instead,
``window.DATA = {<file stem>: <instances>};``, and removes it alone after a failure.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import ClassVar

# Names that `export const <name>` cannot take in a module, and `mode`, which domains.ts uses itself.
RESERVED = frozenset(
    [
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
)


TIMESTAMP_TAG = "tag:yaml.org,2002:timestamp"  # the YAML form that reads a date as an object
PATHS = 2  # the settings file and the target
STATIC_NAME = "data.js"
FOLDER_NAME = "generated"


class StopError(Exception):
    """The step stops: an exit code and the lines to print."""

    def __init__(self, code: int, *lines: str) -> None:
        super().__init__(*lines)
        self.code = code
        self.lines = lines


Stop = StopError  # the name before the rename


def cannot_read(name: object) -> StopError:
    return StopError(2, f"prepare-model: cannot read {name}")


def read_instances(path: Path, name: str) -> object:
    """Read YAML with dates left as strings: ``linkml-validate`` rejects a date object."""
    import yaml

    class Loader(yaml.SafeLoader):
        yaml_implicit_resolvers: ClassVar = {
            first: [(tag, form) for tag, form in resolvers if tag != TIMESTAMP_TAG]
            for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
        }

    try:
        return yaml.load(path.read_text(encoding="utf-8"), Loader=Loader)
    except (OSError, RecursionError, ValueError, yaml.YAMLError) as error:
        raise cannot_read(name) from error


def drop_blanks(view, target: str, value: object) -> object:
    """Leave out blank optional values: a ``null`` fails the type check far from its instance."""
    if isinstance(value, list):
        return [drop_blanks(view, target, item) for item in value]
    if not isinstance(value, dict) or target not in view.all_classes():
        return value
    from linkml_runtime.utils.formatutils import underscore

    slots = {underscore(slot.alias or slot.name): slot for slot in view.class_induced_slots(target)}
    kept = {}
    for key, item in value.items():
        slot = slots.get(key)
        if slot is not None:
            if item is None and not (slot.required or slot.identifier):
                continue
            if slot.multivalued and isinstance(item, dict):  # inlined, keyed by identifier
                item = {k: drop_blanks(view, slot.range, v) for k, v in item.items()}
            else:
                item = drop_blanks(view, slot.range, item)
        kept[key] = item
    return kept


def validate(validator: str, schema: Path, instances: list[tuple[str, str, str]]) -> None:
    """Check each ``(class, file name, JSON text)`` and report every one that breaks the model."""
    failures: list[str] = []
    with tempfile.TemporaryDirectory() as folder:
        for target, name, text in instances:
            data = Path(folder, f"{Path(name).stem}.json")
            data.write_text(text, encoding="utf-8")
            result = subprocess.run(
                [validator, "-s", str(schema), "-C", target, str(data)],
                capture_output=True,
                text=True,
                check=False,
            )
            if result.returncode:
                lines = result.stdout.splitlines() or result.stderr.strip().splitlines()[-1:]
                if not lines:
                    raise StopError(
                        2,
                        f"prepare-model: {name}: linkml-validate failed with exit "
                        f"{result.returncode} and no output",
                    )
                failures += [f"{name}: {line.replace(f'{folder}/', '')}" for line in lines]
    if failures:
        raise StopError(1, *failures)


def domain_switch(folder: Path) -> str:
    """Wire both adapters of each domain folder; ``vite --mode live`` picks the live one."""
    names = (
        sorted(path.name for path in folder.iterdir() if path.is_dir()) if folder.is_dir() else []
    )
    taken = RESERVED | {
        f"{name}{suffix}" for name in names for suffix in ("Live", "Mock", "Port", "Both")
    }
    for name in names:
        if name in taken or not re.fullmatch(r"[a-z][a-zA-Z0-9]*", name):
            raise StopError(2, f"prepare-model: {name}: not a domain name")
    if not names:
        return "export {}\n"
    imports = "".join(
        f"import {{ live as {d}Live }} from '../domains/{d}/live'\n"
        f"import {{ mock as {d}Mock }} from '../domains/{d}/mock'\n"
        f"import type {{ Port as {d}Port }} from '../domains/{d}/port'\n"
        for d in names
    )
    switches = "".join(
        f"const {d}Both: Record<'mock' | 'live', {d}Port> = {{ mock: {d}Mock, live: {d}Live }}\n"
        f"export const {d} = {d}Both[mode]\n"
        for d in names
    )
    return f"{imports}\nconst mode = import.meta.env.MODE === 'live' ? 'live' : 'mock'\n{switches}"


def to_json(data: object) -> str:
    return json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False)


def find_validator() -> str:
    """Return ``linkml-validate``, after checking the LinkML library is there too."""
    try:
        import linkml.generators  # noqa: F401
        import linkml_runtime  # noqa: F401
    except ImportError as error:
        raise StopError(2, "prepare-model: LinkML missing; run through uv run") from error
    validator = shutil.which("linkml-validate")
    if validator is None:
        raise StopError(2, "prepare-model: LinkML missing; run through uv run")
    return validator


def read_settings(source: Path) -> tuple[str, list[tuple[str, str]]]:
    """Return the schema path and each ``(class, instance file)``."""
    try:
        settings = json.loads(source.read_text(encoding="utf-8"))
        schema_name = settings["schema"]
        entries = [(entry["class"], entry["file"]) for entry in settings["instances"]]
        if not all(isinstance(text, str) for text in (schema_name, *sum(entries, ()))):
            raise TypeError("a setting is no text")
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise cannot_read(source) from error
    return schema_name, entries


def read_model(
    source: Path, validator: str, schema_name: str, entries: list[tuple[str, str]]
) -> dict[str, object]:
    """Return the cleaned and validated instances, file stem to data."""
    from linkml_runtime.utils.schemaview import SchemaView

    schema = source.parent / schema_name
    try:
        view = SchemaView(str(schema))
        view.all_classes()
    except Exception as error:  # the loader raises many types for a schema it cannot read
        raise cannot_read(schema_name) from error

    rows: dict[str, object] = {}
    instances: list[tuple[str, str, str]] = []
    for target, name in entries:
        stem = Path(name).stem
        if stem in rows:
            raise StopError(2, f"prepare-model: {stem}: duplicate")
        data = read_instances(source.parent / name, name)
        try:  # YAML can hold what a JSON file cannot: a binary, `.nan`, an alias to its own parent
            rows[stem] = drop_blanks(view, target, data)
            text = to_json(rows[stem]) + "\n"
            text.encode("utf-8")
            instances.append((target, name, text))
        except (RecursionError, TypeError, ValueError) as error:
            raise StopError(2, f"prepare-model: cannot read {name}: {error}") from error
    validate(validator, schema, instances)
    return rows


def build(source: Path, domains: Path) -> dict[str, str]:
    """Return the output files, name to text."""
    validator = find_validator()
    schema_name, entries = read_settings(source)
    files = {"domains.ts": domain_switch(domains)}
    if not schema_name:
        return files

    rows = read_model(source, validator, schema_name, entries)
    files.update({f"{stem}.json": to_json(data) + "\n" for stem, data in rows.items()})

    from linkml.generators import typescriptgen

    # LinkML 1.12.1 types a date as an undefined `date` and a decimal as `string`.
    typescriptgen.type_map.update(XSDDate="string", Decimal="number")
    schema = source.parent / schema_name
    files["types.ts"] = typescriptgen.TypescriptGenerator(str(schema)).serialize()
    return files


def write_static(source: Path, target: Path) -> None:
    """Write the instances as ``window.DATA``, for a page opened from disk."""
    validator = find_validator()
    schema_name, entries = read_settings(source)
    rows = read_model(source, validator, schema_name, entries) if schema_name else {}
    target.write_text(f"window.DATA = {to_json(rows)};\n", encoding="utf-8")


def write(out: Path, files: dict[str, str]) -> None:
    """Make ``out`` hold exactly ``files``; a link in it is removed, never followed."""
    out.mkdir(parents=True, exist_ok=True)
    for path in out.iterdir():
        if path.is_dir() and not path.is_symlink():
            shutil.rmtree(path)
        elif path.is_symlink() or path.name not in files:
            path.unlink()
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8")


def main(argv: list[str]) -> int:
    static = argv[:1] == ["--static"]
    paths = argv[1:] if static else argv
    if len(paths) != PATHS:
        print(
            "usage: prepare_model.py <prototype.json> <output folder>\n"
            "       prepare_model.py --static <prototype.json> <path>/data.js",
            file=sys.stderr,
        )
        return 2
    source, out = Path(paths[0]), Path(paths[1])
    if static and (out.name != STATIC_NAME or out.is_dir() or out.is_symlink()):
        print(f"prepare-model: {out}: the target must be a data.js file", file=sys.stderr)
        return 2
    if not static and (out.name != FOLDER_NAME or out.is_symlink()):
        print(f"prepare-model: {out}: the target must be a folder named generated", file=sys.stderr)
        return 2

    def discard() -> None:
        if static:
            out.unlink(missing_ok=True)
        else:
            shutil.rmtree(out, ignore_errors=True)

    try:
        if static:
            write_static(source, out)
        else:
            write(out, build(source, out.parent / "domains"))
    except StopError as stop:
        discard()
        print(*stop.lines, sep="\n", file=sys.stderr)
        return stop.code
    except BaseException:
        discard()
        raise
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
