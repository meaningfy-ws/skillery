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
from platform_contracts import PlatformToolContract
from platform_fake import FakeTool
from platform_state import models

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
