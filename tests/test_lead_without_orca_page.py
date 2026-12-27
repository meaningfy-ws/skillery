"""The page for the lead without Orca (orca-optional-lead D-5, D-7, DEC-3, DEC-4, DEC-7)."""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs/modules/ROOT"
PAGE = DOCS / "pages/development/lead-without-orca.adoc"
RENDERER = ROOT / "skills/epic-delivery/scripts/lead-automation.py"


def _block(language: str, holding: str) -> str:
    blocks = re.findall(
        rf"\[,{language}\]\n----\n(.*?)\n----", PAGE.read_text(encoding="utf-8"), re.DOTALL
    )
    return next(b for b in blocks if holding in b)


def test_the_list_names_commands_and_never_the_whole_shell():
    allow = json.loads(_block("json", "permissions"))["permissions"]["allow"]
    assert {"Bash(git *)", "Bash(gh pr *)", "Bash(make *)", "Bash(SCRIPTS_DIR/*)"} <= set(allow)
    assert not {"Bash", "Bash(*)", "Bash(sh *)", "Bash(bash *)"} & set(allow)


def test_no_command_turns_permissions_off():
    text = PAGE.read_text(encoding="utf-8")
    assert "--permission-mode dontAsk" in text
    assert not re.search(r"dangerously|bypassPermissions", text)


def test_the_print_command_uses_flags_the_renderer_has():
    needed = {"--form", "--repo-path", "--github", "--scripts-dir", "--save-as", "--harness-cmd"}
    command, source = _block("sh", "--form cron"), RENDERER.read_text(encoding="utf-8")
    assert all(f"{flag} " in command and f'"{flag}"' in source for flag in needed)


def test_each_orca_page_says_under_its_title_that_it_is_optional():
    for name in ("orca-bot", "orca-bot-guide", "orca-bot-new-project"):
        lead = (
            (DOCS / f"pages/development/{name}.adoc").read_text(encoding="utf-8").split("\n\n")[1]
        )
        assert "optional" in lead, name
        assert "xref:development/lead-without-orca.adoc[" in lead, name


def test_the_readme_marks_the_bot_rows_optional_and_lists_the_page():
    rows = [
        r
        for r in (ROOT / "README.md").read_text(encoding="utf-8").splitlines()
        if r.startswith("| ")
    ]
    assert any("development/lead-without-orca.adoc" in r for r in rows)
    bot = [r for r in rows if "development/orca-bot" in r]
    assert bot
    assert all("optional" in r for r in bot)


def test_the_page_is_in_the_navigation_and_the_index():
    assert "xref:development/lead-without-orca.adoc[]" in (DOCS / "nav.adoc").read_text(
        encoding="utf-8"
    )
    index = (DOCS / "pages/development/index.adoc").read_text(encoding="utf-8")
    assert "| `docs/modules/ROOT/pages/development/lead-without-orca.adoc`" in index
