"""Attacks on `platform_state`: bad input, near-misses and limits of its gate, refusals and adapters.

Each test pins, with literal expected values, what the package did before its cleaning
(`own-code-shipped-scripts` INV-1 to INV-3, D-22, D-23). The fakes are those of the other
`test_platform_*` files; no live system is called.
"""

import ast
import copy
import email.message
import io
import pickle
import sys
import urllib.error
import urllib.parse
from pathlib import Path

import pytest
import test_platform_adapter_appsmith as appsmith_tests
import test_platform_adapter_n8n as n8n_tests
import test_platform_adapter_nocodb as nocodb_tests
import test_platform_state_appsmith_present as present_tests
from hypothesis import given, settings
from hypothesis import strategies as st
from platform_fake import commit, connections_table, fake_gate
from platform_state import cli, demo, models, secrets, services
from platform_state.adapters import appsmith, n8n, nocodb
from test_platform_state_capture import WORKFLOW
from test_platform_state_load import LOAN, Loading
from test_platform_state_secrets import SECRET, check, refusal

PACKAGE = Path(__file__).resolve().parents[1] / "skills/platform-realisation/scripts/platform_state"
APPLICATION = "appsmith/equipment.json"
SCHEMA = "nocodb/schema.json"
REFUSED_GATE = "a secret would enter git, nothing was written: "
LITERAL = "a literal value under a secret-like name at "
ANY = "."  # for `Loading.refused`, where the test compares the whole message afterwards


# -- INV-2 and INV-3: what the package imports, where its files are, its command line ------------


def test_the_package_imports_the_standard_library_and_itself_only():
    """INV-2: no file of the shipped package imports a module that has to be installed."""
    outside = set()
    for file in PACKAGE.rglob("*.py"):
        for node in ast.walk(ast.parse(file.read_text())):
            if isinstance(node, ast.Import):
                names = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom) and node.level == 0:
                names = [node.module or ""]
            else:
                continue
            outside |= {name.split(".")[0] for name in names} - sys.stdlib_module_names

    assert outside == set()


def test_every_file_of_the_package_is_where_it_was():
    """INV-3: no file was added, renamed, split or removed."""
    files = sorted(path.relative_to(PACKAGE).as_posix() for path in PACKAGE.rglob("*.py"))

    assert files == [
        "__init__.py",
        "adapters/appsmith.py",
        "adapters/n8n.py",
        "adapters/nocodb.py",
        "adapters/repository.py",
        "cli.py",
        "demo.py",
        "models.py",
        "port.py",
        "secrets.py",
        "services.py",
    ]


@pytest.mark.parametrize(
    ("argv", "parsed"),
    [
        (
            ["capture", "--target", "main", "--allow-removal", "a b", "--allow-removal", "c"],
            {"command": "capture", "target": "main", "allow_removal": ["a b", "c"]},
        ),
        (["drift", "--target", "main"], {"command": "drift", "target": "main"}),
        (
            [
                "load",
                "--target",
                "m",
                "--yes-live",
                "m",
                "--destroy",
                "table/a b",
                "--activate",
                "w",
            ],
            {
                "command": "load",
                "target": "m",
                "yes_live": "m",
                "destroy": ["table/a b"],
                "activate": ["w"],
            },
        ),
        (["demo", "--target", "main"], {"command": "demo", "target": "main"}),
    ],
    ids=["capture", "drift", "load", "demo"],
)
def test_each_command_takes_the_options_it_took(argv, parsed):
    """INV-3: the command line of the four commands, as literal values."""
    assert vars(cli._arguments(argv)) == parsed


@pytest.mark.parametrize(
    "argv",
    [
        ["drift", "--target", "main", "--yes-live", "main"],
        ["capture", "--target", "m", "--destroy"],
    ],
    ids=["drift takes no consent", "capture destroys nothing"],
)
def test_an_option_of_another_command_is_a_usage_error(argv, capsys):
    """INV-3: a consent flag is read by `load` alone; elsewhere the parser exits 2."""
    with pytest.raises(SystemExit) as stopped:
        cli._arguments(argv)

    assert stopped.value.code == 2
    assert "unrecognized arguments" in capsys.readouterr().err


# -- D-22: `Refused` is `RefusedError` under its old name ----------------------------------------


class _Stricter(models.Refused):
    """A refusal a caller defines on top of the package's, by the old name."""


def test_every_module_refuses_with_the_one_class():
    """Probe of D-22: an `except Refused` of any module catches what any other module raises."""
    modules = (models, secrets, services, demo, cli, appsmith, n8n, nocodb)

    assert {module.Refused for module in modules} == {models.RefusedError}


@pytest.mark.parametrize(
    "error",
    [models.Refused("no,\n  thanks"), _Stricter("no,\n  thanks")],
    ids=["alias", "subclass"],
)
def test_a_refusal_exits_1_and_prints_its_text_without_the_name_of_its_class(
    error, tmp_path, monkeypatch, capsys
):
    """Probe of D-22: the renamed class reaches no output; a subclass is still a refusal, not exit 2."""
    (tmp_path / "platform").mkdir()
    (tmp_path / "platform/platform.toml").write_text('[[target]]\nname = "main"\n')
    monkeypatch.chdir(tmp_path)

    def build(target):
        raise error

    code = cli.main(["drift", "--target", "main"], build=build, gate=fake_gate())

    assert (code, *capsys.readouterr()) == (1, "", "no, thanks\n")


def test_a_refusal_survives_a_copy_and_a_pickle():
    """Probe of D-22: the alias is found again by the name the pickle holds."""
    refused = models.Refused("no thanks")

    again = [copy.copy(refused), pickle.loads(pickle.dumps(refused))]

    assert [(type(item), item.args) for item in again] == [(models.Refused, ("no thanks",))] * 2


def test_a_refusal_pickled_under_the_old_name_still_loads():
    """Probe of D-22: a pickle written before the rename names `Refused`, which is still there."""
    new = pickle.dumps(models.RefusedError("kept"), protocol=0)
    old = new.replace(b"\nRefusedError\n", b"\nRefused\n")

    loaded = pickle.loads(old)

    assert old != new
    assert (type(loaded), loaded.args) == (models.RefusedError, ("kept",))


# -- D-23: the secret gate, in each place it looks ------------------------------------------------


@pytest.mark.parametrize(
    ("data", "path", "where"),
    [
        (
            {"schema": {"__root_schema__": {"children": {"password": SECRET}}}},
            APPLICATION,
            "schema.__root_schema__.children.password",
        ),
        (
            {"schema": {"children": {"password": {"label": SECRET}}}},
            APPLICATION,
            "schema.children.password.label",
        ),
        (
            {"schema": {"__root_schema__": {"password": {"label": SECRET}}}},
            APPLICATION,
            "schema.__root_schema__.password.label",
        ),
        ({"columnNameMap": {"token": SECRET}}, APPLICATION, "columnNameMap.token"),
        (
            {"headers": [{"name": "Authorization", "value": {"raw": SECRET}}]},
            WORKFLOW,
            "headers.0.value.raw",
        ),
    ],
    ids=[
        "a text where a form holds its fields",
        "children outside a form's schema",
        "a form's schema but not its children",
        "a column map outside a widget",
        "an object as a header's value",
    ],
)
def test_the_gate_refuses_a_literal_beside_each_key_that_lifts_a_name(data, path, where):
    """Probe of D-23: `__root_schema__`, `children`, `dsl`, `columnNameMap`, `value` lift nothing more."""
    assert refusal(data, path) == f"{REFUSED_GATE}{path}: {LITERAL}{where}"


@pytest.mark.parametrize(
    ("value", "path"),
    [
        ("{{", WORKFLOW),
        ("={{", WORKFLOW),
        ("{ $env.TOKEN }", WORKFLOW),
        ("={ $env.TOKEN }", APPLICATION),
        ("}}{{", WORKFLOW),
    ],
    ids=["never closed", "never closed after =", "one brace", "one brace after =", "closed first"],
)
def test_a_text_that_only_looks_like_an_expression_is_refused(value, path):
    """Probe of D-23: only a closed `{{ … }}` is an expression; `=` alone lifts nothing in Appsmith."""
    assert refusal({"token": value}, path) == f"{REFUSED_GATE}{path}: {LITERAL}token"


@pytest.mark.parametrize(
    ("data", "path"),
    [
        ({"token": "={ $env.TOKEN }"}, WORKFLOW),
        ({"token": "{{ a }}{{ b }}"}, APPLICATION),
        ({"headers": [{"name": "Authorization", "Value": SECRET}]}, WORKFLOW),
        ({"headers": [{"name": "Accept", "value": SECRET}]}, WORKFLOW),
        ({"dsl": {"columnNameMap": {"token": SECRET}}}, APPLICATION),
    ],
    ids=[
        "= with one brace in n8n",
        "two expressions",
        "Value is not value",
        "a header with a plain name",
        "a column map holds text by name",
    ],
)
def test_a_near_miss_of_the_gate_passes_as_it_did(data, path):
    """Probe of D-23: what the gate let pass before the cleaning, it lets pass."""
    assert check(data, path) is None


_WRAPPERS = st.lists(
    st.one_of(st.none(), st.sampled_from(["a", "nodes", "parameters", "options"])), max_size=6
)
_FOLDERS = st.sampled_from([WORKFLOW, SCHEMA, APPLICATION])
_SECRET_NAMES = st.sampled_from(["password", "apiKey", "Authorization", "xc-token", "Cookie"])


def _wrapped(data, wrappers):
    """`data` inside lists (None) and objects under keys no rule knows; and the key path to it."""
    keys = []
    for key in wrappers:
        data = [data] if key is None else {key: data}
        keys.insert(0, "0" if key is None else key)
    return data, keys


@settings(max_examples=200, deadline=None, derandomize=True)
@given(wrappers=_WRAPPERS, path=_FOLDERS, name=_SECRET_NAMES)
def test_a_secret_stays_refused_however_deep_it_is_wrapped(wrappers, path, name):
    """Probe of D-23: no nesting in lists and plainly named objects hides a literal; the value is never shown."""
    data, keys = _wrapped({name: SECRET}, wrappers)

    assert refusal(data, path).endswith(f"{LITERAL}{'.'.join([*keys, name])}")


@settings(max_examples=200, deadline=None, derandomize=True)
@given(wrappers=_WRAPPERS, path=_FOLDERS, name=_SECRET_NAMES)
def test_an_expression_stays_allowed_however_deep_it_is_wrapped(wrappers, path, name):
    """Probe of D-23: the same nesting refuses nothing the gate allows flat."""
    data, _ = _wrapped({name: "Bearer {{ secrets.token }}"}, wrappers)

    assert check(data, path) is None


# -- D-23: the refusals of a load -----------------------------------------------------------------


@pytest.fixture
def world(tmp_path):
    return Loading(tmp_path / "repo").captured()


@pytest.mark.parametrize("yes", ["Main", "main ", ""], ids=["other case", "padded", "empty"])
def test_a_consent_that_is_not_the_exact_name_of_the_live_target_is_refused(world, yes):
    """Probe of D-23: `--yes-live` is compared whole, and an empty one is no consent."""
    world.change()

    message = world.refused(ANY, yes_live=yes)

    assert message == "main is live; after the person's yes, repeat with --yes-live main"


def test_a_kind_that_is_not_exactly_test_is_live(world):
    """Probe of D-23: only the kind `test` loads without the person's yes."""
    world.target = models.Target("main", "Test", world.target.platforms)

    message = world.refused(ANY, yes_live=None)

    assert message == "main is live; after the person's yes, repeat with --yes-live main"


def test_a_removal_named_almost_right_is_still_refused(world):
    """Probe of D-23: `--destroy` lifts a removal only by its exact name."""
    (world.root / "platform" / WORKFLOW).unlink()
    commit(world.root)

    message = world.refused(
        ANY, destroy={"Workflow/record-loan", "workflow/record-loan ", "record-loan"}
    )

    assert message == (
        "the load removes structure; after the person confirms, name each: "
        "--destroy workflow/record-loan"
    )


def test_a_removal_whose_name_holds_a_space_is_quoted_in_the_flag_to_repeat(world):
    """Probe of D-23: the refusal prints each flag so that a shell passes the name whole."""
    world.n8n.on("main").objects["workflows/My Loan.json"] = {"name": "My Loan"}
    world.captured()
    for name in ("My Loan", "record-loan"):
        (world.root / "platform/n8n/workflows" / f"{name}.json").unlink()
    commit(world.root)

    message = world.refused(ANY)

    assert message == (
        "the load removes structure; after the person confirms, name each: "
        "--destroy 'workflow/My Loan' --destroy workflow/record-loan"
    )


def test_the_refusals_of_a_load_come_in_their_order_when_all_hold_at_once(world):
    """Probe of D-23: uncaptured, uncommitted, live, removal, connection; each before the next."""
    (world.root / "platform" / WORKFLOW).unlink()
    (world.root / "platform/connections.md").write_bytes(
        connections_table(("nocodb", "mail", "smtp"))
    )
    commit(world.root)
    unknown = {"nothing-like-it"}
    world.n8n.on("main").objects[LOAN]["nodes"] = 9
    (world.root / "platform/limits.md").write_text("not committed\n")

    said = [world.refused(ANY, yes_live=None, activate=unknown)]
    world.n8n.on("main").objects[LOAN]["nodes"] = 1
    said.append(world.refused(ANY, yes_live=None, activate=unknown))
    (world.root / "platform/limits.md").unlink()
    said.append(world.refused(ANY, yes_live=None, activate=unknown))
    said.append(world.refused(ANY, activate=unknown))
    said.append(world.refused(ANY, activate=unknown, destroy={"workflow/record-loan"}))

    assert said == [
        "the target main holds changes git has not captured; capture and commit first",
        "uncommitted changes in platform/: limits.md; commit first",
        "main is live; after the person's yes, repeat with --yes-live main",
        "the load removes structure; after the person confirms, name each: "
        "--destroy workflow/record-loan",
        "create these connections on main first: mail (smtp, nocodb)",
    ]


# -- NocoDB: removals -----------------------------------------------------------------------------


def _state(table="T/1"):
    """What a target holds: a table with two columns and a second table, in the base `b`."""
    columns = [{"title": "Due", "uidt": "Date"}, {"title": "Kept", "uidt": "Number"}]
    tables = {
        table: {"columns": columns, "views": {}},
        "Gone": {"columns": [], "views": {}},
    }
    return {"b": {"id": "p1", "tables": tables}}


def _files(table="T/1", kept="Number", gone=True):
    """The committed tables of `b`: without the column `Due`, and with `Gone` only when asked."""
    files = {table: {"columns": [{"title": "Kept", "uidt": kept}], "views": {}}}
    if not gone:
        files["Gone"] = {"columns": [], "views": {}}
    return {"b": files}


@pytest.mark.parametrize(
    ("wanted", "message"),
    [
        (
            _files(kept="LongText"),
            "the tool cannot change the type of the column b/T/1/Kept, it could lose the "
            "column's data: change it on screen, then capture",
        ),
        (
            _files(),
            "the tool cannot remove the table b/Gone, it could lose data: "
            "remove it on screen, then capture",
        ),
        (
            _files(gone=False),
            "the tool cannot remove or replace the field 'Due', a name on its path holds '/': "
            "change it on screen, then capture",
        ),
    ],
    ids=["a type change first", "then a table", "then a slash on the path"],
)
def test_the_refusals_of_a_removal_come_in_their_order(wanted, message):
    """Probe of D-23: of three refusals that hold at once the first is said, in the words it had."""
    with pytest.raises(models.Refused) as refused:
        nocodb._removals(_state(), wanted)

    assert str(refused.value) == message


def test_a_removal_with_no_slash_on_its_path_is_named_for_the_person_to_confirm():
    """Probe of D-23: the near-miss of the three refusals is a removal `--destroy` can name."""
    removals = nocodb._removals(_state("T"), _files("T", gone=False))

    assert removals == {"field/b/T/Due"}


def test_a_named_view_removal_deletes_that_view_and_no_column():
    """Probe of D-22 (4): a view named by `--destroy` goes by its own id, never as a column."""
    fake = nocodb_tests.fixture()
    captured = nocodb_tests.tool(fake).export(nocodb_tests.target())
    wanted = nocodb_tests.edited(captured, lambda tables: tables["Loans"]["views"].pop("New loan"))
    view = fake.view("Loans", "New loan")["id"]

    report = nocodb_tests.apply(fake, wanted, {"view/equipment/Loans/New loan"})

    deleted = [path.rsplit("/", 2)[-2:] for method, path, _ in fake.writes if method == "DELETE"]
    assert deleted == [["views", view]]
    assert "removed view/equipment/Loans/New loan" in report.applied


def _belongs_to_side_first(tables):
    """A new link whose belongs-to side is in `Items`, the table a load reaches first."""
    tables["Items"]["columns"].append(
        {
            "title": "Lender",
            "uidt": "LinkToAnotherRecord",
            "link": {"type": "bt", "to": "Loans", "other": "Kit"},
        }
    )
    tables["Loans"]["columns"].append(
        {"title": "Kit", "uidt": "Links", "link": {"type": "hm", "to": "Items", "other": "Lender"}}
    )


def test_a_link_met_from_its_belongs_to_side_is_made_from_the_has_many_side():
    """Probe of D-22 (4): the link is made on `Loans`, so each side keeps the type its file gives."""
    fake = nocodb_tests.fixture()
    captured = nocodb_tests.tool(fake).export(nocodb_tests.target())

    nocodb_tests.apply(fake, nocodb_tests.edited(captured, _belongs_to_side_first))

    tables = nocodb_tests.schema(nocodb_tests.tool(fake).export(nocodb_tests.target()))["bases"][
        "equipment"
    ]["tables"]
    links = [
        nocodb_tests.column_of(tables, "Items", "Lender")["link"],
        nocodb_tests.column_of(tables, "Loans", "Kit")["link"],
    ]
    assert links == [
        {"type": "bt", "to": "Loans", "other": "Kit"},
        {"type": "hm", "to": "Items", "other": "Lender"},
    ]


def test_a_name_that_would_end_a_placeholder_is_refused():
    """A table named with `}` cannot be written as `${nocodb.table:…}`; the words are those it had."""
    fake = nocodb_tests.fixture()
    fake.table("Loans")["title"] = "a}b"

    with pytest.raises(models.PlatformError) as refused:
        nocodb_tests.tool(fake).references(nocodb_tests.target())

    assert str(refused.value) == "the name 'a}b' holds '/' or '}': rename it in NocoDB"


# -- Appsmith: names, sign-in and the XSRF cookie -------------------------------------------------


@pytest.mark.parametrize("name", ["a/b", "a\\b"], ids=["slash", "backslash"])
def test_an_application_name_that_cannot_be_a_file_name_is_refused_on_export(name):
    """Probe of D-23: a name holding `/` or a backslash never becomes a path under `appsmith/`."""
    fake = appsmith_tests.FakeAppsmith(appsmith_tests.named(name))

    with pytest.raises(models.PlatformError) as refused:
        appsmith_tests.exported(fake)

    assert str(refused.value) == (
        f"the application name {name!r} cannot be a file name: rename it in Appsmith"
    )


class _SignIn(appsmith_tests.FakeAppsmith):
    """The fake instance, with the answer to the sign-in and the cookies of the first call chosen."""

    def __init__(self, code=302, location="/applications", cookies=()):
        super().__init__()
        self.code, self.location, self.cookies = code, location, cookies
        self.jar = None
        self.sent = []  # the headers of every request

    def opener(self, url, jar):
        self.jar = jar
        return self

    def open(self, request, timeout=None):
        path = urllib.parse.urlsplit(request.full_url).path
        self.sent.append({key.lower(): value for key, value in request.header_items()})
        if path == "/api/v1/users/me":
            for name in self.cookies:
                self.jar.set_cookie(present_tests._cookie(name, "token-value"))
        if path != "/api/v1/login":
            return super().open(request, timeout)
        self.signed_in = True
        headers = email.message.Message()
        if self.location is not None:
            headers["Location"] = self.location
        raise urllib.error.HTTPError(request.full_url, self.code, "x", headers, io.BytesIO(b""))


@pytest.mark.parametrize(
    ("fake", "message"),
    [
        (_SignIn(code=303), "Appsmith POST /api/v1/login: HTTP 303"),
        (
            _SignIn(location=None),
            "Appsmith refused the sign-in: check APPSMITH_EMAIL and APPSMITH_PASSWORD",
        ),
        (
            _SignIn(location="/applications?next=%2Ferror"),
            "Appsmith refused the sign-in: check APPSMITH_EMAIL and APPSMITH_PASSWORD",
        ),
    ],
    ids=["another redirect than 302", "a 302 to nowhere", "error anywhere in the query"],
)
def test_a_sign_in_that_is_not_a_302_to_a_page_without_error_is_refused(fake, message):
    """The sign-in holds only on status 302 with an address whose query does not say `error`."""
    with pytest.raises(models.PlatformError) as refused:
        appsmith_tests.tool(fake).version(appsmith_tests.target())

    assert str(refused.value) == message


def test_the_word_error_in_the_path_of_the_sign_in_address_is_no_refusal():
    """The near-miss of the sign-in check: only the query of the address is read, as before."""
    fake = _SignIn(location="/error")

    assert appsmith_tests.tool(fake).version(appsmith_tests.target()) == "v2.8.3"


def test_a_cookie_named_almost_like_the_xsrf_one_is_not_sent_back():
    """Only the cookie `XSRF-TOKEN`, in that case and whole, becomes the header."""
    fake = _SignIn(cookies=("xsrf-token", "XSRF-TOKEN-OLD", "X-XSRF-TOKEN"))

    appsmith_tests.tool(fake).version(appsmith_tests.target())

    assert [headers.get("x-xsrf-token") for headers in fake.sent] == [None, None, None]


class _NeverAsked(appsmith_tests.Ids):
    """A source of NocoDB's ids that fails the test when it is asked."""

    def references(self, target):
        raise AssertionError("NocoDB was asked for its ids")


def test_appsmith_asks_nocodb_for_no_id_on_a_target_without_it():
    """The ids are read only where the target names `nocodb`, in that spelling."""
    platform = appsmith_tests.target().platforms["appsmith"]
    target = models.Target("test", "test", {"appsmith": platform, "NocoDB": platform})
    fake = appsmith_tests.FakeAppsmith(appsmith_tests.saved())
    tool = appsmith.AppsmithTool(
        _NeverAsked({}), environ=appsmith_tests.ENV, opener_factory=fake.opener
    )

    assert sorted(tool.export(target).files) == [APPLICATION, "connections.md"]


# -- n8n: statuses, bodies and the rows it owns ---------------------------------------------------


@pytest.fixture
def n8n_key(monkeypatch):
    monkeypatch.setenv("N8N_API_KEY", "key-of-the-test")


def _n8n_answering(status, raw, sent=None):
    def request(method, url, headers, body):
        if sent is not None:
            sent.append((method, body))
        return status, raw

    return n8n.N8nTool(n8n_tests.NocoDB(), request=request)


def test_the_last_status_below_300_is_an_answer_that_is_read(n8n_key):
    """The limit of n8n's refusal, from below: 299 is read as JSON."""
    tool = _n8n_answering(299, b'{"data": []}')

    assert tool._call(n8n_tests.target(), "GET", "workflows?limit=1") == (299, {"data": []})


def test_status_300_is_refused_and_its_body_is_not_shown(n8n_key):
    """The limit of n8n's refusal, from above: 300 is refused, without the answer or the query."""
    tool = _n8n_answering(300, SECRET.encode())

    with pytest.raises(models.PlatformError) as refused:
        tool._call(n8n_tests.target(), "GET", "workflows?limit=1")

    assert str(refused.value) == "n8n answered 300 to GET workflows"


def test_only_a_post_carries_the_empty_json_body(n8n_key):
    """`POST` in that spelling sends `{}`; no other method sends a body."""
    sent = []
    tool = _n8n_answering(200, b"{}", sent)

    for method in ("POST", "DELETE", "GET", "post"):
        tool._call(n8n_tests.target(), method, "workflows/1")

    assert sent == [("POST", b"{}"), ("DELETE", None), ("GET", None), ("post", None)]


def test_n8n_asks_only_for_the_connections_listed_as_its_own(n8n_key):
    """A row of another platform, or of `N8N` in another case, is not a credential n8n must hold."""
    table = connections_table(("n8n", "mail", "smtp"), ("nocodb", "db", "pg"), ("N8N", "x", "y"))
    tool = n8n_tests.tool(n8n_tests.FakeN8n(credentials=[]))

    with pytest.raises(models.Refused) as refused:
        tool.destructive(n8n_tests.target(), models.Snapshot({"connections.md": table}))

    assert str(refused.value) == (
        "create these connections in n8n on test, then load again: mail (smtp)"
    )


def test_n8n_asks_nocodb_for_no_id_on_a_target_without_it(n8n_key):
    """The ids are read only where the target names `nocodb`, in that spelling."""
    platform = n8n_tests.target().platforms["n8n"]
    target = models.Target("test", "test", {"n8n": platform, "NocoDB": platform})
    fake = n8n_tests.FakeN8n([n8n_tests.CLI_EXPORT])
    tool = n8n.N8nTool(_NeverAsked({}), request=fake.request, run=fake.run)

    assert sorted(tool.export(target).files) == [
        "connections.md",
        "n8n/active.json",
        n8n_tests.WORKFLOW_FILE,
    ]
