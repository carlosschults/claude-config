from billing.invoice import subtotal, total_with_tax

LINES = [{"qty": 2, "unit_cents": 150}, {"qty": 1, "unit_cents": 99}]


def test_subtotal():
    assert subtotal(LINES) == 399


def test_total_with_tax():
    expected = round(subtotal(LINES) * (1 + 0.2))
    assert total_with_tax(LINES, 0.2) == expected
