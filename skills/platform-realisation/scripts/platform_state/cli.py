"""`capture`, `drift`, `load` and `demo` on a target of `platform/platform.toml`, from the repository's root (D-3).

Exit codes: 0 done; 1 refused, the platform changed, or a load that did not all hold; 2 setup or
platform error; 3 (`drift`) the target is only behind `HEAD`.
"""

from __future__ import annotations

import sys
from pathlib import Path

if not __package__:  # run by its path
    # This folder must not be on the path: its `secrets.py` would hide the standard library's.
    sys.path[0] = str(Path(__file__).resolve().parents[1])
    __package__ = "platform_state"

import argparse
import importlib
import shlex
from collections.abc import Callable, Sequence

import tomllib

from . import services
from .adapters.appsmith import AppsmithTool
from .adapters.n8n import N8nTool
from .adapters.repository import Repository
from .demo import demo
from .models import Platform, PlatformError, Refused, Target
from .port import PlatformTool
from .secrets import Gate, Gitleaks

_CONFIG = "platform.toml"
_NOCODB = "nocodb"
_N8N = "n8n"
_APPSMITH = "appsmith"
_PLATFORMS = (_NOCODB, _N8N, _APPSMITH)


def build_tools(target: Target) -> services.Tools:
    """The adapters of the platforms the target names."""
    nocodb = _nocodb() if _NOCODB in target.platforms else None
    tools: dict[str, PlatformTool] = {}
    if nocodb:
        tools[_NOCODB] = nocodb
    # Both ask NocoDB for its ids only on a target that has it.
    if _N8N in target.platforms:
        tools[_N8N] = N8nTool(nocodb)
    if _APPSMITH in target.platforms:
        tools[_APPSMITH] = AppsmithTool(nocodb)
    return tools


def _nocodb() -> PlatformTool:
    try:
        module = importlib.import_module(".adapters.nocodb", __package__)
    except ImportError as error:
        raise PlatformError(f"the NocoDB adapter cannot be loaded: {error}") from None
    return module.NocodbTool()


def read_target(repo: Repository, name: str) -> Target:
    content = repo.read(_CONFIG)
    if content is None:
        raise PlatformError(f"platform/{_CONFIG} is missing; run from the repository's root")
    try:
        targets = [_target(table) for table in tomllib.loads(content.decode())["target"]]
    except (ValueError, KeyError, TypeError, AttributeError) as error:
        raise PlatformError(
            f"platform/{_CONFIG} is not readable: {type(error).__name__}: {error}"
        ) from None
    names = [target.name for target in targets]
    if len(set(names)) != len(names):
        raise PlatformError(f"platform/{_CONFIG} names a target twice")
    if name not in names:
        raise PlatformError(
            f"platform/{_CONFIG} has no target {name!r}; it has: {', '.join(names) or 'none'}"
        )
    return targets[names.index(name)]


def _target(table: dict) -> Target:
    fields = dict(table)
    name = fields.pop("name")
    kind = fields.pop("kind", "live")
    if not isinstance(name, str) or kind not in ("test", "live"):
        raise ValueError(f"a target needs a `name`, and `kind` is test or live, not {kind!r}")
    if unknown := sorted(set(fields) - set(_PLATFORMS)):
        raise ValueError(f"target {name!r}: unknown {', '.join(unknown)}")
    return Target(
        name, kind, {platform: _platform(settings) for platform, settings in fields.items()}
    )


def _platform(settings: dict) -> Platform:
    if wrong := sorted(key for key, value in settings.items() if not isinstance(value, str)):
        raise ValueError(f"not text: {', '.join(wrong)}")
    fields = dict(settings)
    cli = tuple(shlex.split(fields.pop("cli", "")))
    return Platform(cli=cli, **fields)


def _arguments(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(prog="platform_state", description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    capture = commands.add_parser("capture", help="write the target's state to platform/")
    drift = commands.add_parser("drift", help="compare the target with git; write nothing")
    load = commands.add_parser("load", help="apply platform/ to the target, then capture")
    rows = commands.add_parser("demo", help="insert platform/demo/ into a test target")
    for command in (capture, drift, load, rows):
        command.add_argument("--target", required=True)
    capture.add_argument("--allow-removal", action="append", default=[], metavar="PATH")
    load.add_argument("--yes-live", metavar="NAME", help="the person's yes for this live target")
    load.add_argument("--destroy", action="append", default=[], metavar="KIND/NAME")
    load.add_argument("--activate", action="append", default=[], metavar="WORKFLOW")
    return parser.parse_args(argv)


def _capture(
    args: argparse.Namespace, repo: Repository, tools: services.Tools, target: Target, gate: Gate
) -> int:
    report = services.capture(repo, tools, target, gate, allow_removal=set(args.allow_removal))
    _say(report.notes)
    _say(f"changed: {path}" for path in report.applied)
    _say(
        [
            f"captured {target.name}"
            if report.applied
            else f"captured {target.name}: nothing changed"
        ]
    )
    return 0


def _drift(
    args: argparse.Namespace, repo: Repository, tools: services.Tools, target: Target, gate: Gate
) -> int:
    found = services.drift(repo, tools, target)
    _say(found.notes)
    _say(f"differs: {path}" for path in found.paths)
    verdicts = {
        0: f"{target.name} equals HEAD",
        1: f"{target.name} has changes not yet in git; run capture",
        3: f"{target.name} is behind HEAD; run load",
    }
    _say([verdicts[found.code]])
    return found.code


def _load(
    args: argparse.Namespace, repo: Repository, tools: services.Tools, target: Target, gate: Gate
) -> int:
    loaded = services.load(
        repo,
        tools,
        target,
        gate,
        yes_live=args.yes_live,
        destroy=set(args.destroy),
        activate=set(args.activate),
    )
    _say(f"applied: {item}" for item in loaded.applied)
    _say(loaded.notes)
    _say(f"not kept: {path}" for path in loaded.not_kept)
    _say(f"left inactive: {name}" for name in loaded.deactivated)
    return 1 if loaded.not_kept or loaded.deactivated else 0


def _demo(
    args: argparse.Namespace, repo: Repository, tools: services.Tools, target: Target, gate: Gate
) -> int:
    report = demo(repo, tools, target)
    _say(report.notes)
    _say(report.applied or [f"no demo rows in platform/demo/ for {target.name}"])
    return 0


_COMMANDS = {"capture": _capture, "drift": _drift, "load": _load, "demo": _demo}


def _say(lines) -> None:
    for line in lines:
        print(line)


def main(
    argv: Sequence[str] | None = None,
    build: Callable[[Target], services.Tools] = build_tools,
    gate: Gate | None = None,
) -> int:
    args = _arguments(argv)
    try:
        repo = Repository(Path.cwd())
        target = read_target(repo, args.target)
        return _COMMANDS[args.command](args, repo, build(target), target, gate or Gate(Gitleaks()))
    except Refused as error:
        code, message = 1, str(error)
    except PlatformError as error:
        code, message = 2, str(error)
    except Exception as error:  # an uncaught one would exit 1, which reads as refused or as drift
        code, message = 2, f"unexpected {type(error).__name__}: {error}"
    print(" ".join(message.split()), file=sys.stderr)
    return code


if __name__ == "__main__":
    sys.exit(main())
