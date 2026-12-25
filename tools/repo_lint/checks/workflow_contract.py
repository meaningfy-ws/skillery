"""Workflow contract checks (workflow-contract design D-5): SY-2 `workflow_schema` (every workflow file is valid
against the one schema) and the advisory phase checks SK-4 to SK-7 and SK-12 over the default workflow files."""

from __future__ import annotations

import json
from collections.abc import Callable, Iterator
from functools import cache, partial
from itertools import chain
from pathlib import Path

import yaml

from tools.bundle_gen.gen import CORE_BUNDLE, load
from tools.repo_lint.contract import CheckResult, Exempt, Finding
from tools.roadmap import derive as roadmap_derive

SCHEMA_REL = "skills/guardrails/assets/schemas/workflow.schema.yaml"
DEFAULTS_GLOB = "skills/*/assets/workflows/*.workflow.json"
OVERRIDES_GLOB = "docs/navigator/*.workflow.json"


def _json_path(path) -> str:
    out = "$"
    for part in path:
        out += f"[{part}]" if isinstance(part, int) else f".{part}"
    return out


def workflow_schema(repo: Path) -> CheckResult:
    result = CheckResult()
    try:
        from jsonschema import Draft202012Validator, SchemaError
        from referencing.exceptions import Unresolvable  # a dependency of jsonschema
    except ImportError:
        result.findings.append(
            Finding(
                SCHEMA_REL,
                None,
                "jsonschema is not installed",
                "pip install -r requirements-dev.txt",
            )
        )
        return result
    try:
        schema = yaml.safe_load((repo / SCHEMA_REL).read_text(encoding="utf-8"))
        if not isinstance(schema, dict):
            raise ValueError("not a mapping")
    except (OSError, ValueError, yaml.YAMLError) as exc:
        result.findings.append(
            Finding(
                SCHEMA_REL,
                None,
                f"{SCHEMA_REL} missing or unparseable: {exc}",
                f"create {SCHEMA_REL}, the one workflow schema",
            )
        )
        return result
    try:
        Draft202012Validator.check_schema(schema)
    except SchemaError as exc:
        result.findings.append(
            Finding(
                SCHEMA_REL,
                None,
                f"not a valid JSON Schema: {_json_path(exc.path)}: {exc.message}",
                "correct the schema; no workflow file is checked until it is valid",
            )
        )
        return result
    defs = schema.get("$defs", {})
    if "override" not in defs:
        result.findings.append(
            Finding(
                SCHEMA_REL,
                None,
                "has no $defs/override, the form of a repository's own file",
                "add $defs/override; no workflow file is checked without it",
            )
        )
        return result
    validators = {
        "default": Draft202012Validator(schema),
        "repo": Draft202012Validator({"$ref": "#/$defs/override", "$defs": defs}),
    }
    files = [(p, "default") for p in sorted(repo.glob(DEFAULTS_GLOB))]
    if not files:
        result.findings.append(
            Finding(
                DEFAULTS_GLOB,
                None,
                "no default workflow file matches this path",
                "restore the files, or correct DEFAULTS_GLOB when they moved",
            )
        )
    files += [(p, "repo") for p in sorted(repo.glob(OVERRIDES_GLOB))]
    for path, origin in files:
        rel = path.relative_to(repo).as_posix()
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            result.findings.append(
                Finding(rel, None, f"not valid JSON: {exc}", "make the file one valid JSON object")
            )
            continue
        try:
            error = next(
                iter(
                    sorted(
                        validators[origin].iter_errors(data), key=lambda e: [str(p) for p in e.path]
                    )
                ),
                None,
            )
        except Unresolvable as exc:
            result.findings.append(
                Finding(SCHEMA_REL, None, f"a $ref does not resolve: {exc}", "correct the $ref")
            )
            return result
        if error is not None:
            result.findings.append(
                Finding(
                    rel,
                    None,
                    f"{_json_path(error.absolute_path)}: {error.message}",
                    f"fix the file to match {SCHEMA_REL}",
                )
            )
    return result


ROLES_REL = "skills/guardrails/assets/role-inventory.json"
DEPENDENCIES_REL = "dependencies.yaml"
ROADMAP_REL = roadmap_derive.ROADMAP_FILE
CHANGES_REL = "openspec/changes"


def _workflows(repo: Path) -> Iterator[tuple[str, dict]]:
    """Default workflow files that are a JSON object; any other file is `workflow_schema`'s to report."""
    for path in sorted(repo.glob(DEFAULTS_GLOB)):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(data, dict):
            yield path.relative_to(repo).as_posix(), data


def _phases(data: dict) -> Iterator[tuple[str, dict]]:
    """(label, phase) of each phase that is an object, when `phases` is a list; the rest is skipped."""
    phases = data.get("phases")
    if not isinstance(phases, list):
        return
    for i, phase in enumerate(phases):
        if isinstance(phase, dict):
            yield str(phase.get("id", i)), phase


def _each_phase(repo: Path, problem: Callable[[dict], str | None], fix: str) -> CheckResult:
    result = CheckResult()
    for rel, data in _workflows(repo):
        for label, phase in _phases(data):
            message = problem(phase)
            if message:
                result.findings.append(Finding(rel, None, f"phase '{label}' {message}", fix))
    return result


def _missing(*keys: str) -> Callable[[dict], str | None]:
    def problem(phase: dict) -> str | None:
        absent = [k for k in keys if k not in phase]
        return "has no " + " and no ".join(f"`{k}`" for k in absent) if absent else None

    return problem


def workflow_phase_contract(repo: Path) -> CheckResult:
    """SK-7: every phase names what it `loads` and where it goes `next`."""
    return _each_phase(
        repo,
        _missing("loads", "next"),
        "add the missing keys to the phase "
        "(docs/modules/ROOT/pages/development/workflows.adoc, the phase contract)",
    )


def workflow_phase_roles(repo: Path) -> CheckResult:
    """SK-5: every phase names a `proponent` and an `opponent`."""
    return _each_phase(
        repo,
        _missing("proponent", "opponent"),
        "name the role that produces and the role or human that challenges the phase",
    )


def workflow_phase_model(repo: Path) -> CheckResult:
    """SK-12: every phase names its `model`."""
    return _each_phase(
        repo,
        _missing("model"),
        "set `model` to fable, opus, sonnet or haiku, as the proponent role's",
    )


def workflow_decision_policy(repo: Path) -> CheckResult:
    """SK-6: every workflow lists what it escalates in `decisions.escalate`."""
    result = CheckResult()
    for rel, data in _workflows(repo):
        decisions = data.get("decisions", {})
        if isinstance(decisions, dict) and "escalate" not in decisions:
            result.findings.append(
                Finding(
                    rel,
                    None,
                    f"workflow '{data.get('name', rel)}' has no `decisions.escalate`",
                    "add `decisions: {escalate: [...]}` naming what goes to the developer",
                )
            )
    return result


def _read_roles(repo: Path) -> set[str]:
    roles = json.loads((repo / ROLES_REL).read_text(encoding="utf-8"))["roles"]
    return {str(k) for k in roles}


def _read_epics(repo: Path) -> set[str]:
    """The epic ids of the roadmap; a malformed initiative or epic is skipped."""
    epics: set[str] = set()
    for initiative in yaml.safe_load((repo / ROADMAP_REL).read_text(encoding="utf-8"))[
        "initiatives"
    ]:
        listed = initiative.get("epics") if isinstance(initiative, dict) else None
        for epic in listed if isinstance(listed, list) else []:
            if isinstance(epic, dict) and isinstance(epic.get("id"), str):
                epics.add(epic["id"])
    return epics


class _Sources:
    """The three register files, each read on first need; a missing or unparseable one is one finding."""

    def __init__(self, repo: Path, result: CheckResult) -> None:
        self.repo, self.result, self._cache = repo, result, {}

    def get(self, rel: str, reader: Callable[[Path], set | dict]) -> set | dict | None:
        if rel not in self._cache:
            try:
                self._cache[rel] = reader(self.repo)
            except (
                OSError,
                ValueError,
                KeyError,
                TypeError,
                AttributeError,
                yaml.YAMLError,
            ) as exc:
                self._cache[rel] = None
                self.result.findings.append(
                    Finding(
                        rel,
                        None,
                        f"{rel} missing or unparseable: {exc}",
                        f"restore {rel}; references that need it are not checked",
                    )
                )
        return self._cache[rel]


def _loads_resolves(repo: Path, entry: str, externals: dict[str, str | None] | None) -> bool | None:
    """True or False; None when the answer needs `dependencies.yaml` and it is unavailable."""
    if externals is not None and entry in externals:
        return True
    skill, _, sub = entry.partition("/")
    if not skill or "//" in entry:  # `/x` and `x//etc` would leave skills/<skill>/
        return False
    folder = repo / "skills" / skill
    if ".." in entry.split("/") or not folder.is_dir():
        return None if externals is None else False
    return (folder / sub).exists() if sub else True


def _next_resolves(target: str, own: set[str], by_workflow: dict[str, set[str]]) -> bool:
    workflow, sep, phase = target.partition(":")
    return phase in by_workflow.get(workflow, set()) if sep else target in own


def _read_externals(repo: Path) -> dict[str, str | None]:
    """External skill name (a `kind: skill` entry's name or any `skills[]` name) -> its `bundle:`, None without one."""
    out: dict[str, str | None] = {}
    for entry in yaml.safe_load((repo / DEPENDENCIES_REL).read_text(encoding="utf-8")):
        if not isinstance(entry, dict):
            continue
        bundle = entry.get("bundle") if isinstance(entry.get("bundle"), str) else None
        names = (
            [entry["name"]]
            if entry.get("kind") == "skill" and isinstance(entry.get("name"), str)
            else []
        )
        names += (
            [s for s in entry.get("skills") or [] if isinstance(s, str)]
            if isinstance(entry.get("skills"), list)
            else []
        )
        for name in names:
            out.setdefault(name, bundle)
    return out


def _reach(repo: Path, rel: str) -> tuple[str, set[str], dict[str, list[str]]] | str:
    """(own bundle, reach set, skill -> bundles) of a workflow file; the exempt reason (a str) when reach is
    skipped: `bundles.yaml` invalid (`bundle_gates` reports it), or the owning skill in 0 or 2 bundles."""
    try:
        bundles = load(repo)["bundles"]
    except (ValueError, KeyError, TypeError, OSError):
        return "invalid: bundle_gates reports it"
    holders: dict[str, list[str]] = {}
    for b in bundles:
        for skill in b.get("skills", []):
            holders.setdefault(skill, []).append(b["name"])
    parts = rel.split("/")
    own = holders.get(parts[1], []) if len(parts) > 1 and parts[0] == "skills" else []
    if len(own) != 1:
        return (
            "owning skill in no bundle"
            if not own
            else f"owning skill in two bundles: {', '.join(own)}"
        )
    requires = next((b.get("requires", []) for b in bundles if b["name"] == own[0]), [])
    return own[0], {own[0], CORE_BUNDLE, *requires}, holders


Problems = Iterator[tuple[str, str]]  # (message, fix) of each problem of one phase


def _check_loads(
    repo: Path, phase: dict, sources: _Sources, reach_of: Callable[[], tuple | str]
) -> Problems:
    loads = phase.get("loads")
    for entry in loads if isinstance(loads, list) else []:
        if not isinstance(entry, str):
            continue
        externals = sources.get(DEPENDENCIES_REL, _read_externals)
        resolved = _loads_resolves(repo, entry, externals)
        if resolved is False:
            yield (
                f"loads '{entry}', which is no skills/ folder, no file under one and no external "
                f"of {DEPENDENCIES_REL}",
                "name an existing skill, a file under it or a dependencies.yaml skill",
            )
        if resolved is not True:
            continue
        reach = reach_of()
        if isinstance(reach, str):
            continue
        own, reachable, holders = reach
        bundle_of = externals or {}
        if entry in bundle_of:
            held = [bundle_of[entry]] if bundle_of[entry] else None
        else:
            held = holders.get(entry.partition("/")[0], [])
        if held is not None and not reachable.intersection(held):
            yield (
                f"loads '{entry}' ({', '.join(held) or 'no bundle'}), not required by {own}",
                "drop the load, or ask the owner to require the bundle",
            )


def _check_roles(repo: Path, phase: dict, sources: _Sources) -> Problems:
    opponent = phase.get("opponent")
    if not isinstance(opponent, dict):
        opponent = {}
    for kind, role in (
        ("proponent", phase.get("proponent")),
        ("opponent role", opponent.get("role")),
    ):
        if isinstance(role, str):
            roles = sources.get(ROLES_REL, _read_roles)
            if roles is not None and role not in roles:
                yield (
                    f"{kind} '{role}' is not a role of {ROLES_REL}",
                    f"use a key of `roles` in {ROLES_REL}",
                )
    wanted = opponent.get("none_yet")
    if isinstance(wanted, str):
        epics = sources.get(ROADMAP_REL, _read_epics)
        is_change = wanted != "archive" and (repo / CHANGES_REL / wanted).is_dir()
        if epics is not None and not is_change and wanted not in epics:
            yield (
                f"none_yet '{wanted}' is no change folder (not archive) and no epic of {ROADMAP_REL}",
                f"name the EPIC that will fill the opponent, in {CHANGES_REL} or {ROADMAP_REL}",
            )


def _check_next(phase: dict, own: set[str], by_workflow: dict[str, set[str]]) -> Problems:
    nxt = phase.get("next")
    for step in nxt if isinstance(nxt, list) else []:
        target = step.get("phase") if isinstance(step, dict) else None
        if isinstance(target, str) and not _next_resolves(target, own, by_workflow):
            yield (
                f"next.phase '{target}' is no phase of this file and no `<workflow>:<phase>` "
                "of a default file",
                "name a phase id of the file, or `<workflow>:<phase>`",
            )


def workflow_refs_resolve(repo: Path) -> CheckResult:
    """SK-4: every `loads`, `proponent`, `opponent.role`, `next.phase` and `none_yet` resolves, and every `loads`
    skill is in the workflow's reach set (D-5, INV-3)."""
    result = CheckResult()
    sources = _Sources(repo, result)
    workflows = list(_workflows(repo))
    ids = {
        rel: {p["id"] for _, p in _phases(data) if isinstance(p.get("id"), str)}
        for rel, data in workflows
    }
    by_workflow: dict[str, set[str]] = {}
    for rel, data in workflows:
        for key in (data.get("name"), Path(rel).name.removesuffix(".workflow.json")):
            if isinstance(key, str):
                by_workflow.setdefault(key, set()).update(ids[rel])
    for rel, data in workflows:
        reach_of = cache(partial(_reach, repo, rel))
        for label, phase in _phases(data):
            for message, fix in chain(
                _check_loads(repo, phase, sources, reach_of),
                _check_roles(repo, phase, sources),
                _check_next(phase, ids[rel], by_workflow),
            ):
                result.findings.append(Finding(rel, None, f"phase '{label}' {message}", fix))
        # exempt only a file with an entry the reach rule would have judged
        if reach_of.cache_info().currsize and isinstance(reach_of(), str):
            result.exempt.append(Exempt(rel, reach_of()))
    return result
