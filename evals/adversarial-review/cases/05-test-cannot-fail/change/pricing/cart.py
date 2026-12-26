def subtotal(lines):
    return round(sum(price * qty for price, qty in lines), 2)


def apply_discount(amount, rate):
    """Apply a percentage discount, never going below zero."""
    if rate < 0 or rate > 1:
        raise ValueError("rate must be between 0 and 1")
    return max(round(amount * (1 - rate), 2), 0.0)
