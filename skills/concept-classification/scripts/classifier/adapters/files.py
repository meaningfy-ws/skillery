"""Write the files of a command: several together, or one new file."""

from collections.abc import Mapping
from errno import EISDIR
from pathlib import Path
from tempfile import TemporaryDirectory


def write_files(folder: Path, texts: Mapping[str, str]) -> None:
    """Write each text to the file of its name in the folder: all of them or, on a failure, none.

    They are first written in a new folder of their own, where no link can lead them elsewhere;
    moving a file into place replaces a link there and does not follow it.
    """
    for name in texts:
        refuse_folder(folder / name)  # the one move sure to fail
    with TemporaryDirectory(dir=folder, prefix=".classify-") as partial:
        for name, text in texts.items():
            (Path(partial) / name).write_text(text, encoding="utf-8")
        for name in texts:
            (Path(partial) / name).replace(folder / name)


def refuse_folder(target: Path) -> None:
    """Raise when a folder is in the place of a file; a link to one can be replaced or removed."""
    if target.is_dir() and not target.is_symlink():
        raise IsADirectoryError(EISDIR, "a folder is in the place of the file", str(target))


def create_file(path: Path, text: str) -> None:
    """Write a new file; anything in its place, a dangling link too, is a `FileExistsError`."""
    with path.open("x", encoding="utf-8") as file:
        file.write(text)
