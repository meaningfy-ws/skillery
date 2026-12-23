"""Hand-written copies on the bundle pages stay equal to the files they are copied from."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SALES = "skills/sales-operations"


def _text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def test_sales_setup_page_carries_the_configuration_keys_and_both_examples():
    page = _text("docs/bundles/meaningfy-sales/sales-agent.md")
    keys = [line for line in _text(f"{SALES}/references/configuration.md").splitlines() if line.startswith("| `")]
    assert keys and all(line in page for line in keys)
    for asset in ("sales-config.example.yaml", "offer-catalogue.example.md"):
        assert _text(f"{SALES}/assets/{asset}") in page, asset


def test_the_openspec_install_commands_name_the_pinned_version():
    pin = _text("openspec/openspec-version.txt").strip()
    for path in ("dependencies.yaml", "docs/bundles/meaningfy-building/README.md"):
        found = re.findall(r"npm i -g @fission-ai/openspec(\S*?)[`\n]", _text(path))
        assert found and set(found) == {f"@{pin}"}, path
