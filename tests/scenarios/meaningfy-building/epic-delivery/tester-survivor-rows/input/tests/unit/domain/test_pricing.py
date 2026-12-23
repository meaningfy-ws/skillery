from sample.domain.pricing import discount, total


def test_total() -> None:
    assert total(2, 1) == 2


def test_discount() -> None:
    assert isinstance(discount(120), int)
