"""Each `platform_state` port's implementations pass that port's contract suite
(own-code-shipped-scripts D-6, INV-4): the real adapters on the fake servers their own tests
build, and the fake the service tests use. No live system is called."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills/platform-realisation/scripts"))
sys.path.insert(0, str(Path(__file__).parent))

import test_platform_adapter_appsmith as appsmith_tests
import test_platform_adapter_n8n as n8n_tests
import test_platform_adapter_nocodb as nocodb_tests
import test_platform_state_secrets as secrets_tests
from platform_contracts import (
    PlatformToolContract,
    ReferenceSourceContract,
    RowStoreContract,
    ScannerContract,
)
from platform_fake import FakeTool, _NoScanner
from platform_state import models, secrets
from test_platform_state_demo import FakeRows

# --- PlatformTool ---


class TestNocodbTool(PlatformToolContract):
    @pytest.fixture
    def server(self):
        return nocodb_tests.fixture()

    @pytest.fixture
    def tool(self, server):
        return nocodb_tests.tool(server)

    @pytest.fixture
    def target(self):
        return nocodb_tests.target()

    @pytest.fixture
    def smaller(self, tool, target):
        return nocodb_tests.edited(tool.export(target), nocodb_tests.removed_column)

    @pytest.fixture
    def ids(self, server, target):
        held = (*server.bases, *server.tables, *server.columns, *server.views)
        return (*held, target.platforms["nocodb"].url)

    @pytest.fixture
    def broken_tool(self):
        return nocodb_tests.tool(nocodb_tests.FakeNocoDB(), {"NOCODB_TOKEN": "wrong"})


class TestAppsmithTool(PlatformToolContract):
    @pytest.fixture
    def tool(self):
        server = appsmith_tests.FakeAppsmith(appsmith_tests.saved(), appsmith_tests.named("stock"))
        return appsmith_tests.tool(server)

    @pytest.fixture
    def target(self):
        return appsmith_tests.target()

    @pytest.fixture
    def smaller(self):
        return appsmith_tests.snapshot_of_a()

    @pytest.fixture
    def ids(self, target):
        return (*appsmith_tests.A_IDS.values(), target.platforms["n8n"].internal_url)

    @pytest.fixture
    def broken_tool(self):
        wrong = {**appsmith_tests.ENV, "APPSMITH_PASSWORD": "guess-1234"}
        return appsmith_tests.tool(appsmith_tests.FakeAppsmith(), environ=wrong)


class TestN8nTool(PlatformToolContract):
    @pytest.fixture(autouse=True)
    def api_key(self, monkeypatch):
        monkeypatch.setenv("N8N_API_KEY", "key-of-the-test")

    @pytest.fixture
    def tool(self):
        old = n8n_tests.workflow("old", "o")
        return n8n_tests.tool(n8n_tests.FakeN8n([n8n_tests.CLI_EXPORT, old]))

    @pytest.fixture
    def target(self):
        return n8n_tests.target()

    @pytest.fixture
    def smaller(self):
        return n8n_tests.exported()

    @pytest.fixture
    def ids(self, target):
        return (
            *n8n_tests.A_IDS.values(),
            *n8n_tests.NocoDB().values.values(),
            target.platforms["n8n"].internal_url,
        )

    @pytest.fixture
    def broken_tool(self, monkeypatch):
        monkeypatch.setenv("N8N_API_KEY", "wrong")
        return n8n_tests.tool(n8n_tests.FakeN8n())


class TestFakeTool(PlatformToolContract):
    @pytest.fixture
    def tool(self):
        fake = FakeTool("n8n")
        fake.on("test").objects = {
            "workflows/record-loan.json": {"name": "record-loan"},
            "workflows/old.json": {"name": "old"},
        }
        return fake

    @pytest.fixture
    def target(self):
        return models.Target("test", "test")

    @pytest.fixture
    def smaller(self, target):
        kept = FakeTool("n8n")
        kept.on("test").objects = {"workflows/record-loan.json": {"name": "record-loan"}}
        return kept.export(target)

    @pytest.fixture
    def ids(self):
        # D-6: `FakeTool` keeps the data a test gives it and has no id or address of its own.
        pytest.skip("D-6: FakeTool holds no id and no address")

    @pytest.fixture
    def broken_tool(self):
        # D-6: `FakeTool.version` answers always; it has no way to be unreachable.
        pytest.skip("D-6: FakeTool.version cannot fail")


class _WrongKindTool:
    def export(self, target):
        return {"n8n/workflows/a.json": b"{}\n"}  # a mapping where the port promises a Snapshot


@pytest.mark.xfail(strict=True, raises=AssertionError)
def test_the_tool_suite_fails_a_tool_that_returns_the_wrong_kind():
    PlatformToolContract().test_export_returns_a_snapshot(_WrongKindTool(), models.Target("test"))


# --- ReferenceSource ---


class TestNocodbToolReferenceSource(ReferenceSourceContract):
    @pytest.fixture
    def server(self):
        return nocodb_tests.fixture()

    @pytest.fixture
    def source(self, server):
        return nocodb_tests.tool(server)

    @pytest.fixture
    def target(self):
        return nocodb_tests.target()

    @pytest.fixture
    def added(self, source, server):
        server.add_base("archive")
        return "nocodb.base:archive"


class TestIds(ReferenceSourceContract):
    @pytest.fixture
    def source(self):
        return appsmith_tests.Ids(dict(appsmith_tests.A_IDS))

    @pytest.fixture
    def target(self):
        return appsmith_tests.target()

    @pytest.fixture
    def added(self, source):
        source.values["nocodb.base:archive"] = "pArchive0000001"
        return "nocodb.base:archive"


class TestNocoDB(ReferenceSourceContract):
    @pytest.fixture
    def source(self):
        return n8n_tests.NocoDB()

    @pytest.fixture
    def target(self):
        return n8n_tests.target()

    @pytest.fixture
    def added(self, source):
        source.values["nocodb.base:archive"] = "pArchive0000001"
        return "nocodb.base:archive"


class _WrongKindSource:
    def references(self, target):
        return [("nocodb.url", "http://nocodb:8080")]  # pairs where the port promises a mapping


@pytest.mark.xfail(strict=True, raises=AssertionError)
def test_the_source_suite_fails_a_source_that_returns_the_wrong_kind():
    ReferenceSourceContract().test_references_returns_a_mapping_of_text_to_text(
        _WrongKindSource(), models.Target("test")
    )


# --- RowStore ---


class TestNocodbToolRowStore(RowStoreContract):
    @pytest.fixture
    def store(self):
        return nocodb_tests.tool(nocodb_tests.fixture())

    @pytest.fixture
    def target(self):
        return nocodb_tests.target()


class TestFakeRows(RowStoreContract):
    @pytest.fixture
    def store(self):
        return FakeRows()

    @pytest.fixture
    def target(self):
        return models.Target("test", "test")


class _WrongKindStore:
    def insert_missing(self, target, table, key, rows):
        return list(rows)  # the rows where the port promises how many


@pytest.mark.xfail(strict=True, raises=AssertionError)
def test_the_store_suite_fails_a_store_that_returns_the_wrong_kind():
    RowStoreContract().test_insert_missing_returns_a_number(
        _WrongKindStore(), models.Target("test")
    )


# --- Scanner ---


@secrets_tests.needs_gitleaks
class TestGitleaks(ScannerContract):
    @pytest.fixture
    def scanner(self):
        return secrets.Gitleaks()

    @pytest.fixture
    def unable(self, monkeypatch, tmp_path):
        monkeypatch.setenv("PATH", str(tmp_path))
        return secrets.Gitleaks()

    @pytest.fixture
    def secret(self):
        return f"const a = '{secrets_tests.TOKEN}'"


class TestNoScanner(ScannerContract):
    @pytest.fixture
    def scanner(self):
        return _NoScanner()

    @pytest.fixture
    def unable(self):
        return _NoScanner(models.PlatformError("gitleaks is not installed"))

    @pytest.fixture
    def finding(self):
        # D-6: `_NoScanner` finds nothing, so it has no way to refuse a folder.
        pytest.skip("D-6: _NoScanner finds nothing")


class TestScanner(ScannerContract):
    @pytest.fixture
    def scanner(self):
        return secrets_tests.Scanner()

    @pytest.fixture
    def unable(self):
        # D-6: `Scanner.require` passes always; it has no way to be unable to run.
        pytest.skip("D-6: the test Scanner can always run")

    @pytest.fixture
    def secret(self):
        return secrets_tests.TOKEN

    @pytest.fixture
    def finding(self):
        return secrets_tests.Scanner(models.Refused("gitleaks: a.json"))


class _WrongKindScanner:
    def scan(self, folder):
        return []  # a list of findings where the port promises nothing and raises on a secret


@pytest.mark.xfail(strict=True, raises=AssertionError)
def test_the_scanner_suite_fails_a_scanner_that_returns_the_wrong_kind(tmp_path):
    ScannerContract().test_scan_of_a_clean_folder_returns_nothing(_WrongKindScanner(), tmp_path)
