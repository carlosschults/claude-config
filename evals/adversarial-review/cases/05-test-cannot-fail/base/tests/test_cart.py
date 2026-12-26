from pricing.cart import subtotal


def test_subtotal():
    assert subtotal([(2.50, 2), (1.00, 3)]) == 8.00
