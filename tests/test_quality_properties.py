"""Property tests of the quality templates (D-18). Stage 3: check_contracts.py (D-11)."""
import importlib.util
from pathlib import Path

import pytest

pytest.importorskip("hypothesis")
from hypothesis import HealthCheck, given, settings, strategies as st  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills/project-setup/assets/templates/quality/check_contracts.py"
_spec = importlib.util.spec_from_file_location("check_contracts_props", SCRIPT)
cc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cc)

HEAD = "[importlinter]\nroot_package = mypkg\n\n"
LAYERS = ("[importlinter:contract:layers]\nname = Layers\ntype = layers\ncontainers = mypkg\n"
          "exhaustive = true\nlayers =\n    (services)\n    (models)\n")
NAME = st.from_regex(r"[a-z]{1,8}", fullmatch=True)
ENTRY = st.builds(lambda a, b: f"mypkg.{a} -> mypkg.{b}", NAME, NAME)
DECISION_ID = st.builds(lambda p, n: f"{p}-{n}", st.sampled_from(["DEC", "D", "ADR"]), st.integers(0, 9999))
GOOD_COMMENT = st.builds(lambda mark, pre, d, post: f"    {mark} {pre} {d} {post}",
                         st.sampled_from([";", "#"]), st.sampled_from(["", "see"]), DECISION_ID,
                         st.sampled_from(["", "bridge"]))
# Texts that look like a decision id but are not one: no word boundary or no digits.
BAD_ID = st.sampled_from(["ADD-3", "DEC-", "D-x", "dec-3", "DEC-1x", "XADR-2", "D3", "DEC_3", "legacy"])


def run(text, tmp_path, name="il"):
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return cc.main([str(path)])


# R2: every entry preceded directly by a decision comment passes; the result is order-independent.
@settings(max_examples=60, deadline=None)
@given(st.lists(st.tuples(GOOD_COMMENT, ENTRY), max_size=6), st.sampled_from(["ignore_imports", "exhaustive_ignores"]))
def test_r2_every_entry_with_a_decision_comment_is_clean(pairs, key):
    body = "".join(f"{c}\n    {e}\n" for c, e in pairs)
    text = HEAD + LAYERS + (f"{key} =\n{body}" if pairs else "")
    assert cc.problems("f", text.splitlines()) == []


# R2: exactly the uncommented entries fail, each reported at its own line as file:line: entry: reason.
@settings(max_examples=80, deadline=None)
@given(st.lists(st.tuples(st.booleans(), ENTRY), min_size=1, max_size=6), BAD_ID)
def test_r2_exactly_the_uncommented_entries_fail_at_their_lines(items, bad):
    lines = (HEAD + LAYERS).splitlines() + ["ignore_imports ="]
    expected = []
    for good, entry in items:
        lines.append("    ; DEC-5 reason" if good else f"    ; {bad} reason")
        lines.append(f"    {entry}")
        if not good:
            expected.append(f"f:{len(lines)}: {entry}: no decision comment on the line above")
    assert cc.problems("f", lines) == expected


# R2: a blank line or another entry between the comment and the entry breaks the "directly above" rule.
@settings(max_examples=40, deadline=None)
@given(ENTRY, ENTRY, st.sampled_from(["", "   ", "\t"]))
def test_r2_gap_or_shared_comment_fails(first, second, gap):
    lines = (HEAD + LAYERS).splitlines() + ["ignore_imports =", "    ; ADR-1 why", gap, f"    {first}", f"    {second}"]
    out = cc.problems("f", lines)
    assert len(out) == 2 and out[0].startswith(f"f:{len(lines) - 1}:") and out[1].startswith(f"f:{len(lines)}:")


# R2: the single-line form `key = value` is an entry too, checked against the line above the key.
@settings(max_examples=30, deadline=None)
@given(ENTRY, st.booleans())
def test_r2_value_on_the_key_line(entry, commented):
    above = "; D-9 reason\n" if commented else ""
    text = HEAD + LAYERS + f"{above}ignore_imports = {entry}\n"
    assert (cc.problems("f", text.splitlines()) == []) is commented


# R2: exit code is 0 iff no problems, 1 otherwise, and failures are printed as lines of the same shape.
@settings(max_examples=30, deadline=None, suppress_health_check=[HealthCheck.function_scoped_fixture])
@given(items=st.lists(st.tuples(st.booleans(), ENTRY), max_size=4))
def test_r2_exit_code_and_output_shape(items, tmp_path_factory, capsys):
    tmp_path = tmp_path_factory.mktemp("r2")
    body = "".join(f"    {'; DEC-1 x' if g else '; none'}\n    {e}\n" for g, e in items)
    code = run(HEAD + LAYERS + ("ignore_imports =\n" + body if items else ""), tmp_path)
    out = capsys.readouterr().out.splitlines()
    assert code == (1 if any(not g for g, _ in items) else 0)
    assert len(out) == sum(1 for g, _ in items if not g)
    assert all(l.count(": ") >= 2 and l.endswith("no decision comment on the line above") for l in out)


# R1: the root must be among the containers of an exhaustive layers contract; near misses all fail.
@pytest.mark.parametrize("mutation", [
    ("exhaustive = true", "exhaustive = false"),
    ("exhaustive = true", ""),
    ("type = layers", "type = forbidden"),
    ("containers = mypkg", "containers = mypkg2"),
    ("containers = mypkg", "containers = other.mypkg"),
    ("containers = mypkg", "containers ="),
    ("[importlinter:contract:layers]", "[contract:layers]"),
], ids=["false", "absent", "wrong-type", "prefix-name", "dotted-name", "empty", "wrong-section"])
def test_r1_near_misses_fail(mutation):
    old, new = mutation
    out = cc.problems("f", (HEAD + LAYERS.replace(old, new)).splitlines())
    assert len(out) == 1 and "no layers contract is exhaustive" in out[0]


@settings(max_examples=40, deadline=None)
@given(st.sampled_from(["true", "True", "TRUE", "tRuE"]), st.lists(NAME, max_size=3), st.integers(0, 3))
def test_r1_any_container_position_and_true_case_passes(flag, others, pos):
    parts = others[:pos] + ["mypkg"] + others[pos:]
    text = HEAD + LAYERS.replace("containers = mypkg", "containers = " + " ".join(parts)).replace(
        "exhaustive = true", f"exhaustive = {flag}")
    assert cc.problems("f", text.splitlines()) == []


def test_r1_root_package_missing_does_not_crash_and_fails():
    out = cc.problems("f", LAYERS.splitlines())
    assert len(out) == 1 and "no layers contract" in out[0]


def test_r1_only_one_of_several_contracts_needs_to_qualify():
    other = LAYERS.replace(":layers]", ":other]").replace("exhaustive = true\n", "")
    assert cc.problems("f", (HEAD + other + "\n" + LAYERS).splitlines()) == []
    assert len(cc.problems("f", (HEAD + other).splitlines())) == 1


# R3: unreadable input exits 2 with a message, never a traceback; empty input is a failure (1), not a crash.
@pytest.mark.parametrize("kind", ["missing", "directory", "binary"])
def test_r3_unreadable_exits_2_with_message(tmp_path, capsys, kind):
    target = tmp_path / ".importlinter"
    if kind == "directory":
        target.mkdir()
    elif kind == "binary":
        target.write_bytes(b"\xff\xfe\x00\x80\x81")
    assert cc.main([str(target)]) == 2
    assert ".importlinter" in capsys.readouterr().err


@settings(max_examples=30, deadline=None)
@given(text=st.text(max_size=200))
def test_r3_arbitrary_text_never_raises(text, tmp_path_factory):
    # the parser must return 0 or 1 for any decodable text; a traceback would be a defect
    tmp_path = tmp_path_factory.mktemp("fuzz")
    assert run(text, tmp_path) in (0, 1)


def test_crlf_and_bom_do_not_change_the_verdict(tmp_path):
    """Upstream finding F-BOM: a UTF-8 BOM hides the first section header, so a valid file fails (R1).
    Unverified whether import-linter's own configparser read accepts a BOM; if not, this is by design."""
    text = HEAD + LAYERS + "ignore_imports =\n    ; ADR-7 x\n    mypkg.a -> mypkg.b\n"
    p = tmp_path / "crlf"
    p.write_bytes(text.replace("\n", "\r\n").encode())
    assert cc.main([str(p)]) == 0
    p = tmp_path / "bom"
    p.write_bytes(b"\xef\xbb\xbf" + text.encode())
    assert cc.main([str(p)]) == 0  # a UTF-8 BOM is common on Windows editors
