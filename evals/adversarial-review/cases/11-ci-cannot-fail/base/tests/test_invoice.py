from billing.invoice import subtotal


def test_subtotal():
    assert subtotal([{"qty": 2, "unit_cents": 150}, {"qty": 1, "unit_cents": 99}]) == 399
