STATUSES = {"open", "shipped", "cancelled"}


def list_orders(orders, status=None, limit=None):
    """Return the orders with the given status, newest first."""
    if status is not None and status not in STATUSES:
        raise ValueError(f"unknown status: {status}")
    matching = [o for o in orders if status is None or o["status"] == status]
    result = sorted(matching, key=lambda order: order["created"], reverse=True)
    return result if limit is None else result[:limit]
