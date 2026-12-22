import io
from pathlib import Path


def bad_open(path):
    # ruleid: mfy-io-in-domain
    return open(path)


def bad_io_open(path):
    # ruleid: mfy-io-in-domain
    return io.open(path)


def bad_read_text(path):
    # ruleid: mfy-io-in-domain
    return path.read_text()


def bad_write_text(path):
    # ruleid: mfy-io-in-domain
    path.write_text("x")


def bad_read_bytes(path):
    # ruleid: mfy-io-in-domain
    return path.read_bytes()


def bad_write_bytes(path):
    # ruleid: mfy-io-in-domain
    path.write_bytes(b"x")


def bad_unlink(path):
    # ruleid: mfy-io-in-domain
    path.unlink()


def bad_mkdir(path):
    # ruleid: mfy-io-in-domain
    path.mkdir()


def bad_iterdir(path):
    # ruleid: mfy-io-in-domain
    return list(path.iterdir())


def bad_glob(path):
    # ruleid: mfy-io-in-domain
    return list(path.glob("*.py"))


def bad_rglob(path):
    # ruleid: mfy-io-in-domain
    return list(path.rglob("*.py"))


def good_path_value():
    # ok: mfy-io-in-domain
    return Path("a") / "b"


def good_path_name(path):
    # ok: mfy-io-in-domain
    return path.name
