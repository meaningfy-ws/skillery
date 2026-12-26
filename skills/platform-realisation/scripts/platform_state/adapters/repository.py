"""The `platform/` folder of a repository and what git holds of it (D-2)."""

from __future__ import annotations

import shutil
import subprocess
import tempfile
from collections.abc import Mapping
from pathlib import Path

from ..models import PlatformError

FOLDER = "platform"
# What `capture` owns under `platform/`; everything else there belongs to the person.
CAPTURED = ("appsmith", "nocodb", "n8n", "connections.md")


class Repository:
    """Paths taken and returned are relative to `platform/`, with `/` separators."""

    def __init__(self, root: Path) -> None:
        self.root = Path(root)

    def head(self) -> str:
        """The commit `HEAD` names; empty before the first commit."""
        self._git("rev-parse", "--git-dir")
        return self._git("rev-parse", "--verify", "--quiet", "HEAD", may_fail=True).decode().strip()

    def uncommitted(self, paths: tuple[str, ...] = CAPTURED) -> list[str]:
        """The files under `paths` that git does not hold as they are now."""
        specs = [f"{FOLDER}/{path}" for path in paths]
        status = self._git(
            "status", "--porcelain", "-z", "--untracked-files=all", "--no-renames", "--", *specs
        )
        return [
            entry[3:].split(f"{FOLDER}/", 1)[-1] for entry in status.decode().split("\0") if entry
        ]

    def committed_files(self) -> dict[str, bytes]:
        """The captured files at `HEAD`."""
        if not self.head():
            return {}
        specs = [f"{FOLDER}/{path}" for path in CAPTURED]
        listed = (
            self._git("ls-tree", "-r", "-z", "--name-only", "HEAD", "--", *specs)
            .decode()
            .split("\0")
        )
        return {
            name.removeprefix(f"{FOLDER}/"): self._git("show", f"HEAD:./{name}")
            for name in listed
            if name
        }

    def working_files(self) -> dict[str, bytes]:
        """The captured files as they are on disk."""
        folder = self.root / FOLDER
        files: dict[str, bytes] = {}
        for entry in CAPTURED:
            top = folder / entry
            for path in [top] if top.is_file() else sorted(top.rglob("*")):
                if path.is_file():
                    files[path.relative_to(folder).as_posix()] = path.read_bytes()
        return files

    def demo_files(self) -> dict[str, bytes]:
        """The person's demo rows, by file name; `capture` never touches them."""
        return {
            path.name: path.read_bytes() for path in (self.root / FOLDER / "demo").glob("*.json")
        }

    def read(self, path: str) -> bytes | None:
        file = self.root / FOLDER / path
        return file.read_bytes() if file.is_file() else None

    def write(self, captured: Mapping[str, bytes] | None, others: Mapping[str, bytes]) -> None:
        """Replace the captured files (kept when `captured` is None) and write `others`, in one step.

        The new folder is built beside the old one and swapped in, so a failure leaves the old one.
        """
        folder = self.root / FOLDER
        with tempfile.TemporaryDirectory(prefix=".platform-", dir=self.root) as scratch:
            staged = Path(scratch) / "new"
            if folder.exists():
                shutil.copytree(folder, staged, symlinks=True)
            staged.mkdir(exist_ok=True)
            if captured is not None:
                for entry in CAPTURED:
                    path = staged / entry
                    if path.is_dir():
                        shutil.rmtree(path)
                    else:
                        path.unlink(missing_ok=True)
            for name, content in {**(captured or {}), **others}.items():
                (staged / name).parent.mkdir(parents=True, exist_ok=True)
                (staged / name).write_bytes(content)
            old = Path(scratch) / "old"
            try:
                if folder.exists():
                    folder.rename(old)
                staged.rename(folder)
            except BaseException:  # an interrupt too: leaving `scratch` would delete the old folder
                if old.exists() and not folder.exists():
                    old.rename(folder)
                raise

    def _git(self, *args: str, may_fail: bool = False) -> bytes:
        try:
            done = subprocess.run(
                ["git", "-C", str(self.root), *args], capture_output=True, check=False
            )
        except FileNotFoundError:
            raise PlatformError("git is not installed") from None
        if done.returncode and not may_fail:
            raise PlatformError(
                f"git {args[0]} failed in {self.root}: {done.stderr.decode().strip()}"
            )
        return done.stdout
