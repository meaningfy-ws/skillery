"""The secret gate every file passes before it enters `platform/` (D-6, DEC-5).

A finding names the file, the object and the rule, never the value.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import tempfile
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Protocol

import tomllib

from .models import PlatformError, Refused, normalise

EXCEPTIONS = "secret-exceptions.toml"

_SECRET_NAME = re.compile(
    r"password|passwd|secret|token|api[-_]?key|authorization|cookie", re.IGNORECASE
)
_URL_WITH_PASSWORD = re.compile(r"""[a-z][a-z0-9+.-]*://[^/\s:@'"]*:[^/\s@'"]+@""", re.IGNORECASE)
_PLACEHOLDER = re.compile(r"\$\{[^}]+\}")
_EXPRESSION = re.compile(r"\{\{.*?\}\}|\$\{[^}]+\}", re.DOTALL)
# What may stand beside an expression: the scheme of an `Authorization` header and separators.
_BESIDE = re.compile(r"(?:\b(?:bearer|basic|token)\b|[\s:])*", re.IGNORECASE)
_WORKFLOWS = "n8n/workflows/"
_CARRIED_DATA = ("pinData", "staticData")
_LEAKS = 3
_ROOT_SCHEMA = "__root_schema__"
_CHILDREN = "children"
_DSL = "dsl"
_COLUMN_NAME_MAP = "columnNameMap"
_VALUE = "value"
_OPEN = "{{"


class Scanner(Protocol):
    def require(self) -> None:
        """Raise `PlatformError` when the scan cannot run."""

    def scan(self, folder: Path) -> None:
        """Raise `Refused` when a file under `folder` holds a secret."""


class Gitleaks:
    """`gitleaks dir <folder>` with its default rules, which nothing on the machine overrides."""

    def require(self) -> None:
        if shutil.which("gitleaks") is None:
            raise PlatformError(
                "gitleaks is not installed; install it (https://github.com/gitleaks/gitleaks) first"
            )

    def scan(self, folder: Path) -> None:
        self.require()
        if not folder.is_dir():
            raise PlatformError(f"gitleaks failed: {folder} is not a folder")
        # Its default rules skip files by path (`package-lock.json`, images, `node_modules/`), and a
        # path here holds the name a person gave an object: scan copies under names it cannot skip.
        with tempfile.TemporaryDirectory(prefix="platform-scan-") as scratch:
            originals = {}
            for number, file in enumerate(
                sorted(path for path in folder.rglob("*") if path.is_file())
            ):
                originals[f"{number}.txt"] = file
                shutil.copyfile(file, Path(scratch) / f"{number}.txt")
            self._run(Path(scratch), folder, originals)

    def _run(self, scratch: Path, folder: Path, originals: Mapping[str, Path]) -> None:
        command = [
            "gitleaks",
            "dir",
            str(scratch),
            f"--exit-code={_LEAKS}",  # its default, 1, is also how it reports its own failures
            "--redact",
            "--no-banner",
            "--log-level=error",
            "--ignore-gitleaks-allow",
            f"--gitleaks-ignore-path={scratch}",  # else the .gitleaksignore of the working directory
            "--report-format=json",
            "--report-path=-",
        ]
        # GITLEAKS_CONFIG and GITLEAKS_CONFIG_TOML would replace the rules.
        env = {key: value for key, value in os.environ.items() if not key.startswith("GITLEAKS_")}
        done = subprocess.run(command, capture_output=True, text=True, env=env, check=False)
        if done.returncode == _LEAKS:
            findings = "; ".join(
                sorted(
                    _reported(folder, originals[Path(item["File"]).name], item)
                    for item in json.loads(done.stdout)
                )
            )
            raise Refused(f"gitleaks found a secret, nothing was written: {findings}")
        if done.returncode:
            raise PlatformError(f"gitleaks failed (exit {done.returncode}): {done.stderr.strip()}")


def _reported(folder: Path, file: Path, finding: Mapping[str, object]) -> str:
    """One finding of the gitleaks report as file, object, rule and line: never what it matched."""
    where = _where(file.relative_to(folder).as_posix(), file.read_bytes())
    return f"{where}: {finding['RuleID']} at line {finding['StartLine']}"


def _where(path: str, content: bytes) -> str:
    """A file and, when it carries a name, the object it describes."""
    data = _parsed(content)
    name = data.get("name") if isinstance(data, dict) else None
    return f"{path} ({name})" if isinstance(name, str) else path


class Gate:
    def __init__(self, scanner: Scanner) -> None:
        self._scanner = scanner

    def require(self) -> None:
        self._scanner.require()

    def check(self, files: Mapping[str, bytes], exceptions: bytes | None) -> None:
        """Refuse `files` on a secret-like name, a URL with a password or a scanner finding."""
        allowed = _allowed(exceptions)
        findings = [
            finding
            for path, content in sorted(files.items())
            for finding in _findings(path, content, allowed)
        ]
        if findings:
            raise Refused(f"a secret would enter git, nothing was written: {'; '.join(findings)}")
        if not files:
            return
        with tempfile.TemporaryDirectory(prefix="platform-scan-") as scratch:
            for path, content in files.items():
                file = Path(scratch) / path
                file.parent.mkdir(parents=True, exist_ok=True)
                file.write_bytes(content)
            self._scanner.scan(Path(scratch))


def drop_data(files: Mapping[str, bytes]) -> dict[str, bytes]:
    """`files` without the data n8n carries inside a workflow definition."""
    kept = dict(files)
    for path, content in files.items():
        if path.startswith(_WORKFLOWS):
            workflow = _parsed(content)
            if isinstance(workflow, dict) and any(key in workflow for key in _CARRIED_DATA):
                kept[path] = normalise(
                    {k: v for k, v in workflow.items() if k not in _CARRIED_DATA}
                )
    return kept


def _parsed(content: bytes) -> object:
    try:
        return json.loads(content)
    except ValueError:
        return None


def _allowed(exceptions: bytes | None) -> set[tuple[str, str]]:
    """The (file, key path) pairs the person said are no secret."""
    if exceptions is None:
        return set()
    try:
        entries = tomllib.loads(exceptions.decode()).get("exception", [])
        allowed = set()
        for entry in entries:
            if not entry["reason"].strip():
                raise ValueError("an empty reason")
            allowed.add((entry["file"], entry["key"]))
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise PlatformError(
            f"platform/{EXCEPTIONS} needs `file`, `key` and `reason` in each [[exception]]: {error!r}"
        ) from None
    return allowed


def _findings(path: str, content: bytes, allowed: set[tuple[str, str]]) -> Iterator[str]:
    where = _where(path, content)
    if _URL_WITH_PASSWORD.search(content.decode(errors="replace")):
        yield f"{where}: a URL holds a password"
    for keys in _named_literals(_parsed(content), (), False, path):
        key = ".".join(keys)
        if (path, key) not in allowed:
            yield f"{where}: a literal value under a secret-like name at {key}"


def _keyed_by_name(keys: tuple[str, ...], path: str) -> bool:
    """Whether the keys of the map at `keys` are names a person gave: nodes, bases, tables, views, columns,
    fields, widgets."""
    if path.startswith("n8n/"):
        return keys == ("connections",)
    if path.startswith("nocodb/"):
        return keys[-1:] in (("bases",), ("tables",), ("views",))
    # In a widget: a form's fields; a table's columns (`column…Map` in the older one); a list's widgets.
    if _ROOT_SCHEMA in keys and keys[-1] == _CHILDREN:
        return True
    return _DSL in keys and keys[-1] in (
        "primaryColumns",
        "columnNameMap",
        "columnTypeMap",
        "template",
    )


def _named_literals(
    data: object, keys: tuple[str, ...], secret: bool, path: str
) -> Iterator[tuple[str, ...]]:
    """The key paths of literal strings under a secret-like key, header or parameter."""
    n8n = path.startswith("n8n/")
    if isinstance(data, dict):
        # A header or parameter is a pair: its name under `name` or `key`, its content under `value`.
        pair = any(
            isinstance(data.get(k), str) and _SECRET_NAME.search(data[k]) for k in ("name", "key")
        )
        named = _keyed_by_name(keys, path)
        for key, item in data.items():
            # Only `columnNameMap` holds text by name; the other maps hold objects, so nothing else is a name's.
            by_name = named and (isinstance(item, dict) or keys[-1] == _COLUMN_NAME_MAP)
            under = (
                secret
                or (not by_name and bool(_SECRET_NAME.search(key)))
                or (pair and key == _VALUE)
            )
            # A node's `credentials` are keyed by type (`…Token`) and hold a reference, not the secret.
            if (
                n8n
                and keys[-1:] == ("credentials",)
                and isinstance(item, dict)
                and item.keys() <= {"id", "name"}
            ):
                under = False
            yield from _named_literals(item, (*keys, key), under, path)
    elif isinstance(data, list):
        for index, item in enumerate(data):
            yield from _named_literals(item, (*keys, str(index)), secret, path)
    elif secret and isinstance(data, str) and data and not _is_expression(data, n8n):
        yield keys


def _is_expression(value: str, n8n: bool) -> bool:
    if n8n and value.startswith("="):
        if _OPEN not in value:
            return True
        value = value[1:]
    if _OPEN in value:
        rest, found = _EXPRESSION.subn(" ", value)
        return bool(found) and bool(_BESIDE.fullmatch(rest))
    return bool(_PLACEHOLDER.fullmatch(value))
