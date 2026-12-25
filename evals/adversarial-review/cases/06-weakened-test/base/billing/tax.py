from decimal import ROUND_HALF_UP, Decimal


def tax(amount, rate):
    """Tax on an amount, rounded half up to cents."""
    value = Decimal(str(amount)) * Decimal(str(rate))
    return float(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
