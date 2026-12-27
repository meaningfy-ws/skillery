"""The `demo` use case: the rows of `platform/demo/<table>.json` into a test target (D-2, D-3).

A file is `{"key": <column>, "rows": [{<column>: <value>}]}`, its rows the model's example instances.
A row whose key is already in the table is left as it is, so a second run adds nothing.
"""

from __future__ import annotations

import json
from collections.abc import Mapping

from .adapters.repository import Repository
from .models import PlatformError, Refused, Report, Target
from .port import PlatformTool, RowStore

_TEST_KIND = "test"


def demo(repo: Repository, tools: Mapping[str, PlatformTool], target: Target) -> Report:
    """Insert what is missing; every file is read before the first row is written."""
    if target.kind != _TEST_KIND:
        raise Refused(f"demo rows go to a test target only, and {target.name} is live")
    store = tools.get("nocodb")
    if not isinstance(store, RowStore):
        raise PlatformError(
            f"target {target.name!r} has no NocoDB to hold demo rows; add [target.nocodb]"
        )
    tables = [_table(name, content) for name, content in sorted(repo.demo_files().items())]

    running = store.version(target)
    declared = target.platforms["nocodb"].version
    notes = []
    if declared and running != declared:
        notes.append(f"nocodb on {target.name} runs {running}, platform.toml says {declared}")
    added = [
        f"{table}: {store.insert_missing(target, table, key, rows)} rows added"
        for table, key, rows in tables
    ]
    return Report(tuple(added), tuple(notes))


def _table(name: str, content: bytes) -> tuple[str, str, list[dict]]:
    try:
        document = json.loads(content)
        key, rows = document["key"], document["rows"]
        if (
            not isinstance(key, str)
            or not isinstance(rows, list)
            or not all(isinstance(row, dict) for row in rows)
        ):
            raise TypeError
    except (ValueError, KeyError, TypeError):
        raise PlatformError(
            f'platform/demo/{name} is not {{"key": <column>, "rows": [<row>]}}'
        ) from None
    return name.removesuffix(".json"), key, rows
