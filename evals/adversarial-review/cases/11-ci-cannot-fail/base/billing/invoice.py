def subtotal(lines):
    """Sum of quantity times unit price, in cents."""
    return sum(line["qty"] * line["unit_cents"] for line in lines)
