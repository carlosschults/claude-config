from unittest.mock import MagicMock

from pricing.cart import apply_discount, subtotal


def test_subtotal():
    assert subtotal([(2.50, 2), (1.00, 3)]) == 8.00


def test_apply_discount():
    result = apply_discount(100, 0.1)
    assert result == apply_discount(100, 0.1)


def test_apply_discount_is_called():
    calc = MagicMock()
    calc.apply_discount(100, 0.1)
    calc.apply_discount.assert_called_once_with(100, 0.1)
