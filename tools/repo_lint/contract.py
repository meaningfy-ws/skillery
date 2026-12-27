"""The lint contract runner (design D-1): legacy checks, legacy advisory reports, registry rows.

Standard library, PyYAML and the environment reader only. `lint.py` imports this module and hands
`run` its legacy checks; this module never imports `lint`.
"""

from __future__ import annotations

import importlib
import json
from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date
from pathlib import Path

import yaml

from tools.config_resolver import optional

REGISTRY = Path(__file__).with_name("registry.yaml")
BLOCKING, ADVISORY = "blocking", "advisory"
LEVELS = (BLOCKING, ADVISORY)


class RegistryError(Exception):
    """The registry cannot be used; the message is `registry error: <reason>`."""

    def __init__(self, reason: str):
        super().__init__(f"registry error: {reason}")


@dataclass(frozen=True)
class Finding:
    file: str  # repo-relative; "" for a legacy finding
    line: int | None
    message: str
    fix: str | None  # non-empty for a contract check; None for a legacy finding


@dataclass(frozen=True)
class Exempt:
    file: str
    reason: str


@dataclass
class CheckResult:
    findings: list[Finding] = field(default_factory=list)
    exempt: list[Exempt] = field(default_factory=list)


@dataclass(frozen=True)
class Row:
    id: str
    function: Callable[[Path], CheckResult]
    requirement: str | None
    level: str | None  # a row without one loads; `check_declares_level` reports it
    owner: str | None = None
    due: str | None = None


@dataclass
class Entry:
    """One check's outcome in a run."""

    id: str
    requirement: str | None
    level: str | None
    legacy: bool
    result: CheckResult
    owner: str | None = None
    due: str | None = None


@dataclass
class Report:
    entries: list[Entry] = field(default_factory=list)

    @property
    def blocking_findings(self) -> list[Finding]:
        return [
            f for e in self.entries if e.level == BLOCKING or _crashed(e) for f in e.result.findings
        ]

    @property
    def exit_code(self) -> int:
        """INV-5: 1 iff a blocking finding exists."""
        return 1 if self.blocking_findings else 0


def _crashed(entry: Entry) -> bool:
    return any(f.message.startswith("check crashed: ") for f in entry.result.findings)


def load_registry(path: Path, reserved: set[str] | frozenset[str] = frozenset()) -> list[Row]:
    """Rows of `checks:` in file order; `reserved` holds the legacy names an id may not reuse."""
    try:
        data = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        raise RegistryError(f"cannot read {path}: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("checks"), list):
        raise RegistryError(f"{path} needs a top-level `checks:` list")
    rows: list[Row] = []
    seen = set(reserved)
    for i, raw in enumerate(data["checks"]):
        if not isinstance(raw, dict) or not isinstance(raw.get("id"), str):
            raise RegistryError(f"row {i} needs an `id`")
        id_ = raw["id"]
        if id_ in seen:
            raise RegistryError(f"duplicate id: {id_}")
        seen.add(id_)
        rows.append(
            Row(
                id=id_,
                function=_import_function(id_, raw.get("function")),
                requirement=raw.get("requirement"),
                level=raw.get("level"),
                owner=raw.get("owner"),
                due=None if raw.get("due") is None else str(raw["due"]),
            )
        )
    return rows


def _import_function(id_: str, target: object) -> Callable[[Path], CheckResult]:
    if not isinstance(target, str) or target.count(":") != 1:
        raise RegistryError(f"{id_}: function must be `module:name`, got {target!r}")
    module_name, name = target.split(":")
    try:
        fn: object = getattr(importlib.import_module(module_name), name)
    except (ImportError, AttributeError) as exc:
        raise RegistryError(f"{id_}: cannot import function {target}: {exc}") from exc
    if not callable(fn):
        raise RegistryError(f"{id_}: function {target} is not callable")
    return fn


def _crash(exc: Exception) -> CheckResult:
    return CheckResult(
        findings=[
            Finding(
                "",
                None,
                f"check crashed: {type(exc).__name__}: {exc}",
                "fix the check so it does not raise",
            )
        ]
    )


LegacyCheck = Callable[[Path], list[str]]


def _legacy_result(fn: LegacyCheck, repo: Path) -> CheckResult:
    try:
        return CheckResult(findings=[Finding("", None, m, None) for m in fn(repo)])
    except Exception as exc:  # noqa: BLE001 - a crash is a finding, the run goes on
        return _crash(exc)


def _line(entry: Entry, f: Finding) -> str:
    """The text line of a finding: legacy `<name>: <message>`, contract `<id> [<requirement>]: <file>:<line>: <message> — fix: <fix>`."""
    if entry.legacy:
        return f"{entry.id}: {f.message}" if entry.level == BLOCKING else f.message
    where = f"{f.file}:{f.line}: " if f.line is not None else (f"{f.file}: " if f.file else "")
    rule = f"{entry.id} [{entry.requirement}]" if entry.requirement else entry.id
    return f"{rule}: {where}{f.message}" + (f" — fix: {f.fix}" if f.fix else "")


def render_text(report: Report, candidates: list[str] | tuple[str, ...] = ()) -> str:
    """Design D-2. `candidates` are the legacy duplicate-fact lines, printed after a failing list only."""
    blocking = [
        (e, f)
        for e in report.entries
        if e.level == BLOCKING or _crashed(e)
        for f in e.result.findings
    ]
    out: list[str] = []
    if blocking:
        out.append(f"FAIL — {len(blocking)} problem(s):")
        out += [f"  - {_line(e, f)}" for e, f in blocking]
        if candidates:
            out.append(
                f"\n(assist) {len(candidates)} duplicate-fact candidate(s) for manual G-DUP review:"
            )
            out += [f"  ? {c}" for c in candidates]
    else:
        out.append("OK — repository self-consistent.")
    for e in report.entries:
        if e.level == ADVISORY and e.result.findings and not _crashed(e):
            out.append(f"\n(assist) {len(e.result.findings)} {e.id} note(s) — non-blocking:")
            out += [f"  ? {_line(e, f)}" for f in e.result.findings]
    for e in report.entries:
        if e.result.exempt:
            items = "; ".join(f"{x.file} ({x.reason})" for x in e.result.exempt)
            out.append(f"(assist) {e.id}: {len(e.result.exempt)} exempt: {items}")
    return "\n".join(out) + "\n"


def _status(entry: Entry) -> str:
    if not entry.result.findings:
        return "pass"
    return "fail" if entry.level == BLOCKING or _crashed(entry) else "note"


def _run_date() -> str:
    return optional("REPO_LINT_DATE") or date.today().isoformat()


def to_json_object(report: Report) -> dict[str, object]:
    """Design D-3. `overdue` is set here, from the run date; a check reads no clock."""
    today = _run_date()
    checks = []
    for e in report.entries:
        findings = sorted(
            e.result.findings, key=lambda f: (f.file, -1 if f.line is None else f.line, f.message)
        )
        checks.append(
            {
                "id": e.id,
                "requirement": e.requirement,
                "level": e.level,
                "legacy": e.legacy,
                "owner": e.owner,
                "due": e.due,
                "overdue": e.due is not None and e.due < today,
                "status": _status(e),
                "findings": [
                    {"file": f.file, "line": f.line, "message": f.message, "fix": f.fix}
                    for f in findings
                ],
                "exempt": [
                    {"file": x.file, "reason": x.reason}
                    for x in sorted(e.result.exempt, key=lambda x: (x.file, x.reason))
                ],
            }
        )
    return {"schema": "repo-lint/1", "ok": report.exit_code == 0, "checks": checks}


def write_json(report: Report, path: Path) -> None:
    """Write the D-3 object: sorted keys, two-space indent, no timestamp. Raises OSError if unwritable."""
    text = json.dumps(to_json_object(report), indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    Path(path).write_text(text, encoding="utf-8")


def run(
    repo: Path,
    registry: Path = REGISTRY,
    legacy: tuple[LegacyCheck, ...] = (),
    advisory: tuple[tuple[str, LegacyCheck], ...] = (),
) -> Report:
    """The legacy checks, the legacy advisory `(label, function)` pairs, then registry rows in file order."""
    rows = load_registry(
        registry, reserved={fn.__name__ for fn in legacy} | {label for label, _ in advisory}
    )
    report = Report()
    for fn in legacy:
        report.entries.append(Entry(fn.__name__, None, BLOCKING, True, _legacy_result(fn, repo)))
    for label, fn in advisory:
        report.entries.append(Entry(label, None, ADVISORY, True, _legacy_result(fn, repo)))
    for r in rows:
        try:
            result = r.function(repo)
        except Exception as exc:  # noqa: BLE001
            result = _crash(exc)
        report.entries.append(Entry(r.id, r.requirement, r.level, False, result, r.owner, r.due))
    return report
