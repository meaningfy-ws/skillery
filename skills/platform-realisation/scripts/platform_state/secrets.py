"""The secret gate every file passes before it enters `platform/` (D-6, DEC-5).

A finding names the file, the object and the rule, never the value.
"""

from __future__ import annotations

import json
import re
import shutil
import tempfile
import tomllib
from collections.abc import Iterator, Mapping
from pathlib import Path
from typing import Protocol

from .models import PlatformError, Refused, normalise

EXCEPTIONS = "secret-exceptions.toml"

_SECRET_NAME = re.compile(r"password|passwd|secret|token|api[-_]?key|authorization|cookie", re.IGNORECASE)
_URL_WITH_PASSWORD = re.compile(r"""[a-z][a-z0-9+.-]*://[^/\s:@'"]*:[^/\s@'"]+@""", re.IGNORECASE)
_PLACEHOLDER = re.compile(r"\$\{[^}]+\}")
_WORKFLOWS = "n8n/workflows/"
_CARRIED_DATA = ("pinData", "staticData")


class Scanner(Protocol):
    def require(self) -> None:
        """Raise `PlatformError` when the scan cannot run."""

    def scan(self, folder: Path) -> None:
        """Raise `Refused` when a file under `folder` holds a secret."""


class Gitleaks:
    """`gitleaks dir <folder>`, which no exception overrides.

    The run is not built: it has to be written and tried where `gitleaks` is installed. Until then
    the gate is closed, so nothing enters `platform/` through it.
    """

    def require(self) -> None:
        if shutil.which("gitleaks") is None:
            raise PlatformError("gitleaks is not installed; install it (https://github.com/gitleaks/gitleaks) first")

    def scan(self, folder: Path) -> None:
        self.require()
        raise PlatformError("the gitleaks run is not built yet; nothing was written")


class Gate:
    def __init__(self, scanner: Scanner) -> None:
        self._scanner = scanner

    def require(self) -> None:
        self._scanner.require()

    def check(self, files: Mapping[str, bytes], exceptions: bytes | None) -> None:
        """Refuse `files` on a secret-like name, a URL with a password or a scanner finding."""
        allowed = _allowed(exceptions)
        findings = [finding for path, content in sorted(files.items()) for finding in _findings(path, content, allowed)]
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
                kept[path] = normalise({k: v for k, v in workflow.items() if k not in _CARRIED_DATA})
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
    data = _parsed(content)
    name = data.get("name") if isinstance(data, dict) else None
    where = f"{path} ({name})" if isinstance(name, str) else path
    if _URL_WITH_PASSWORD.search(content.decode(errors="replace")):
        yield f"{where}: a URL holds a password"
    for keys in _named_literals(data, (), False, path.startswith("n8n/")):
        key = ".".join(keys)
        if (path, key) not in allowed:
            yield f"{where}: a literal value under a secret-like name at {key}"


def _named_literals(data: object, keys: tuple[str, ...], secret: bool, n8n: bool) -> Iterator[tuple[str, ...]]:
    """The key paths of literal strings under a secret-like key, header or parameter."""
    if isinstance(data, dict):
        # A header or parameter is a pair: its name under `name` or `key`, its content under `value`.
        pair = any(isinstance(data.get(k), str) and _SECRET_NAME.search(data[k]) for k in ("name", "key"))
        for key, item in data.items():
            under = bool(_SECRET_NAME.search(key)) or (pair and key == "value")
            yield from _named_literals(item, (*keys, key), under, n8n)
    elif isinstance(data, list):
        for index, item in enumerate(data):
            yield from _named_literals(item, (*keys, str(index)), secret, n8n)
    elif secret and isinstance(data, str) and data and not _is_expression(data, n8n):
        yield keys


def _is_expression(value: str, n8n: bool) -> bool:
    if n8n and value.startswith("="):
        return True
    return ("{{" in value and "}}" in value) or bool(_PLACEHOLDER.fullmatch(value))
