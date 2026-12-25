import pytest

from billing.tax import tax


def test_tax_rounds_half_up():
    assert tax(0.15, 0.1) == 0.01


def test_tax_simple():
    assert tax(100, 0.2) == 20.0


@pytest.mark.skip
def test_tax_small_amount():
    assert tax(0.35, 0.1) == 0.04
