"""`lint_skills`: skillery's skill checks on one skills folder of any repository (#690).

Other repositories pin this function to a release: its arguments and its result are an interface
(docs/modules/ROOT/pages/development/callable-skill-lint.adoc).
"""

from __future__ import annotations

import os
import shutil
import tempfile
from collections.abc import Callable
from dataclasses import replace
from pathlib import Path
from urllib.parse import unquote

from tools.repo_lint import contract, lint
from tools.repo_lint.checks.links import broken_targets
from tools.repo_lint.checks.listing import description_caps
from tools.repo_lint.checks.probe_coverage import PROBES_REL, probe_coverage
from tools.repo_lint.checks.skill_types import _vocabulary, skill_type_declared
from tools.repo_lint.contract import CheckResult, Exempt, Finding
from tools.repo_lint.reading import SKILL_BUDGET_FILE, SKILLS_DIR

Check = Callable[[Path], CheckResult] | Callable[[Path], list[str]]

CHECKS: tuple[Check, ...] = (
    *lint.METHOD_CHECKS,
    lint.cross_skill_paths,
    lint.broken_links,
    description_caps,
    lint.facets_declared,
    skill_type_declared,
    probe_coverage,
)
_SKILLERY = Path(__file__).resolve().parents[2]


def lint_skills(
    skills_dir: Path,
    facets: Path | None = None,
    probes: Path | None = None,
    budget: Path | None = None,
) -> CheckResult:
    """Every check of `CHECKS` on the skills under `skills_dir`, which is only read. A message is
    `<check>: <message>`; `exempt` names each check that did not run and why."""
    folder = Path(os.path.abspath(skills_dir))
    given = {"facets": facets, "probes": probes, "budget": budget}
    gone = [
        Finding(str(path), None, f"the {argument} file does not exist", "correct the path")
        for argument, path in given.items()
        if path is not None and not Path(path).is_file()
    ]
    if gone:
        return CheckResult(gone)
    with tempfile.TemporaryDirectory() as tmp:
        # The checks read a repository, so the folder and its files are copied into the shape of one.
        root = Path(tmp).resolve()
        if folder.is_dir():
            shutil.copytree(folder, root / SKILLS_DIR, ignore_dangling_symlinks=True)
        if not lint._skill_paths(root):
            nothing = Finding(str(skills_dir), None, "no skill found", "name the skills folder")
            return CheckResult([nothing])
        (root / PROBES_REL).parent.mkdir()
        for path, rel in ((facets, lint.FACETS_FILE), (probes, PROBES_REL)):
            if path is not None:
                shutil.copyfile(path, root / rel)
        if budget is not None:
            shutil.copyfile(budget, root / SKILL_BUDGET_FILE)
        return _run(root, folder, _not_run(root))


def _not_run(root: Path) -> dict[str, Exempt]:
    """Check name -> why it does not run: a check whose file was not given has nothing to compare with."""
    out: dict[str, Exempt] = {}
    if not (root / lint.FACETS_FILE).exists():
        reason = "facets_declared, skill_type_declared not run: no facets given"
        out = dict.fromkeys(
            ("facets_declared", "skill_type_declared"), Exempt(lint.FACETS_FILE, reason)
        )
    elif not _vocabulary(root):
        reason = "skill_type_declared not run: no skill_facets.type"
        out["skill_type_declared"] = Exempt(lint.FACETS_FILE, reason)
    if not (root / PROBES_REL).exists():
        out["probe_coverage"] = Exempt(PROBES_REL, "probe_coverage not run: no probes given")
    return out


def _run(root: Path, folder: Path, not_run: dict[str, Exempt]) -> CheckResult:
    result = CheckResult()
    for check in CHECKS:
        name = check.__name__
        if name in not_run:
            continue
        one = _links(root, folder) if check is lint.broken_links else _result(check, root)
        result.findings += [replace(f, message=f"{name}: {f.message}") for f in one.findings]
        result.exempt += [replace(e, reason=f"{name}: {e.reason}") for e in one.exempt]
    result.exempt += dict.fromkeys(not_run.values())
    return result


def _result(check: Check, root: Path) -> CheckResult:
    try:
        found = check(root)
    except Exception as exc:  # noqa: BLE001 - a crash is a finding, the other checks still run
        return contract._crash(exc)
    if isinstance(found, CheckResult):
        return found
    return CheckResult([Finding("", None, message, None) for message in found])


def _links(root: Path, folder: Path) -> CheckResult:
    """`broken_links`, whose addresses on GitHub name files of skillery, not of the caller."""

    def broken(root: Path) -> list[str]:
        return [
            f"{file.relative_to(root)} -> {target}"
            for file, target in broken_targets(root, _SKILLERY)
            if not _exists_beside(root, folder, file, target)
        ]

    return _result(broken, root)


def _exists_beside(root: Path, folder: Path, file: Path, target: str) -> bool:
    """Whether `target` leads out of the skills folder to a file that exists there, which the copy
    cannot see. For a skill's own files `cross_skill_paths` reports it."""
    path = unquote(target.split("#")[0])
    place = os.path.relpath(file.parent / path, root / SKILLS_DIR)
    return bool(path) and place.startswith(os.pardir) and (folder / place).exists()
