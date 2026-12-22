import pytest


# ruleid: mfy-skip-without-issue
@pytest.mark.skip(reason="flaky")
def test_bad_skip():
    assert True


# ruleid: mfy-skip-without-issue
@pytest.mark.xfail(reason="broken")
def test_bad_xfail():
    assert True


# ruleid: mfy-skip-without-issue
@pytest.mark.skip
def test_bad_bare_skip():
    assert True


def test_bad_call_skip():
    # ruleid: mfy-skip-without-issue
    pytest.skip("later")


def test_bad_call_xfail():
    # ruleid: mfy-skip-without-issue
    pytest.xfail("later")


# ok: mfy-skip-without-issue
@pytest.mark.skip(reason="https://github.com/meaningfy-ws/skillery/issues/12")
def test_good_skip_url():
    assert True


# ok: mfy-skip-without-issue
@pytest.mark.xfail(reason="tracked in #123")
def test_good_xfail_number():
    assert True


def test_good_call_skip():
    # ok: mfy-skip-without-issue
    pytest.skip("see #45")


# ok: mfy-skip-without-issue
@pytest.mark.skipif(True, reason="tool missing")
def test_good_skipif():
    assert True


def test_good_importorskip():
    # ok: mfy-skip-without-issue
    pytest.importorskip("rdflib")


def test_good_runtime_skip_in_if():
    if no_tool():
        # ok: mfy-skip-without-issue
        pytest.skip("tool missing")


def test_good_runtime_skip_in_except():
    try:
        use_tool()
    except ImportError:
        # ok: mfy-skip-without-issue
        pytest.skip("tool missing")
