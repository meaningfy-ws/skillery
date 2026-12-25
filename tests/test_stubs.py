"""The stub harness itself: a test that asks for `gh` gets the stub, from Python and from the shell."""

import subprocess
import sys

import stubs

CALL_GH = "import subprocess; print(subprocess.run(['gh', 'pr', 'a b', 'x=\"1\"'], capture_output=True, text=True).stdout, end='')"


def test_the_stub_gh_is_the_one_python_and_bash_start(tmp_path):
    stubs.install(tmp_path, "gh", "import sys\nprint('stub', sys.argv[1:])\n")
    expected = "stub ['pr', 'a b', 'x=\"1\"']"
    for env in (stubs.env(tmp_path), stubs.bare_env(PATH=str(tmp_path))):
        done = subprocess.run(
            [sys.executable, "-c", CALL_GH], env=env, capture_output=True, text=True
        )
        assert done.stdout.strip() == expected, done.stderr
    done = subprocess.run(
        [stubs.BASH, "-c", "gh pr 'a b' 'x=\"1\"'"], env=stubs.env(tmp_path), capture_output=True
    )
    assert done.stdout.decode() == expected + "\n", done.stderr


def test_the_shell_is_never_wsl(tmp_path):
    done = subprocess.run(
        [stubs.BASH, "-c", "uname -s; command -v grep"],
        env=stubs.env(tmp_path),
        capture_output=True,
        text=True,
    )
    system, grep = done.stdout.split()
    assert grep == "/usr/bin/grep" or not stubs.WINDOWS
    assert system.startswith(("MINGW", "MSYS")) if stubs.WINDOWS else system
