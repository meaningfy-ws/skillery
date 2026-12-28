"""`lead-automation.py` under attack, after `own-code-shipped-scripts` stage 12 cleaned it (the tester).

The stage gave three compared strings a name (`nt`, `cron`, `--harness-cmd`) and claims that nothing
the script prints has changed (INV-1 to INV-3). The script writes shell text that cron or Orca runs
unattended, from its command line and the `PATH` of the environment, so every value it is given is
taken as hostile here. The tester ran the base's script (f56896ee) and the head's side by side on
generated inputs; the base is not in the tree, so these tests assert the head alone: what comes back
when a shell, or `shlex`, reads the printed text.

A test named `..._present_behaviour` pins a weakness the base has too: it is no approval, it shows
that the stage did not change it.

Nothing is installed: no printed `orca automations create` line is run (`sh -n` only parses), and a
printed cron script is run only with `:` as its harness, in folders made under `tmp_path`.
"""

import argparse
import ast
import contextlib
import importlib.util
import io
import json
import shlex
import subprocess
import sys
import types
from pathlib import Path

import pytest
import stubs
from hypothesis import given, settings
from hypothesis import strategies as st

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "skills/epic-delivery/scripts/lead-automation.py"

_spec = importlib.util.spec_from_file_location("lead_automation_stage12_script", SCRIPT)
script = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(script)

posix_only = pytest.mark.skipif(stubs.WINDOWS, reason="a POSIX shell and POSIX absolute paths")
CLAIM = "${c}skills/meaningfy-git-workflow/scripts/worktree_claim.py"
CACHE = "$HOME/.claude/plugins/cache/meaningfy-skillery"  # as a shell word, its quotes read
SYSTEM_PATH = "/usr/bin:/bin"
PRECHECK = "skills/epic-delivery/scripts/lead-precheck.py"
SAVE_LINE = ", then add this line with crontab -e:"
HOSTILE = "'\"\\$`;|&<>(){}[]*?~#!% \t\n\r=-:,@^"
texts = st.text(
    alphabet=st.sampled_from(HOSTILE) | st.characters(codec="utf-8", exclude_characters="\0"),
    max_size=12,
)
absolute = texts.map(lambda text: "/" + text)
one_line = absolute.map(lambda text: text.replace("\n", " "))
os_names = st.sampled_from(["nt", "posix", "NT", "Nt", "nt ", " nt", "nt\n", "n", "t", ""]) | texts


def run_main(argv, os_name="posix", path=SYSTEM_PATH):
    """Exit code, stdout and stderr of `main` where `os.name` and `PATH` are the given ones."""
    real, out, err = script.os, io.StringIO(), io.StringIO()
    script.os = types.SimpleNamespace(name=os_name, environ={} if path is None else {"PATH": path})
    try:
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = script.main(list(argv))
    except SystemExit as stop:
        code = stop.code
    finally:
        script.os = real
    return code, out.getvalue(), err.getvalue()


def parses(text: str) -> bool:
    """A POSIX shell reads `text` whole as commands; it runs none of them."""
    return (
        subprocess.run([stubs.SH, "-n"], input=text.encode(), capture_output=True).returncode == 0
    )


def orca_commands(out: str) -> list[dict[str, str]]:
    """The two printed commands as flag and value, read as a shell reads words."""
    words = shlex.split(out)
    assert len(words) == 60
    commands = []
    for block in (words[:30], words[30:]):
        assert block[:3] == ["orca", "automations", "create"]
        assert block[3::3] == ["\n"] * 9  # the backslash that joins the next line
        commands.append(dict(zip(block[4::3], block[5::3], strict=True)))
    return commands


def inner_of(precheck: str) -> list[str]:
    """The words of the text that `sh -c` is given."""
    sh, flag, inner = shlex.split(precheck)
    assert (sh, flag) == ("sh", "-c")
    return shlex.split(inner)


def assert_precheck_words(words, folder, repo, caps, roadmap_cmd):
    """Each value is one word again, where the precheck expects it."""
    assert words[2] == f"{folder}/meaningfy-building/*/"
    assert words.count(f"p={repo}/.venv/bin/python;") == 1
    at = words.index("--repo")
    tail = ["--roadmap-cmd", roadmap_cmd] if roadmap_cmd else []
    assert words[at - 1 :] == [
        "${b}" + PRECHECK,
        "--repo",
        repo,
        "--claim-script",
        CLAIM,
        "--max-per-day",
        str(caps[0]),
        "--max-live",
        str(caps[1]),
        *tail,
    ]


# --- INV-1: the Windows fallback is written exactly where `os.name` is `nt` ------------------------


@given(os_name=os_names, repo=absolute)
@settings(max_examples=300, deadline=None)
def test_inv_1_the_windows_fallback_is_written_exactly_for_nt(os_name, repo):
    real = script.os
    script.os = types.SimpleNamespace(name=os_name, environ={})
    try:
        text = script.precheck(repo, 3, 2)
    finally:
        script.os = real
    sh, flag, inner = shlex.split(text)
    assert (sh, flag) == ("sh", "-c")
    quoted = shlex.quote(repo)
    venv = f'p={quoted}/.venv/bin/python; [ -x "$p" ] || '
    windows = (
        f'{{ p={quoted}/.venv/Scripts/python.exe; [ -x "$p" ] || p=python3; '
        '"$p" -c "" >/dev/null 2>&1 || p=python; }'
    )
    fallback = windows if os_name == "nt" else "p=python3"
    assert inner.count(f'{venv}{fallback}; exec "$p" -I ') == 1
    assert inner.count("p=python3") == 1
    assert (windows in inner) == (os_name == "nt")
    assert_precheck_words(shlex.split(inner), CACHE, repo, (3, 2), None)


# --- INV-1: the cron form is taken exactly for `cron`, and asks its three flags in order ----------

FORMS = st.sampled_from(["cron", "orca", "Cron", "CRON", "cron ", " cron", "cro", "c", "o", ""])


@posix_only
@given(form=FORMS | texts, os_name=os_names)
@settings(max_examples=300, deadline=None)
def test_inv_1_the_cron_form_is_taken_exactly_for_the_value_cron(form, os_name):
    argv = ["--repo-path=/work", "--harness-cmd=:", "--scripts-dir=/given", "--save-as=/given.sh"]
    code, out, err = run_main([*argv, f"--form={form}"], os_name)
    if form == "cron":
        assert (code, err) == (0, "")
        assert out.startswith("#!/bin/sh\n# Save as /given.sh, then add")
        assert out.endswith("unattended run.'\n")
        assert "orca" not in out
    elif form == "orca":
        assert (code, err) == (0, "")
        assert out.count("orca automations create \\\n") == 2
        assert "#!/bin/sh" not in out
        assert "/given" not in out
    else:
        assert (code, out) == (2, "")
        assert err.startswith("lead-automation: argument --form: invalid choice: ")
    if code == 0:
        assert ("Scripts/python.exe" in out) == (os_name == "nt")


def refusal(harness, scripts, saved):
    """What the usage text promises: the three are needed, in this order, and the two paths absolute."""
    for flag, value in (
        ("--harness-cmd", harness),
        ("--scripts-dir", scripts),
        ("--save-as", saved),
    ):
        if not value:
            return f"lead-automation: --form cron needs {flag}\n"
        if flag != "--harness-cmd" and not value.startswith("/"):
            return f"lead-automation: {flag} must be an absolute path\n"
    return None


FLAG_NAMES = ["--harness-cmd", "--scripts-dir", "--save-as", "--form", "cron", "relative/x", "./x"]
cron_values = st.none() | st.sampled_from(["", "/abs", *FLAG_NAMES]) | texts | one_line


@posix_only
@given(harness=cron_values, scripts=cron_values, saved=cron_values, late=st.booleans())
@settings(max_examples=400, deadline=None)
def test_inv_1_only_the_harness_command_may_be_relative_whatever_it_looks_like(
    harness, scripts, saved, late
):
    """A value that reads as a flag's name, given with `=`, is a value: the flag's name decides."""
    given_flags = [
        f"{flag}={value}"
        for flag, value in (
            ("--harness-cmd", harness),
            ("--scripts-dir", scripts),
            ("--save-as", saved),
        )
        if value is not None
    ]
    form = ["--form", "cron"]
    argv = ["--repo-path", "/work", *(given_flags + form if late else form + given_flags)]
    code, out, err = run_main(argv)
    refused = refusal(harness, scripts, saved)
    if refused:
        assert (code, out, err) == (2, "", refused)
    else:
        assert (code, err) == (0, "")
        assert out.startswith("#!/bin/sh\n")
    assert run_main(["--repo-path", "/work", *given_flags])[0] == 0  # the default form asks none


# --- security: every value is one shell word again, in both forms ---------------------------------


@posix_only
@given(
    repo=absolute,
    names=st.tuples(texts, texts, texts | st.sampled_from(["a/b", "a/b/c", "a/", "/b", "//"])),
    roadmap_cmd=st.none() | texts,
    caps=st.tuples(st.integers(1, 10**30), st.integers(1, 99)),
    path=st.none() | texts,
)
@settings(max_examples=150, deadline=None)
def test_the_orca_form_gives_each_hostile_value_back_as_one_word(
    repo, names, roadmap_cmd, caps, path
):
    bot, model, github = names
    argv = [f"--repo-path={repo}", f"--bot={bot}", f"--model={model}", f"--github={github}"]
    argv += [f"--max-per-day={caps[0]}", f"--max-live={caps[1]}"]
    argv += [] if roadmap_cmd is None else [f"--roadmap-cmd={roadmap_cmd}"]
    code, out, err = run_main(argv, path=path)
    assert (code, err) == (0, "")
    assert parses(out)
    merged, tick = orca_commands(out)
    prompt = (
        f"Act as the roadmap lead for {github} (checkout {repo}): "
        "follow skills/epic-delivery/references/roadmap-lead.md; unattended run."
    )
    stem = f"Roadmap lead {github.rsplit('/', 1)[-1]}"
    shared = {
        "--bot": bot,
        "--agent": "claude",
        "--model": model,
        "--runs-in": "new",
        "--results-to": "chat",
        "--precheck": merged["--precheck"],
        "--prompt": prompt,
    }
    assert merged == {**shared, "--name": f"{stem}: merge", "--on": f"github.pr_merged in={github}"}
    assert tick == {**shared, "--name": f"{stem}: tick", "--trigger": "hourly"}
    assert list(merged)[-2:] == ["--precheck", "--prompt"]
    assert_precheck_words(inner_of(merged["--precheck"]), CACHE, repo, caps, roadmap_cmd)


@posix_only
@given(
    folders=st.tuples(absolute, absolute, one_line),
    github=texts,
    roadmap_cmd=st.none() | texts,
    path=st.none() | texts,
    harness=st.sampled_from([":", "true", "MODE=quiet my-harness --run", "a/b 'c d'"]),
)
@settings(max_examples=150, deadline=None)
def test_the_cron_form_gives_each_hostile_value_back_as_one_word(
    folders, github, roadmap_cmd, path, harness
):
    """The saved path holds no line break here: that one is the finding pinned further down."""
    repo, scripts, saved = folders
    argv = [f"--repo-path={repo}", f"--github={github}", "--form=cron", f"--harness-cmd={harness}"]
    argv += [f"--scripts-dir={scripts}", f"--save-as={saved}"]
    argv += [] if roadmap_cmd is None else [f"--roadmap-cmd={roadmap_cmd}"]
    code, out, err = run_main(argv, path=path)
    assert (code, err) == (0, "")
    assert parses(out)
    shebang, save, cron, rest = out.split("\n", 3)
    assert (shebang, save) == ("#!/bin/sh", f"# Save as {saved}{SAVE_LINE}")
    assert cron.startswith("# 0 * * * * ")
    command = cron.removeprefix("# 0 * * * * ")
    assert "%" not in command.replace("\\%", "")  # cron reads a bare `%` as a line break
    assert shlex.split(command.replace("\\%", "%")) == ["/bin/sh", saved, f">>{saved}.log", "2>&1"]
    words = shlex.split(rest)
    prompt = (
        f"Act as the roadmap lead for {github} (checkout {repo}): "
        "follow skills/epic-delivery/references/roadmap-lead.md; unattended run."
    )
    assert words[:10] == [f"PATH={path or ''};", "export", "PATH", "cd", repo, "||"] + [
        "exit",
        "2",
        "sh",
        "-c",
    ]
    assert words[11:] == ["||", "exit", "$?", *shlex.split(harness), prompt]
    assert_precheck_words(shlex.split(words[10]), scripts, repo, (3, 2), roadmap_cmd)
    assert rest.endswith(f"\n{harness} {shlex.quote(prompt)}\n")


# --- security: the printed text, run by a real shell in folders with hostile names ----------------

ATTACK = "x'; touch pwned; '$(touch pwned)`touch pwned`\" > pwned; \n touch pwned #"
NAMES = [
    "plain",
    "two words",
    "q'u\"o\\te",
    "$(touch pwned)`touch pwned`${IFS}",
    "; touch pwned; #",
    "| tee pwned && touch pwned > pwned",
    "line\nbreak",
    "50%\\%",
    "*",
    "[z]*",
    "~",
    "-rf",
    "{repo}{0}{cache}{",
    "MODE=x cmd",
    "\u00e9\u65e5\u672c",
]
RECORD = (
    "import json, os, sys\n"
    "from pathlib import Path\n"
    "seen = {'cwd': os.getcwd(), 'argv': sys.argv[1:], 'path': os.environ['PATH'],"
    " 'via': os.environ.get('VIA')}\n"
    "Path(__file__).with_name('ran.json').write_text(json.dumps(seen))\n"
)


def plugins(folder: Path, body: str) -> Path:
    """The two plugins under `folder`, version 1; returns the precheck, which holds `body`."""
    precheck = folder / "meaningfy-building/1" / PRECHECK
    claim = folder / "meaningfy-core/1/skills/meaningfy-git-workflow/scripts/worktree_claim.py"
    for path, text in ((precheck, body), (claim, "")):
        path.parent.mkdir(parents=True)
        path.write_text(text)
    return precheck


def python3(bin_dir: Path) -> None:
    """A `python3` that only `bin_dir` holds; it marks the process it starts."""
    bin_dir.mkdir(parents=True)
    launcher = bin_dir / "python3"
    launcher.write_text(f'#!/bin/sh\nVIA=launcher exec {shlex.quote(sys.executable)} "$@"\n')
    launcher.chmod(0o755)


@pytest.fixture(params=NAMES)
def field(request, tmp_path):
    """Folders with one hostile name, a `python3` only that name's `bin` holds, and a decoy beside."""
    name = request.param
    root = tmp_path / "root"
    hostile = root / name
    # A line break in the plugins' folder or the saved path is a finding, pinned further down.
    plain = root / "plain" if "\n" in name else hostile
    repo, bin_dir = hostile / "repo", hostile / "bin"
    for folder in (repo, plain, tmp_path / "cwd"):
        folder.mkdir(parents=True, exist_ok=True)
    python3(bin_dir)
    decoy = "from pathlib import Path\nPath(__file__).with_name('decoy-ran').write_text('')\n"
    return types.SimpleNamespace(
        tmp=tmp_path,
        root=root,
        hostile=hostile,
        repo=repo,
        home=plain / "home",
        scripts=plain / "plugins",
        saved=plain / "lead.sh",
        path=f"{bin_dir}:{SYSTEM_PATH}",
        decoys=[
            plugins(root / "zz/plugins", decoy),
            plugins(root / "zz/home/.claude/plugins/cache/meaningfy-skillery", decoy),
        ],
    )


def render(field, *args: str) -> str:
    """The script as a child process, with the hostile `PATH` in its environment."""
    done = subprocess.run(
        [sys.executable, str(SCRIPT), "--repo-path", str(field.repo), "--github", ATTACK, *args],
        capture_output=True,
        text=True,
        env=stubs.bare_env(PATH=field.path),
        cwd=field.tmp / "cwd",
        timeout=60,
    )
    assert (done.returncode, done.stderr) == (0, "")
    return done.stdout


def assert_only_the_precheck_ran(field, precheck: Path, seen_path: str) -> None:
    ran = json.loads(precheck.with_name("ran.json").read_text(encoding="utf-8"))
    assert ran == {
        "cwd": ran["cwd"],
        "argv": [
            "--repo",
            str(field.repo),
            "--claim-script",
            str(precheck.parents[5] / "meaningfy-core/1" / CLAIM.removeprefix("${c}")),
            "--max-per-day",
            "3",
            "--max-live",
            "2",
            "--roadmap-cmd",
            ATTACK,
        ],
        "path": seen_path,
        "via": "launcher",
    }
    for decoy in field.decoys:
        assert not decoy.with_name("decoy-ran").exists()
    everything = [path.name for path in field.tmp.rglob("*")]
    assert "pwned" not in everything
    assert sorted(path.name for path in (field.tmp / "cwd").iterdir()) == []
    assert sorted(path.name for path in field.repo.iterdir()) == []


@posix_only
def test_the_cron_script_run_as_cron_runs_it_starts_the_precheck_and_nothing_else(field):
    """Hostile folder names, `PATH`, `--github` and `--roadmap-cmd`; the harness is `:`."""
    precheck = plugins(field.scripts, RECORD)
    printed = render(
        field,
        "--form=cron",
        "--harness-cmd=:",
        f"--scripts-dir={field.scripts}",
        f"--save-as={field.saved}",
        f"--roadmap-cmd={ATTACK}",
    )
    field.saved.write_text(printed, encoding="utf-8")
    line = printed.split("\n")[2]
    assert line.startswith("# 0 * * * * /bin/sh ")
    done = subprocess.run(
        [stubs.SH, "-c", line.removeprefix("# 0 * * * * ").replace("\\%", "%")],
        env=stubs.bare_env(HOME="/nonexistent", PATH=SYSTEM_PATH),
        cwd=field.tmp / "cwd",
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")
    assert Path(f"{field.saved}.log").read_text() == ""  # no word was left over for the shell
    assert_only_the_precheck_ran(field, precheck, field.path)
    ran = json.loads(precheck.with_name("ran.json").read_text(encoding="utf-8"))
    assert ran["cwd"] == str(field.repo)


@posix_only
def test_the_orca_precheck_run_by_a_shell_starts_the_precheck_and_nothing_else(field):
    """Only the `--precheck` value is run, as shell text; no `orca` command is."""
    precheck = plugins(field.home / ".claude/plugins/cache/meaningfy-skillery", RECORD)
    merged, tick = orca_commands(render(field, f"--roadmap-cmd={ATTACK}"))
    assert merged["--precheck"] == tick["--precheck"]
    done = subprocess.run(
        [stubs.SH, "-c", merged["--precheck"]],
        env=stubs.bare_env(HOME=str(field.home), PATH=field.path),
        cwd=field.tmp / "cwd",
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")
    assert_only_the_precheck_ran(field, precheck, field.path)


# --- security: findings, the same at the base -------------------------------------------------------


@posix_only
def test_a_line_break_in_the_saved_path_leaves_the_comment_present_behaviour():
    """Finding, the same at the base: `# Save as <path>` and the cron line hold the path as given,

    so what follows a line break in `--save-as` is a command of the printed script.
    """
    argv = ["--repo-path=/work", "--form=cron", "--harness-cmd=:", "--scripts-dir=/plugins"]
    code, out, err = run_main([*argv, "--save-as=/tmp/lead.sh\ntouch pwned #"])
    assert (code, err) == (0, "")
    assert out.split("\n")[:7] == [
        "#!/bin/sh",
        "# Save as /tmp/lead.sh",
        f"touch pwned #{SAVE_LINE}",
        "# 0 * * * * /bin/sh '/tmp/lead.sh",
        "touch pwned #' >>'/tmp/lead.sh",
        "touch pwned #.log' 2>&1",
        f"PATH={SYSTEM_PATH}; export PATH",
    ]
    assert parses(out)


@posix_only
def test_a_line_break_in_the_plugins_folder_stops_the_precheck_present_behaviour(tmp_path):
    """Finding, the same at the base: `sort -V | tail -n 1` keeps one half of the folder's two lines,

    so the precheck is not found and the script ends with 2 before the harness: it fails closed.
    """
    repo, scripts = tmp_path / "repo", tmp_path / "line\nbreak" / "plugins"
    repo.mkdir()
    python3(tmp_path / "bin")
    precheck = plugins(scripts, RECORD)
    argv = [f"--repo-path={repo}", "--form=cron", "--harness-cmd=:", f"--scripts-dir={scripts}"]
    code, out, err = run_main([*argv, "--save-as=/lead.sh"], path=f"{tmp_path}/bin:{SYSTEM_PATH}")
    assert (code, err) == (0, "")
    done = subprocess.run(
        [stubs.SH, "-c", out],
        env=stubs.bare_env(HOME="/nonexistent", PATH=SYSTEM_PATH),
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert (done.returncode, done.stdout) == (2, "")
    assert "skills/epic-delivery/scripts/lead-precheck.py': [Errno 2]" in done.stderr
    assert str(precheck) not in done.stderr
    assert not precheck.with_name("ran.json").exists()


@posix_only
@pytest.mark.parametrize(
    ("path", "line"),
    [
        (None, "PATH=''; export PATH"),
        ("", "PATH=''; export PATH"),
        ("/opt/my tools/bin:/usr/bin", "PATH='/opt/my tools/bin:/usr/bin'; export PATH"),
        ("/a$(touch pwned):`id`", "PATH='/a$(touch pwned):`id`'; export PATH"),
        ("/a'; touch pwned; '", "PATH='/a'\"'\"'; touch pwned; '\"'\"''; export PATH"),
        ("/a\ntouch pwned", "PATH='/a\ntouch pwned'; export PATH"),
    ],
)
def test_the_path_of_the_environment_is_written_as_one_quoted_word(path, line):
    """Without a `PATH` the script empties it (the same at the base): its own `sh -c` then fails."""
    argv = ["--repo-path=/work", "--form=cron", "--harness-cmd=:", "--scripts-dir=/plugins"]
    code, out, err = run_main([*argv, "--save-as=/lead.sh"], path=path)
    assert (code, err) == (0, "")
    assert out.split("\n", 3)[3].startswith(f"{line}\ncd /work || exit 2\n")


@posix_only
@pytest.mark.parametrize(
    ("given_caps", "written"),
    [
        (("3", "2"), ("3", "2")),
        (("+3", " 2 "), ("3", "2")),
        (("1_0", "\u0661\u0662"), ("10", "12")),
        (("9" * 40, "007"), ("9" * 40, "7")),
    ],
)
def test_a_cap_is_written_as_a_plain_number_whatever_form_it_was_given_in(given_caps, written):
    argv = ["--repo-path=/work", f"--max-per-day={given_caps[0]}", f"--max-live={given_caps[1]}"]
    code, out, err = run_main(argv)
    assert (code, err) == (0, "")
    assert_precheck_words(
        inner_of(orca_commands(out)[0]["--precheck"]), CACHE, "/work", written, None
    )


@pytest.mark.parametrize(
    "cap", ["0", "-1", "", "x", "1.0", "1e3", "0x1", "3; touch pwned", "$(id)"]
)
@pytest.mark.parametrize("flag", ["--max-per-day", "--max-live"])
def test_a_cap_that_is_no_number_of_at_least_1_is_refused(flag, cap):
    code, out, err = run_main(["--repo-path=/work", f"{flag}={cap}"])
    assert (code, out) == (2, "")
    assert err.startswith(f"lead-automation: argument {flag}: ")
    assert len(err.splitlines()) == 1


# --- INV-2: the standard library only --------------------------------------------------------------


def test_inv_2_the_script_imports_the_bases_five_modules_all_standard_library():
    tree = ast.parse(SCRIPT.read_text(encoding="utf-8"))
    modules = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name.split(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            assert node.level == 0
            modules.add(node.module.split(".")[0])
    assert modules == {"argparse", "os", "pathlib", "shlex", "sys"}
    assert modules <= sys.stdlib_module_names


# --- INV-3: the same path, name and command line ---------------------------------------------------


class RefusedError(Exception):
    pass


class CommandLine(argparse.ArgumentParser):
    def error(self, message):
        raise RefusedError(message)


def positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def shipped_command_line() -> CommandLine:
    """The command line the script ships with, flag by flag: its names, defaults and help."""
    parser = CommandLine(
        prog="lead-automation.py",
        description='Print the "Roadmap lead" automations for the owner to install (roadmap-lead D-7).',
    )
    parser.add_argument(
        "--repo-path",
        required=True,
        help="absolute path of the checkout of the repository the lead delivers",
    )
    parser.add_argument("--bot", default="skillery-lead")
    parser.add_argument("--model", default="claude-sonnet-5-5")
    parser.add_argument("--github", default="meaningfy-ws/skillery")
    parser.add_argument("--max-per-day", type=positive, default=3)
    parser.add_argument("--max-live", type=positive, default=2)
    parser.add_argument(
        "--roadmap-cmd",
        help="passed to the precheck as its --roadmap-cmd (default: the installed skillery_roadmap)",
    )
    parser.add_argument(
        "--form",
        choices=("orca", "cron"),
        default="orca",
        help="orca: the automations (default); cron: a start script with its cron line, for Linux "
        "and macOS, which ignores --bot and --model",
    )
    parser.add_argument(
        "--harness-cmd",
        help="cron form: the harness's headless command, shell text used as given; "
        "the prompt follows as its last argument",
    )
    parser.add_argument(
        "--scripts-dir",
        help="cron form: absolute path of the folder that holds "
        "meaningfy-building/<version>/ and meaningfy-core/<version>/",
    )
    parser.add_argument(
        "--save-as",
        help="cron form: absolute path to save the script to; the log is that path plus .log",
    )
    return parser


@pytest.fixture
def plain_help(monkeypatch):
    """The same width and no colour, for the parser here and the child process alike."""
    monkeypatch.setenv("COLUMNS", "80")
    monkeypatch.setenv("NO_COLOR", "1")
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.delenv("PYTHON_COLORS", raising=False)


def child(*argv: str):
    done = subprocess.run(
        [sys.executable, str(SCRIPT), *argv],
        capture_output=True,
        text=True,
        env=stubs.bare_env(PATH=SYSTEM_PATH, COLUMNS="80", NO_COLOR="1"),
        timeout=60,
    )
    return done.returncode, done.stdout, done.stderr


def test_inv_3_the_script_is_at_its_shipped_path_and_starts_as_a_command():
    assert SCRIPT.relative_to(REPO).as_posix() == "skills/epic-delivery/scripts/lead-automation.py"
    assert SCRIPT.read_text(encoding="utf-8").startswith("#!/usr/bin/env python3\n")
    tracked = subprocess.run(
        ["git", "ls-files", "--stage", "--", SCRIPT.relative_to(REPO).as_posix()],
        cwd=REPO,
        capture_output=True,
        text=True,
    )
    if tracked.returncode == 0 and tracked.stdout:  # a checkout; an installed copy has no index
        assert tracked.stdout.split()[0] == "100755"


@pytest.mark.parametrize("flag", ["--help", "-h"])
def test_inv_3_the_help_text_is_the_shipped_command_lines(plain_help, flag):
    assert child(flag) == (0, shipped_command_line().format_help(), "")
    assert child("--repo-path", "relative", "--form", "cron", flag)[0] == 0  # help comes first


@pytest.mark.parametrize(
    "argv",
    [
        [],
        ["--repo-path"],
        ["--repo-path", "/w", "extra"],
        ["--repo-path", "/w", "--workspace", "w"],
        ["--repo-path", "/w", "--form"],
        ["--repo-path", "/w", "--form", "Cron"],
        ["--repo-path", "/w", "--form", "cron "],
        ["--repo-path", "/w", "--form", ""],
        ["--repo-path", "/w", "--form", "cro"],
        ["--repo-path", "/w", "--form", "cron", "--harness-cmd", "--scripts-dir", "/p"],
        ["--repo-path", "/w", "--harness-cmd", "-x"],
        ["--repo-path", "/w", "--roadmap-cmd", "-x"],
        ["--repo-path", "/w", "--h", ":"],
        ["--repo-path", "/w", "--s", "/p"],
        ["--repo-path", "/w", "--max", "1"],
        ["--repo-path", "/w", "--m", "x"],
        ["--repo-path", "/w", "--max-live", "0"],
        ["--repo-path", "/w", "--max-per-day", "x"],
        ["--repo-path", "/w", "--max-per-day", "9" * 5000],
        ["--Repo-Path", "/w"],
        ["--repo_path", "/w"],
        ["-r", "/w"],
    ],
)
def test_inv_3_a_bad_command_line_is_refused_as_the_shipped_one_refuses_it(plain_help, argv):
    with pytest.raises(RefusedError) as refused:
        shipped_command_line().parse_args(argv)
    assert child(*argv) == (2, "", f"lead-automation: {refused.value}\n")


@posix_only
@pytest.mark.parametrize(
    ("argv", "form"),
    [
        (["--repo", "/w"], "orca"),
        (["--re", "/w", "--f", "orca"], "orca"),
        (["--repo", "/w", "--fo", "cron", "--ha", ":", "--sc", "/p", "--sa", "/s"], "cron"),
        (
            [
                "--repo-path=/w",
                "--form=cron",
                "--harness-cmd=:",
                "--scripts-dir=/p",
                "--save-as=/s",
            ],
            "cron",
        ),
        (["--form", "cron", "--form", "orca", "--repo-path", "/w"], "orca"),  # the last one counts
        (["--form", "orca", "--repo-path", "/w", "--form", "cron"], "needs"),
        (["--repo-path", "relative", "--repo-path", "/w"], "orca"),
        (["--repo-path", "/w", "--repo-path", "relative"], "relative"),
    ],
)
def test_inv_3_a_short_or_repeated_flag_is_read_as_the_shipped_command_line_reads_it(argv, form):
    given_args = shipped_command_line().parse_args(argv)
    code, out, err = child(*argv)
    if form == "needs":
        assert (code, out, err) == (2, "", "lead-automation: --form cron needs --harness-cmd\n")
    elif form == "relative":
        assert (code, out, err) == (
            2,
            "",
            "lead-automation: --repo-path must be an absolute path\n",
        )
    else:
        assert (code, err, given_args.form, given_args.repo_path) == (0, "", form, "/w")
        assert out.startswith("#!/bin/sh\n" if form == "cron" else "orca automations create \\\n")
