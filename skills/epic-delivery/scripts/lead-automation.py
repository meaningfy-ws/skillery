#!/usr/bin/env python3
"""Print the "Roadmap lead" automations for the owner to install (roadmap-lead D-7).

Usage: lead-automation.py --repo-path <abs checkout> [--bot skillery-lead]
                          [--model claude-sonnet-5-5] [--github meaningfy-ws/skillery]
                          [--max-per-day 3] [--max-live 2] [--roadmap-cmd <cmd>]
                          [--form cron --harness-cmd <cmd> --scripts-dir <abs folder> --save-as <abs path>]

`--form cron` needs no Orca: it prints one shell script that carries its own cron line (orca-optional-lead
D-2). The rest of this text is about the default form, `orca`.

Prints one `orca automations create` per trigger (a merged pull request, then an hourly tick), the same
prompt and the same precheck in both, separated by a blank line. The names and the prompt carry the repo
(`Roadmap lead <repo>: merge`), so one bot can serve several repos: run the renderer once per repo. It prints and never runs: the owner
installs the commands. `pr_merged` takes no base filter (spike L-4), so the precheck alone guards the base.
No `--workspace`: Orca 1.4.312 refuses it with `--bot`, and a bot's automation runs in the bot's folder.
Exit 2 with one stderr line on a usage error. Standard library only.
"""

import argparse
import os
import shlex
import sys
from pathlib import Path

PROMPT = (
    "Act as the roadmap lead for {github} (checkout {repo}): "
    "follow skills/epic-delivery/references/roadmap-lead.md; unattended run."
)
_CACHE = '"$HOME"/.claude/plugins/cache/meaningfy-skillery'
# Newest installed plugin versions, as the hook commands of docs/modules/ROOT/pages/development/orca-bot.adoc resolve them.
# A missing plugin exits 1, which Orca records as a skipped run. The checkout's own `.venv` runs the
# precheck when it has one: the roadmap code needs PyYAML, which a bare `python3` may lack.
_PRECHECK = (
    "b=$(ls -d {cache}/meaningfy-building/*/ 2>/dev/null | sort -V | tail -n 1); "
    "c=$(ls -d {cache}/meaningfy-core/*/ 2>/dev/null | sort -V | tail -n 1); "
    '[ -n "$b" ] && [ -n "$c" ] || exit 1; '
    'p={repo}/.venv/bin/python; [ -x "$p" ] || {fallback}; '
    'exec "$p" -I "${{b}}skills/epic-delivery/scripts/lead-precheck.py" --repo {repo} '
    '--claim-script "${{c}}skills/meaningfy-git-workflow/scripts/worktree_claim.py" '
    "--max-per-day {per_day} --max-live {live}"
)
# On Windows a venv keeps its python in Scripts, and `python3` may be the Store stub, which runs nothing.
_WINDOWS_FALLBACK = (
    'p={repo}/.venv/Scripts/python.exe; [ -x "$p" ] || p=python3; '
    '"$p" -c "" >/dev/null 2>&1 || p=python'
)
_NT = "nt"  # `os.name` on Windows
_CRON = "cron"  # the value of `--form` that needs no Orca
_HARNESS_CMD = "--harness-cmd"  # the one cron flag that is no path
_LINE_BREAK = "\n"


class Usage(argparse.ArgumentParser):
    def error(self, message):
        print(f"lead-automation: {message}", file=sys.stderr)
        sys.exit(2)


def positive(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def precheck(
    repo: str, per_day: int, live: int, roadmap_cmd: str | None = None, folder: str = _CACHE
) -> str:
    """`folder` holds the installed plugins, as shell text."""
    quoted = shlex.quote(repo)
    fallback = (
        "{ " + _WINDOWS_FALLBACK.format(repo=quoted) + "; }" if os.name == _NT else "p=python3"
    )
    inner = _PRECHECK.format(
        cache=folder, repo=quoted, per_day=per_day, live=live, fallback=fallback
    )
    if roadmap_cmd:
        inner += f" --roadmap-cmd {shlex.quote(roadmap_cmd)}"
    return f"sh -c {shlex.quote(inner)}"


def render(args) -> str:
    pre = precheck(args.repo_path, args.max_per_day, args.max_live, args.roadmap_cmd)
    common = [
        "orca",
        "automations",
        "create",
        "--bot",
        args.bot,
        "--agent",
        "claude",
        "--model",
        args.model,
        "--runs-in",
        "new",
        "--results-to",
        "chat",
    ]
    tail = ["--precheck", pre, "--prompt", PROMPT.format(github=args.github, repo=args.repo_path)]
    stem = f"Roadmap lead {args.github.rsplit('/', 1)[-1]}"  # one bot, several repos: the name tells them apart (S-8)
    triggers = [
        (f"{stem}: merge", ["--on", f"github.pr_merged in={args.github}"]),
        (f"{stem}: tick", ["--trigger", "hourly"]),
    ]
    blocks = []
    for name, trigger in triggers:
        argv = [*common, "--name", name, *trigger, *tail]
        lines = ["orca automations create"] + [
            " ".join(shlex.quote(a) for a in argv[i : i + 2]) for i in range(3, len(argv), 2)
        ]
        blocks.append(" \\\n  ".join(lines))
    return "\n\n".join(blocks) + "\n"


def render_cron(args) -> str:
    """The start script; its cron line is a comment, because cron cuts a command at 998 characters (D-2)."""
    pre = precheck(
        args.repo_path,
        args.max_per_day,
        args.max_live,
        args.roadmap_cmd,
        shlex.quote(args.scripts_dir),
    )
    line = f"/bin/sh {shlex.quote(args.save_as)} >>{shlex.quote(args.save_as + '.log')} 2>&1"
    cron_line = line.replace("%", r"\%")  # cron turns a bare `%` into a newline
    prompt = PROMPT.format(github=args.github, repo=args.repo_path)
    return (
        "\n".join(
            [
                "#!/bin/sh",
                f"# Save as {args.save_as}, then add this line with crontab -e:",
                f"# 0 * * * * {cron_line}",
                f"PATH={shlex.quote(os.environ.get('PATH', ''))}; export PATH",
                f"cd {shlex.quote(args.repo_path)} || exit 2",
                f"{pre} || exit $?",
                f"{args.harness_cmd} {shlex.quote(prompt)}",  # no `exec`: it refuses a leading `NAME=value`
            ]
        )
        + "\n"
    )


def main(argv=None) -> int:
    p = Usage(description=__doc__.splitlines()[0])
    p.add_argument(
        "--repo-path",
        required=True,
        help="absolute path of the checkout of the repository the lead delivers",
    )
    p.add_argument("--bot", default="skillery-lead")
    p.add_argument("--model", default="claude-sonnet-5-5")
    p.add_argument("--github", default="meaningfy-ws/skillery")
    p.add_argument("--max-per-day", type=positive, default=3)
    p.add_argument("--max-live", type=positive, default=2)
    p.add_argument(
        "--roadmap-cmd",
        help="passed to the precheck as its --roadmap-cmd (default: the installed skillery_roadmap)",
    )
    p.add_argument(
        "--form",
        choices=("orca", "cron"),
        default="orca",
        help="orca: the automations (default); cron: a start script with its cron line, for Linux and "
        "macOS, which ignores --bot and --model",
    )
    p.add_argument(
        "--harness-cmd",
        help="cron form: the harness's headless command, shell text used as given; "
        "the prompt follows as its last argument",
    )
    p.add_argument(
        "--scripts-dir",
        help="cron form: absolute path of the folder that holds "
        "meaningfy-building/<version>/ and meaningfy-core/<version>/",
    )
    p.add_argument(
        "--save-as",
        help="cron form: absolute path to save the script to; the log is that path plus .log",
    )
    args = p.parse_args(argv)
    if not Path(args.repo_path).is_absolute():
        p.error("--repo-path must be an absolute path")
    if args.form == _CRON:
        for flag, value in (
            ("--harness-cmd", args.harness_cmd),
            ("--scripts-dir", args.scripts_dir),
            ("--save-as", args.save_as),
        ):
            if not value:
                p.error(f"--form cron needs {flag}")
            if flag != _HARNESS_CMD and not Path(value).is_absolute():
                p.error(f"{flag} must be an absolute path")
        if _LINE_BREAK in args.save_as:  # it is printed in a comment of the script
            p.error("--save-as must not hold a line break")
    sys.stdout.write(render_cron(args) if args.form == _CRON else render(args))
    return 0


if __name__ == "__main__":
    sys.exit(main())
