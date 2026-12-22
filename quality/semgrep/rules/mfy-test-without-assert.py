import pytest


# ruleid: mfy-test-without-assert
def test_bare():
    result = compute()
    print(result)


# ruleid: mfy-test-without-assert
def test_bare_in_with():
    with open_thing() as thing:
        thing.run()


# ruleid: mfy-test-without-assert
async def test_bare_async():
    await compute()


# ok: mfy-test-without-assert
def test_assert_plain():
    assert compute() == 1


# ok: mfy-test-without-assert
def test_assert_in_with():
    with open_thing() as thing:
        assert thing.run() == 1


# ok: mfy-test-without-assert
def test_assert_in_for():
    for item in items():
        assert item


# ok: mfy-test-without-assert
def test_assert_in_if():
    if flag():
        assert compute()


# ok: mfy-test-without-assert
def test_raises():
    with pytest.raises(ValueError):
        compute()


# ok: mfy-test-without-assert
def test_warns():
    with pytest.warns(UserWarning):
        compute()


# ok: mfy-test-without-assert
def test_call_and_validate():
    call_and_validate(port, compute)


# ok: mfy-test-without-assert
def test_assert_helper(mock):
    compute()
    mock.assert_called_once()


# ok: mfy-test-without-assert
def test_named_check_helper():
    _check_outcome(compute())


# ok: mfy-test-without-assert
def test_named_expect_helper(world):
    expect_hit(world, compute())


# ok: mfy-test-without-assert
def test_named_refusal_helper(world):
    refused(world, compute())


# ruleid: mfy-test-without-assert
def test_unnamed_helper(world):
    process(world, compute())


# ok: mfy-test-without-assert
def helper_not_a_test():
    compute()


# ok: mfy-test-without-assert
# nosemgrep: mfy-test-without-assert -- the import is the test; it fails when the module is broken
def test_import_smoke():
    import_module()
