"""The present behaviour of `lead-automation.py` in the lines its cleaning changes (D-3).

Written on the unedited script, for the mutants of those lines that the two existing test files leave
alive (the Windows branch of the precheck's fallback), and by reading for the shell text the script
prints and for what `main` asks of the cron form. The script is loaded by path and called in this
process; it starts no command, and no test starts one.
"""

import importlib.util
import shlex
from pathlib import Path

import pytest
import stubs

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "skills/epic-delivery/scripts/lead-automation.py"

_spec = importlib.util.spec_from_file_location("lead_automation_present_script", SCRIPT)
script = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(script)

ROOT_DIR = "C:/work" if stubs.WINDOWS else "/work"  # an absolute path of the platform
CHECKOUT = f"{ROOT_DIR}/skillery"
PLUGINS = f"{ROOT_DIR}/plugins"
SAVED = f"{ROOT_DIR}/50%/lead.sh"
HARNESS = "my-harness --run"
BASE = ["--repo-path", CHECKOUT]
CACHE = '"$HOME"/.claude/plugins/cache/meaningfy-skillery'
PYTHON3 = "p=python3"
# The text between `sh -c '` and its closing quote; `{fallback}` is what the platform decides.
INNER = (
    "b=$(ls -d {folder}/meaningfy-building/*/ 2>/dev/null | sort -V | tail -n 1); "
    "c=$(ls -d {folder}/meaningfy-core/*/ 2>/dev/null | sort -V | tail -n 1); "
    '[ -n "$b" ] && [ -n "$c" ] || exit 1; '
    'p={repo}/.venv/bin/python; [ -x "$p" ] || {fallback}; '
    'exec "$p" -I "${{b}}skills/epic-delivery/scripts/lead-precheck.py" --repo {repo} '
    '--claim-script "${{c}}skills/meaningfy-git-workflow/scripts/worktree_claim.py" '
    "--max-per-day 3 --max-live 2"
)
WINDOWS_FALLBACK = (
    '{{ p={repo}/.venv/Scripts/python.exe; [ -x "$p" ] || p=python3; '
    '"$p" -c "" >/dev/null 2>&1 || p=python; }}'
)
CRON_SCRIPT = (
    "#!/bin/sh\n"
    f"# Save as {SAVED}, then add this line with crontab -e:\n"
    f"# 0 * * * * /bin/sh {ROOT_DIR}/50\\%/lead.sh >>{ROOT_DIR}/50\\%/lead.sh.log 2>&1\n"
    "PATH='/opt/my tools/bin:/usr/bin'; export PATH\n"
    f"cd {CHECKOUT} || exit 2\n"
    f"sh -c '{INNER.format(folder=PLUGINS, repo=CHECKOUT, fallback=PYTHON3)}' || exit $?\n"
    f"{HARNESS} 'Act as the roadmap lead for meaningfy-ws/skillery (checkout {CHECKOUT}): "
    "follow skills/epic-delivery/references/roadmap-lead.md; unattended run.'\n"
)


def precheck_on(monkeypatch, os_name: str, repo: str) -> str:
    """The precheck as the script writes it where `os.name` is `os_name`."""
    with monkeypatch.context() as patch:
        patch.setattr(script.os, "name", os_name)
        return script.precheck(repo, 3, 2)


def run_main(monkeypatch, capsys, *args: str) -> tuple[int, str, str]:
    """Exit code, stdout and stderr of `main`, with a fixed `PATH` and no Windows branch."""
    with monkeypatch.context() as patch:
        patch.setattr(script.os, "name", "posix")
        patch.setenv("PATH", "/opt/my tools/bin:/usr/bin")
        try:
            code = script.main(list(args))
        except SystemExit as stop:
            code = stop.code
    out = capsys.readouterr()
    return code, out.out, out.err


def cron(**given: str) -> list[str]:
    """The arguments of the cron form, with the cron flags named, in the order given."""
    flags = [part for name, value in given.items() for part in (f"--{name}", value)]
    return [*BASE, "--form", "cron", *flags]


@pytest.mark.parametrize("repo", ["/work/skillery", "/work/my repo"])
def test_on_windows_the_fallback_is_a_braced_group_that_looks_in_scripts(monkeypatch, repo):
    quoted = shlex.quote(repo)
    inner = INNER.format(folder=CACHE, repo=quoted, fallback=WINDOWS_FALLBACK.format(repo=quoted))
    assert precheck_on(monkeypatch, "nt", repo) == f"sh -c {shlex.quote(inner)}"


def test_on_windows_the_whole_precheck_text_of_a_plain_path(monkeypatch):
    assert precheck_on(monkeypatch, "nt", "/work/skillery") == (
        "sh -c '"
        'b=$(ls -d "$HOME"/.claude/plugins/cache/meaningfy-skillery/meaningfy-building/*/'
        " 2>/dev/null | sort -V | tail -n 1); "
        'c=$(ls -d "$HOME"/.claude/plugins/cache/meaningfy-skillery/meaningfy-core/*/'
        " 2>/dev/null | sort -V | tail -n 1); "
        '[ -n "$b" ] && [ -n "$c" ] || exit 1; '
        'p=/work/skillery/.venv/bin/python; [ -x "$p" ] || '
        '{ p=/work/skillery/.venv/Scripts/python.exe; [ -x "$p" ] || p=python3; '
        '"$p" -c "" >/dev/null 2>&1 || p=python; }; '
        'exec "$p" -I "${b}skills/epic-delivery/scripts/lead-precheck.py" --repo /work/skillery '
        '--claim-script "${c}skills/meaningfy-git-workflow/scripts/worktree_claim.py" '
        "--max-per-day 3 --max-live 2'"
    )


@pytest.mark.parametrize("os_name", ["posix", "java", "NT", ""])
def test_anywhere_else_the_fallback_is_python3(monkeypatch, os_name):
    inner = INNER.format(folder=CACHE, repo="/work/skillery", fallback=PYTHON3)
    assert precheck_on(monkeypatch, os_name, "/work/skillery") == f"sh -c '{inner}'"


@pytest.mark.skipif(stubs.WINDOWS, reason="the cron form is for Linux and macOS")
def test_the_cron_form_prints_this_script_and_exits_0(monkeypatch, capsys):
    args = cron(**{"harness-cmd": HARNESS, "scripts-dir": PLUGINS, "save-as": SAVED})
    assert run_main(monkeypatch, capsys, *args) == (0, CRON_SCRIPT, "")


def test_the_orca_form_prints_the_two_commands_and_reads_no_cron_flag(monkeypatch, capsys):
    code, plain, err = run_main(monkeypatch, capsys, *BASE)
    assert (code, err) == (0, "")
    assert plain.count("orca automations create \\\n") == 2
    assert "#!/bin/sh" not in plain
    relative = ["--harness-cmd", "", "--scripts-dir", "plugins", "--save-as", "lead.sh"]
    for form in ([], ["--form", "orca"]):
        assert run_main(monkeypatch, capsys, *BASE, *form, *relative) == (0, plain, "")


@pytest.mark.parametrize(
    ("given", "missing"),
    [
        ({}, "--harness-cmd"),
        ({"scripts-dir": "plugins", "save-as": "lead.sh"}, "--harness-cmd"),
        ({"harness-cmd": "", "scripts-dir": PLUGINS, "save-as": SAVED}, "--harness-cmd"),
        ({"harness-cmd": HARNESS}, "--scripts-dir"),
        ({"harness-cmd": HARNESS, "save-as": "lead.sh"}, "--scripts-dir"),
        ({"harness-cmd": HARNESS, "scripts-dir": "", "save-as": SAVED}, "--scripts-dir"),
        ({"harness-cmd": HARNESS, "scripts-dir": PLUGINS}, "--save-as"),
        ({"harness-cmd": HARNESS, "scripts-dir": PLUGINS, "save-as": ""}, "--save-as"),
    ],
)
def test_the_cron_form_names_the_first_missing_flag_and_exits_2(
    monkeypatch, capsys, given, missing
):
    """The flags are read in the order harness command, scripts folder, saved path."""
    assert run_main(monkeypatch, capsys, *cron(**given)) == (
        2,
        "",
        f"lead-automation: --form cron needs {missing}\n",
    )


@pytest.mark.parametrize(
    ("given", "relative"),
    [
        ({"harness-cmd": HARNESS, "scripts-dir": "plugins", "save-as": SAVED}, "--scripts-dir"),
        ({"harness-cmd": HARNESS, "scripts-dir": "plugins"}, "--scripts-dir"),
        ({"harness-cmd": HARNESS, "scripts-dir": "plugins", "save-as": "lead.sh"}, "--scripts-dir"),
        ({"harness-cmd": HARNESS, "scripts-dir": PLUGINS, "save-as": "lead.sh"}, "--save-as"),
    ],
)
def test_the_cron_form_names_the_first_relative_path_and_exits_2(
    monkeypatch, capsys, given, relative
):
    """A relative scripts folder is refused before the saved path is looked at."""
    assert run_main(monkeypatch, capsys, *cron(**given)) == (
        2,
        "",
        f"lead-automation: {relative} must be an absolute path\n",
    )


@pytest.mark.skipif(stubs.WINDOWS, reason="the cron form is for Linux and macOS")
@pytest.mark.parametrize("harness", ["relative/harness", "MODE=quiet my-harness --run", " "])
def test_the_harness_command_is_shell_text_and_need_not_be_a_path(monkeypatch, capsys, harness):
    args = cron(**{"harness-cmd": harness, "scripts-dir": PLUGINS, "save-as": SAVED})
    code, out, err = run_main(monkeypatch, capsys, *args)
    assert (code, err) == (0, "")
    assert out == CRON_SCRIPT.replace(f"\n{HARNESS} '", f"\n{harness} '")
