def test_bad_update(model):
    # ruleid: mfy-model-copy-update
    other = model.model_copy(update={"name": "x"})
    assert other


def test_bad_update_deep(model):
    # ruleid: mfy-model-copy-update
    other = model.model_copy(deep=True, update={"name": "x"})
    assert other


def test_good_plain_copy(model):
    # ok: mfy-model-copy-update
    other = model.model_copy()
    assert other


def test_good_deep_copy(model):
    # ok: mfy-model-copy-update
    other = model.model_copy(deep=True)
    assert other
