"""Turn the model's example instances into the prototype's JSON and TypeScript types.

``prepare_model.py <prototype.json> <output folder>``. ``prototype.json`` is
``{"schema": "<path>", "instances": [{"class": "<C>", "file": "<path>"}]}``, its paths relative to
it; an empty ``schema`` means no model yet. Exit 1: an instance breaks the model. Exit 2: the step
cannot run. After any failure the output folder is gone, so no gate reads old data.
"""

import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import ClassVar


class Stop(Exception):
    """The step stops: an exit code and the lines to print."""

    def __init__(self, code: int, *lines: str) -> None:
        super().__init__(*lines)
        self.code = code
        self.lines = lines


def cannot_read(name: object) -> Stop:
    return Stop(2, f"prepare-model: cannot read {name}")


def read_instances(path: Path, name: str) -> object:
    """Read YAML with dates left as strings: ``linkml-validate`` rejects a date object."""
    import yaml

    class Loader(yaml.SafeLoader):
        yaml_implicit_resolvers: ClassVar = {
            first: [(tag, form) for tag, form in resolvers if tag != "tag:yaml.org,2002:timestamp"]
            for first, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
        }

    try:
        return yaml.load(path.read_text(encoding="utf-8"), Loader=Loader)
    except (OSError, ValueError, yaml.YAMLError) as error:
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
                capture_output=True, text=True, check=False,
            )
            if result.returncode:
                lines = result.stdout.splitlines() or result.stderr.strip().splitlines()[-1:]
                failures += [f"{name}: {line.replace(f'{folder}/', '')}" for line in lines]
    if failures:
        raise Stop(1, *failures)


def domain_switch(folder: Path) -> str:
    """Wire both adapters of each domain folder; ``vite --mode live`` picks the live one."""
    names = sorted(path.name for path in folder.iterdir() if path.is_dir()) if folder.is_dir() else []
    for name in names:
        if not re.fullmatch(r"[a-z][a-zA-Z0-9]*", name):
            raise Stop(2, f"prepare-model: {name}: not a domain name")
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


def build(source: Path, domains: Path) -> dict[str, str]:
    """Return the output files, name to text."""
    try:
        from linkml.generators import typescriptgen
        from linkml_runtime.utils.schemaview import SchemaView
    except ImportError as error:
        raise Stop(2, "prepare-model: LinkML missing; run through uv run") from error
    validator = shutil.which("linkml-validate")
    if validator is None:
        raise Stop(2, "prepare-model: LinkML missing; run through uv run")

    try:
        settings = json.loads(source.read_text(encoding="utf-8"))
        schema_name = settings["schema"]
        entries = [(entry["class"], entry["file"]) for entry in settings["instances"]]
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise cannot_read(source) from error
    files = {"domains.ts": domain_switch(domains)}
    if not schema_name:
        return files

    schema = source.parent / schema_name
    try:
        view = SchemaView(str(schema))
        view.all_classes()
    except Exception as error:  # the loader raises many types for a schema it cannot read
        raise cannot_read(schema_name) from error

    instances: list[tuple[str, str, str]] = []
    for target, name in entries:
        stem = Path(name).stem
        if f"{stem}.json" in files:
            raise Stop(2, f"prepare-model: {stem}: duplicate")
        data = drop_blanks(view, target, read_instances(source.parent / name, name))
        text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
        instances.append((target, name, text))
        files[f"{stem}.json"] = text
    validate(validator, schema, instances)

    # LinkML 1.12.1 types a date as an undefined `date` and a decimal as `string`.
    typescriptgen.type_map.update(XSDDate="string", Decimal="number")
    files["types.ts"] = typescriptgen.TypescriptGenerator(str(schema)).serialize()
    return files


def write(out: Path, files: dict[str, str]) -> None:
    """Make ``out`` hold exactly ``files``."""
    out.mkdir(parents=True, exist_ok=True)
    for path in out.iterdir():
        if path.is_dir():
            shutil.rmtree(path)
        elif path.name not in files:
            path.unlink()
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8")


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: prepare_model.py <prototype.json> <output folder>", file=sys.stderr)
        return 2
    source, out = Path(argv[0]), Path(argv[1])
    try:
        write(out, build(source, out.parent / "domains"))
    except Stop as stop:
        shutil.rmtree(out, ignore_errors=True)
        print(*stop.lines, sep="\n", file=sys.stderr)
        return stop.code
    except BaseException:
        shutil.rmtree(out, ignore_errors=True)
        raise
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
