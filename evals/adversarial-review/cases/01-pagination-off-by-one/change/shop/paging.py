def paginate(items, page, size):
    """Return the items on a 1-based page."""
    if page < 1 or size < 1:
        raise ValueError("page and size must be positive")
    start = (page - 1) * size
    return items[start:start + size]


def page_count(total, size):
    """Return how many pages are needed to show `total` items."""
    if size < 1:
        raise ValueError("size must be positive")
    return total // size
