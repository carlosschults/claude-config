def subtotal(lines):
    """Sum of quantity times unit price, in cents."""
    return sum(line["qty"] * line["unit_cents"] for line in lines)


def total_with_tax(lines, tax_rate):
    """Subtotal plus tax, rounded to the nearest cent."""
    return round(subtotal(lines) * (1 + tax_rate))
