def list_orders(orders):
    """Return the orders, oldest first."""
    return sorted(orders, key=lambda order: order["created"])
