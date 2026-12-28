"""The present behaviour of ``rules.py`` in the lines its cleaning changes.

``own-code-shipped-scripts`` D-3: the lines no other test runs, and the whole output of the
functions the cleaning splits (``lint``, ``_precedence_lint``, ``_commit``, ``cmd_stats``,
``build_parser``), which the other tests assert only in part. Every test calls ``main`` in this
process, from a folder outside any repository unless it says otherwise.
"""

import importlib.util
import io
import json
import sys
from datetime import date, datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/rulebook/scripts/rules.py"
FIX = ROOT / "tests/fixtures/rulebook"
RULES = "08 How to/Rules"
TODAY = "2026-10-29"
CLOCK = ["--today", TODAY]
USAGE, ENVIRONMENT, REFUSED = 2, 3, 4

LINT_OF_THE_FIXTURE_VAULT = """\
ERROR missing: R-0042: no 'source'
ERROR regex: R-0043: check_present does not compile (unterminated character set at position 1)
ERROR invalid: R-0044: status 'retired' (allowed: idea, active, dropped)
ERROR parse: R-0046 broken.md: line 4: cannot read '{{this line is not a property'
ERROR duplicate-id: R-0045: R-0045 name files in kebab case.md, R-0045 name folders in kebab case.md
ERROR narrow-exception: R-0034: its scope does not contain the scope of its base R-0033
ERROR dangling: R-0041: exception_of R-9999 does not exist
ERROR narrow-exception: R-0047: its scope does not contain the scope of its base R-0049
ERROR cycle: exception_of: R-0037 R-0038
ERROR cycle: supersedes: R-0039 R-0040
WARNING duplicate: R-0026 and R-0027 duplicate each other: keep one
WARNING dead: R-0021: always beaten by R-0020 on send
WARNING dead: R-0022: always beaten by R-0023 on format
WARNING redundant: R-0025: without it, R-0024 still sets tone=plain
WARNING dead: R-0036: always beaten by R-0035 on voice
WARNING dead: R-0037: no rule wins steps in its own scope (a beats-cycle)
WARNING dead: R-0038: no rule wins steps in its own scope (a beats-cycle)
WARNING dead: R-0049: no rule wins order in its own scope (a beats-cycle)
WARNING conflict: R-0031 and R-0032 set pricing differently and neither beats the other
WARNING weak-exception: R-0036 is weaker than its base R-0035: draft it at the base's strength
WARNING vocabulary: R-0011: 'audience:martian' is not in the Writing playbook vocabulary
10 error(s), 11 warning(s)
"""

NEVER_LOADED = (
    *(2, 3, 4, 5, 11, 12, 13, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30, 31, 32, 33, 34, 35),
    *(36, 37, 38, 39, 40, 41, 42, 43, 45, 47, 48, 49),
)
FLAGS_OF_R_0012 = [
    "FLAG R-0012 overridden 2: propose revise, supersede or retire; "
    'reasons: "US client prefers a surname"; "internal memo"',
    "FLAG R-0012 stale (last confirmed 2026-06-01): propose confirm or retire",
]
STATS_OF_THE_FIXTURE_VAULT = [
    "window 2026-09-29..2026-10-29: 8 observations, 6 rules.py events",
    "rules written: 0",
    "memory writes denied: 0",
    "id      loaded cited overridden violated",
    "R-0001  1 1 0 0",
    "R-0010  1 1 0 1",
    "R-0012  1 0 2 0",
    "TRUNCATED 1 output(s) counted without ids",
    *(
        line
        for n in NEVER_LOADED
        for line in (
            FLAGS_OF_R_0012 if n == 12 else [f"FLAG R-{n:04d} never-loaded: propose retire"]
        )
    ),
    "-- end --",
]

CONFLICT_1_2 = "WARNING conflict: R-0001 and R-0002 set s differently and neither beats the other"


@pytest.fixture
def rules():
    """The script as a module, loaded the way ``tests/test_rulebook.py`` loads it."""
    if "rulebook_rules" not in sys.modules:
        spec = importlib.util.spec_from_file_location("rulebook_rules", SCRIPT)
        sys.modules[spec.name] = importlib.util.module_from_spec(spec)  # dataclasses look it up
        spec.loader.exec_module(sys.modules[spec.name])
    return sys.modules["rulebook_rules"]


@pytest.fixture
def call(rules, monkeypatch, tmp_path, capsys):
    """Run ``main`` on a vault (by default a folder that is none): (exit code, stdout, stderr)."""

    def run(*argv, vault=tmp_path, cwd=tmp_path):
        monkeypatch.setenv("MEANINGFY_VAULT", str(vault))
        monkeypatch.chdir(cwd)
        code = rules.main([str(a) for a in argv])
        said = capsys.readouterr()
        return code, said.out, said.err

    return run


def rule(n, strength="default", value=None):
    """The properties of rule R-000n of the activity ``x``; with a value it sets the slot ``s``."""
    meta = {
        "kind": "rule",
        "id": f"R-{n:04d}",
        "type": "parameter",
        "strength": strength,
        "status": "active",
        "scope": ["activity:x"],
        "when": f"case {n}",
        "do": f"do thing {n}",
        "because": "test",
        "source": "generated",
        "added": TODAY,
        "private": "true",
    }
    return meta | ({"slot": "s", "value": value} if value else {})


@pytest.fixture
def new_vault(rules, tmp_path):
    """Make a vault holding the given rules."""

    def make(*metas):
        folder = tmp_path / "vault" / RULES
        folder.mkdir(parents=True)
        for meta in metas:
            (folder / f"{meta['id']} {meta['do']}.md").write_text(
                rules.dump_note(meta), encoding="utf-8"
            )
        return tmp_path / "vault"

    return make


def add(n, value, *extra):
    """The arguments that add the hard rule R-000n setting ``s`` to ``value``."""
    fields = {
        "type": "parameter",
        "strength": "hard",
        "scope": "activity:x",
        "when": f"case {n}",
        "do": f"do thing {n}",
        "slot": "s",
        "value": value,
        "because": "test",
        "source": "generated",
    }
    return ["add", *CLOCK, *(x for k, v in fields.items() for x in (f"--{k}", v)), *extra]


# ---------------------------------------------------------------- lint and _precedence_lint


def test_lint_of_the_fixture_vault_prints_these_lines_in_this_order(call):
    code, out, err = call("lint", vault=FIX / "vault")

    assert (code, out, err) == (1, LINT_OF_THE_FIXTURE_VAULT, "")


@pytest.mark.parametrize(
    ("strengths_and_values", "warnings"),
    [
        pytest.param(
            [("hard", "a"), ("hard", "b"), ("default", "c")],
            [
                "WARNING dead: R-0003: beaten by R-0001, R-0002 on s, which conflict among themselves",
                CONFLICT_1_2,
            ],
            id="beaten by winners that conflict",
        ),
        pytest.param(
            [("hard", "a"), ("default", "a")],
            [
                "WARNING redundant: R-0001: without it, R-0002 still sets s=a",
                "WARNING redundant: R-0002: R-0001 already sets s=a in its scope",
            ],
            id="beaten by a winner of the same value",
        ),
        pytest.param(
            [("hard", "a"), ("default", "a"), ("default", "a")],
            [
                "WARNING duplicate: R-0002 and R-0003 duplicate each other: keep one",
                "WARNING redundant: R-0001: without it, R-0002, R-0003 still sets s=a",
            ],
            id="beaten duplicates are not also redundant",
        ),
    ],
)
def test_lint_warns_about_a_beaten_rule(call, new_vault, strengths_and_values, warnings):
    vault = new_vault(*(rule(n, *sv) for n, sv in enumerate(strengths_and_values, 1)))

    code, out, _ = call("lint", vault=vault)

    assert (code, out.splitlines()) == (0, [*warnings, f"0 error(s), {len(warnings)} warning(s)"])


# ---------------------------------------------------------------- _commit and cmd_add


def test_add_prints_the_file_then_the_new_warning(call, new_vault):
    vault = new_vault(rule(1, "hard", "a"))

    code, out, err = call(*add(2, "b"), vault=vault)

    assert (code, out, err) == (0, f"wrote {RULES}/R-0002 do thing 2.md\n{CONFLICT_1_2}\n", "")
    assert (vault / RULES / "R-0002 do thing 2.md").is_file()


@pytest.mark.parametrize("break_", ["\n", "\r"])
def test_a_line_break_in_a_field_is_refused_and_nothing_is_written(call, new_vault, break_):
    """A note holds one line per field: the rest of the value would be lost or read as a field."""
    vault = new_vault(rule(1, "hard", "a"))

    code, out, err = call(*add(2, "b"), "--because", f"one{break_}status: dropped", vault=vault)

    assert (code, out) == (REFUSED, "")
    assert err == "refused: `because` holds a line break; nothing written\n"
    assert len(list((vault / RULES).iterdir())) == 1


def test_a_dry_run_prints_the_new_warning_then_that_nothing_was_written(call, new_vault):
    vault = new_vault(rule(1, "hard", "a"))

    code, out, err = call(*add(2, "b", "--dry-run"), vault=vault)

    assert (code, out, err) == (0, f"{CONFLICT_1_2}\ndry run: nothing written\n", "")
    assert [p.name for p in (vault / RULES).iterdir()] == ["R-0001 do thing 1.md"]


def test_a_write_that_adds_a_lint_error_exits_4_and_names_it(call, new_vault):
    vault = new_vault(rule(1, "hard", "a"))

    code, out, err = call(*add(2, "b", "--exception-of", "R-0009"), vault=vault)

    assert (code, out) == (REFUSED, "")
    assert err == (
        "refused: the write would add lint errors; nothing written\n"
        "ERROR dangling: R-0002: exception_of R-0009 does not exist\n"
    )
    assert [p.name for p in (vault / RULES).iterdir()] == ["R-0001 do thing 1.md"]


def test_an_update_of_do_prints_the_new_file_name(call, new_vault):
    vault = new_vault(rule(1))

    code, out, err = call("update", "R-0001", "--do", "do another thing", *CLOCK, vault=vault)

    assert (code, out, err) == (0, f"wrote {RULES}/R-0001 do another thing.md\n", "")
    assert [p.name for p in (vault / RULES).iterdir()] == ["R-0001 do another thing.md"]


def test_a_repository_add_prints_the_file_the_pointer_then_the_warning(call, new_vault, tmp_path):
    vault = new_vault(rule(1, "hard", "a"))
    repo = tmp_path / "repo"
    (repo / ".git").mkdir(parents=True)

    code, out, err = call(*add(2, "b", "--store", "repo"), vault=vault, cwd=repo)

    assert (code, err) == (0, "")
    assert out.splitlines() == [
        "wrote docs/rules/P-0001 do thing 2.md",
        "wrote AGENTS.md (new: if CLAUDE.md is this repository's binding, import AGENTS.md from it)",
        "WARNING conflict: R-0001 and P-0001 set s differently and neither beats the other",
    ]


def test_an_id_taken_twice_while_writing_exits_4(rules, call, new_vault, monkeypatch):
    attempts = []

    def taken(root, changes, dry_run=False):
        attempts.append(changes[0][1]["id"])
        raise FileExistsError(attempts[-1])

    monkeypatch.setattr(rules, "_commit", taken)

    code, out, err = call(*add(2, "b"), vault=new_vault(rule(1)))

    assert (code, out) == (REFUSED, "")
    assert err == "refused: id R-0002 was taken twice while writing; try again\n"
    assert attempts == ["R-0002", "R-0002"]


# ---------------------------------------------------------------- cmd_stats

COMMANDS = {
    "load": ("load --activity x", "R-0001 [default] do thing 1 (because: test)\n-- end --"),
    "check": ("check --activity x draft.md", "VIOLATION R-0001 line 1: x\n-- end --"),
    "override": ("override R-0001 --reason why", "override R-0001: why"),
}


@pytest.fixture
def stats_of(call, new_vault, tmp_path):
    """Run ``stats`` on a vault of one rule and ``times`` saved spans of one ``rules.py`` call each."""

    def run(sub, times):
        command, stdout = COMMANDS[sub]
        span = {
            "type": "SPAN",
            "startTime": "2026-10-20T00:00:00Z",
            "input": {"command": f"python3 rules.py {command}"},
            "output": {"stdout": stdout},
        }
        saved = tmp_path / "observations.json"
        saved.write_text(json.dumps({"data": [span] * times}), encoding="utf-8")
        code, out, _ = call("stats", "--from-file", saved, *CLOCK, vault=new_vault(rule(1)))
        return code, out.splitlines()

    return run


def test_stats_of_the_fixture_vault_prints_these_lines_in_this_order(call):
    saved = FIX / "langfuse-observations.json"

    code, out, err = call("stats", "--from-file", saved, *CLOCK, vault=FIX / "vault")

    assert (code, out.splitlines(), err) == (0, STATS_OF_THE_FIXTURE_VAULT, "")


@pytest.mark.parametrize(
    ("sub", "times", "row", "flags"),
    [
        ("load", 4, "R-0001  4 0 0 0", []),
        (
            "load",
            5,
            "R-0001  5 0 0 0",
            ["FLAG R-0001 loaded-never-cited (5): propose revise or narrow its scope"],
        ),
        ("check", 2, "R-0001  0 0 0 2", []),
        (
            "check",
            3,
            "R-0001  0 0 0 3",
            [
                "FLAG R-0001 violated 3: propose strengthening the procedure, "
                "or ask if it still holds"
            ],
        ),
        ("override", 1, "R-0001  0 0 1 0", []),
    ],
)
def test_stats_flags_a_rule_from_its_threshold_on(stats_of, sub, times, row, flags):
    code, lines = stats_of(sub, times)

    assert code == 0
    assert lines == [
        f"window 2026-09-29..2026-10-29: {times} observations, {times} rules.py events",
        "rules written: 0",
        "memory writes denied: 0",
        "id      loaded cited overridden violated",
        row,
        *flags,
        "-- end --",
    ]


def test_stats_with_a_since_that_is_not_a_number_of_days_exits_2(call):
    code, out, err = call("stats", "--since", "30", *CLOCK)

    assert (code, out) == (USAGE, "")
    assert err == "rules.py: error: --since takes a number of days, such as 30d\n"


NO_RESPONSES = ["[]", "3", "null", '{"message": "no"}', '{"data": null}', '{"data": [1]}']


@pytest.mark.parametrize("saved", NO_RESPONSES)
def test_stats_of_a_saved_file_that_is_no_observations_response_exits_3(call, tmp_path, saved):
    path = tmp_path / "observations.json"
    path.write_text(saved, encoding="utf-8")

    code, out, err = call("stats", "--from-file", path, *CLOCK, vault=FIX / "vault")

    assert (code, out) == (ENVIRONMENT, "")
    assert err == f"error: cannot read {path}: not a response of the observations API\n"


@pytest.mark.parametrize("address", ["k", "http://localhost:port", "http://lang fuse"])
def test_stats_with_a_server_address_that_is_no_url_exits_3(rules, call, monkeypatch, address):
    for name in rules.LANGFUSE_VARS:
        monkeypatch.setenv(name, "k")
    monkeypatch.setenv("LANGFUSE_BASE_URL", address)

    code, out, err = call("stats", *CLOCK, vault=FIX / "vault")

    assert (code, out) == (ENVIRONMENT, "")
    assert err.startswith(f"error: Langfuse unreachable at {address}: ")


@pytest.mark.parametrize("answer", NO_RESPONSES)
def test_stats_of_a_server_that_gives_no_observations_response_exits_3(
    rules, call, monkeypatch, answer
):
    for name in rules.LANGFUSE_VARS:
        monkeypatch.setenv(name, "k")
    monkeypatch.setenv("LANGFUSE_BASE_URL", "http://server")
    monkeypatch.setattr(
        rules.urllib.request, "urlopen", lambda *_, **__: io.BytesIO(answer.encode())
    )

    assert call("stats", *CLOCK, vault=FIX / "vault") == (
        ENVIRONMENT,
        "",
        "error: Langfuse unreachable at http://server: not a response of the observations API\n",
    )


# ---------------------------------------------------------------- the exceptions and the parser


@pytest.mark.parametrize(
    "error", [PermissionError(13, "denied"), UnicodeDecodeError("utf-8", b"\xff", 0, 1, "bad")]
)
def test_main_says_in_one_line_that_a_file_cannot_be_read(rules, call, monkeypatch, error):
    """Without this the traceback exits 1, the code of a violation found."""

    def fails(args):
        raise error

    monkeypatch.setattr(rules, "cmd_cite", fails)

    assert call("cite", "R-0001") == (ENVIRONMENT, "", f"error: {error}\n")


@pytest.mark.parametrize(
    ("name", "code_and_streams"),
    [
        ("Usage", (USAGE, "", "rules.py: error: boom\n")),
        ("EnvError", (ENVIRONMENT, "", "error: boom\n")),
        ("Refused", (REFUSED, "", "refused: boom\n")),
    ],
)
def test_main_turns_an_exception_into_its_exit_code_and_line(
    rules, call, monkeypatch, name, code_and_streams
):
    def fails(args):
        raise getattr(rules, name)("boom")

    monkeypatch.setattr(rules, "cmd_cite", fails)

    assert call("cite", "R-0001") == code_and_streams


def test_the_parser_offers_the_subcommands_in_this_order(rules):
    usage = "".join(rules.build_parser().format_usage().split())

    assert usage == (
        "usage:rules.py[-h]{load,check,lint,where,search,cite,override,add,update,confirm,"
        "approve,retire,renumber,stats,reported}..."
    )


CLOCKED = {"today": date.fromisoformat(TODAY)}


@pytest.mark.parametrize(
    ("argv", "parsed"),
    [
        (
            ["load", "--activity", "x"],
            {"activity": "x", "brief": False, "full_playbook": False, "func": "cmd_load"},
        ),
        (["check"], {"golden": False, "func": "cmd_check"}),
        (["lint"], {"store": "all", "func": "cmd_lint"}),
        (["where"], {"func": "cmd_where"}),
        (["search", "w"], {"words": ["w"], "func": "cmd_search"}),
        (["cite", "R-0001"], {"ids": ["R-0001"], "func": "cmd_cite"}),
        (
            ["override", "R-0001", "--reason", "r"],
            {"id": "R-0001", "reason": "r", "func": "cmd_override"},
        ),
        (
            ["add", *CLOCK],
            CLOCKED | {"candidate": False, "store": "vault", "dry_run": False, "func": "cmd_add"},
        ),
        (
            ["update", "R-0001", *CLOCK],
            CLOCKED | {"id": "R-0001", "dry_run": False, "func": "cmd_update"},
        ),
        (["confirm", "R-0001", *CLOCK], CLOCKED | {"id": "R-0001", "func": "cmd_confirm"}),
        (["approve", "R-0001", *CLOCK], CLOCKED | {"id": "R-0001", "func": "cmd_approve"}),
        (
            ["retire", "R-0001", "--reason", "r", *CLOCK],
            CLOCKED | {"id": "R-0001", "reason": "r", "func": "cmd_retire"},
        ),
        (["renumber", "P-0001"], {"rule": "P-0001", "dry_run": False, "func": "cmd_renumber"}),
        (["stats", *CLOCK], CLOCKED | {"since": "30d", "func": "cmd_stats"}),
        (["reported"], {"func": "cmd_reported"}),
    ],
    ids=lambda value: value[0] if isinstance(value, list) else "",
)
def test_a_subcommand_parses_to_these_values(rules, argv, parsed):
    args = vars(rules.build_parser().parse_args(argv))
    args["func"] = args["func"].__name__

    assert {k: v for k, v in args.items() if v is not None} == {"cmd": argv[0], **parsed}


def test_the_clock_defaults_to_the_local_date(rules):
    before = datetime.now().astimezone().date()
    today = rules.build_parser().parse_args(["stats"]).today
    after = datetime.now().astimezone().date()

    assert before <= today <= after
