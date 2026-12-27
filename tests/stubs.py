"""Stub commands and the shell for the delivery-script tests, the same on POSIX and on Windows.

`install(bin_dir, name, source)` makes a Python source runnable as `name`. On POSIX that is a script with
a shebang. Windows starts only a real `.exe`, so there it is the launcher that pip uses for its console
scripts (it ships inside Python's own `ensurepip`), with the source in a zip behind it.

`env(bin_dir)` puts the stubs first on PATH, so no test reaches the real `gh`. `BASH` is Git Bash on
Windows: a bare `bash` starts System32's, which is WSL.
"""

import functools
import io
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from tests.config_resolver import environment

WINDOWS = os.name == "nt"


def _git_bash_dir() -> Path:
    """`usr/bin` of Git for Windows, found from `git` (in `cmd`, `bin` or `mingw64/bin` of the installation)."""
    git = shutil.which("git")
    for parent in Path(git).resolve().parents if git else ():
        if (parent / "usr" / "bin" / "bash.exe").is_file():
            return parent / "usr" / "bin"
    raise RuntimeError(
        "the shell-script tests need Git for Windows: no usr/bin/bash.exe beside git"
    )


UNIX_BIN = (
    [str(_git_bash_dir())] if WINDOWS else ["/usr/bin", "/bin"]
)  # sh and the tools a script calls
BASH = str(Path(UNIX_BIN[0]) / "bash.exe") if WINDOWS else "bash"
SH = str(Path(UNIX_BIN[0]) / "sh.exe") if WINDOWS else "sh"


@functools.cache
def _launcher() -> bytes:
    import ensurepip  # only on Windows: some Linux distributions leave it out

    wheel = next((Path(ensurepip.__file__).parent / "_bundled").glob("pip-*.whl"))
    with zipfile.ZipFile(wheel) as z:
        return z.read("pip/_vendor/distlib/t64.exe")


def install(bin_dir: Path, name: str, source: str) -> Path:
    """Write the Python `source` as the command `name` in `bin_dir`; it runs on this test's interpreter."""
    if not WINDOWS:
        path = bin_dir / name
        path.write_text(f"#!{sys.executable}\n{source}", encoding="utf-8")
        path.chmod(0o755)
        return path
    # The real tools print `\n` and UTF-8 on Windows too; Python's text mode would not.
    source = (
        "import sys\nfor s in (sys.stdout, sys.stderr): s.reconfigure(encoding='utf-8', newline='\\n')\n"
        + source
    )
    archive = io.BytesIO()
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("__main__.py", source)
    path = bin_dir / f"{name}.exe"
    path.write_bytes(_launcher() + f'#!"{sys.executable}"\n'.encode() + archive.getvalue())
    return path


def path_with(*dirs, inherit: bool = True) -> str:
    """A PATH of `dirs`, then on Windows Git's own tools, then the inherited PATH."""
    parts = [*map(str, dirs), *(UNIX_BIN if WINDOWS or not inherit else [])]
    return os.pathsep.join([*parts, environment()["PATH"]] if inherit else parts)


def system_path() -> str:
    """git and the system's own tools; on Windows a PATH that leaves the installed `gh` out."""
    if not WINDOWS:
        return "/usr/bin:/bin:/usr/local/bin"
    return path_with(Path(shutil.which("git")).parent, inherit=False)


def deny_writes(folder: Path) -> None:
    """Nothing can be created in `folder`; Windows ignores the POSIX mode of a folder, so an ACL entry there."""
    if WINDOWS:
        subprocess.run(
            ["icacls", str(folder), "/deny", "*S-1-1-0:(WD,AD)"], check=True, capture_output=True
        )
    else:
        folder.chmod(0o500)


def allow_writes(folder: Path) -> None:
    if WINDOWS:
        subprocess.run(
            ["icacls", str(folder), "/remove:d", "*S-1-1-0"], check=True, capture_output=True
        )
    else:
        folder.chmod(0o700)


def can_symlink_files() -> bool:
    with tempfile.TemporaryDirectory() as tmp:
        try:
            os.symlink("target", os.path.join(tmp, "link"))
        except OSError:
            return False
    return True


def link_folder(link: Path, target: Path) -> None:
    """A symlink to a folder; on Windows, where one needs a privilege, the junction any user can make."""
    if WINDOWS:
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(link), str(target)], check=True, capture_output=True
        )
    else:
        link.symlink_to(target)


def env(bin_dir: Path, **extra: str) -> dict[str, str]:
    """The test's environment with the stubs of `bin_dir` first on PATH."""
    return {**environment(), "PATH": path_with(bin_dir), **extra}


def bare_env(**extra: str) -> dict[str, str]:
    """Only `extra`, plus the variable no Windows process starts well without."""
    return {**({"SYSTEMROOT": os.environ["SYSTEMROOT"]} if WINDOWS else {}), **extra}
