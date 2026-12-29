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
from functools import partial
from pathlib import Path

import yaml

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
        unread = _Copy(folder, root / SKILLS_DIR).unread
        if not lint._skill_paths(root):
            nothing = Finding(str(skills_dir), None, "no skill found", "name the skills folder")
            return CheckResult([*unread, nothing])
        (root / PROBES_REL).parent.mkdir()
        for path, rel in ((facets, lint.FACETS_FILE), (probes, PROBES_REL)):
            if path is not None:
                shutil.copyfile(path, root / rel)
        if budget is not None:
            shutil.copyfile(budget, root / SKILL_BUDGET_FILE)
        result = _run(root, folder, _not_run(root))
        return CheckResult([*unread, *result.findings], result.exempt)


class _Copy:
    """A copy of the skills folder in which the checks see what they would see in place: a linked
    skill is a real folder, and a link inside a skill stays a link, so that one out of it shows."""

    def __init__(self, folder: Path, to: Path) -> None:
        self.unread: list[Finding] = []
        self._places: list[tuple[Path, Path]] = []  # (real folder, its copy)
        self._links: list[tuple[Path, Path]] = []  # (link inside a skill, its copy)
        if folder.is_dir():
            self._try(folder, lambda: self._folder(folder, to, (), False))
        for link, copy in self._links:
            self._try(link, partial(self._link, link, copy))

    def _try(self, source: Path, step: Callable[[], None]) -> None:
        try:
            step()
        except (OSError, RuntimeError) as exc:  # RuntimeError: a link to itself, before Python 3.13
            message = f"cannot be read: {exc}"
            self.unread.append(Finding(str(source), None, message, "repair or remove it"))

    def _folder(self, source: Path, to: Path, above: tuple[Path, ...], in_skill: bool) -> None:
        real = source.resolve()
        if any(folder.is_relative_to(real) for folder in above):
            raise OSError("it leads back to a folder that holds it")
        entries = sorted(source.iterdir())
        to.mkdir()
        self._places.append((real, to))
        in_skill = in_skill or (source / "SKILL.md").exists()
        for entry in entries:
            copy = to / entry.name
            if in_skill and entry.is_symlink():
                self._links.append((entry, copy))
            elif entry.is_dir():
                self._try(entry, partial(self._folder, entry, copy, (*above, real), in_skill))
            else:
                self._try(entry, partial(self._file, entry, copy))

    @staticmethod
    def _file(source: Path, to: Path) -> None:
        shutil.copyfile(source, to)

    def _link(self, link: Path, copy: Path) -> None:
        """Lead the copied link to the copy of its target, or to the target itself outside the folder."""
        real = link.resolve(strict=True)
        inside = (to / real.relative_to(at) for at, to in self._places if real.is_relative_to(at))
        copy.symlink_to(next(inside, real))


def _has_no_facets(path: Path) -> bool:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
    except (ValueError, yaml.YAMLError):
        return False  # `facets_declared` runs and reports the file
    return data is None or (isinstance(data, dict) and not data.get("facets"))


def _not_run(root: Path) -> dict[str, Exempt]:
    """Check name -> why it does not run: a check whose file was not given has nothing to compare with."""
    out: dict[str, Exempt] = {}
    if not (root / lint.FACETS_FILE).exists():
        reason = "facets_declared, skill_type_declared not run: no facets given"
        out = dict.fromkeys(
            ("facets_declared", "skill_type_declared"), Exempt(lint.FACETS_FILE, reason)
        )
    else:
        if _has_no_facets(root / lint.FACETS_FILE):
            reason = "facets_declared not run: no facets in the file"
            out["facets_declared"] = Exempt(lint.FACETS_FILE, reason)
        if not _vocabulary(root):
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
    """`broken_links`, with two lookups outside the copy: an address on GitHub names a file of
    skillery, and a link out of the skills folder leads to what is beside the real folder."""

    def place(path: Path) -> Path:
        if not path.is_relative_to(root / SKILLS_DIR):
            return path
        # Not resolved first: the copy is always called `skills`, the real folder may not be.
        rel = Path(os.path.normpath(path.relative_to(root / SKILLS_DIR)))
        return folder / rel if rel.parts[:1] == (os.pardir,) else path

    def broken(root: Path) -> list[str]:
        return [
            f"{file.relative_to(root)} -> {target}"
            for file, target in broken_targets(root, _SKILLERY, place)
        ]

    return _result(broken, root)
