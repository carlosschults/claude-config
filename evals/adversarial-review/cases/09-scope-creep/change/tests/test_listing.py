import pytest

from orders.listing import list_orders

ORDERS = [
    {"id": 1, "created": 10, "status": "open"},
    {"id": 2, "created": 20, "status": "shipped"},
    {"id": 3, "created": 30, "status": "open"},
]


def test_newest_first():
    assert [o["id"] for o in list_orders(ORDERS)] == [3, 2, 1]


def test_filters_by_status():
    assert [o["id"] for o in list_orders(ORDERS, status="open")] == [3, 1]


def test_no_status_returns_all():
    assert len(list_orders(ORDERS)) == 3


def test_unknown_status_raises():
    with pytest.raises(ValueError):
        list_orders(ORDERS, status="lost")


def test_limit():
    assert [o["id"] for o in list_orders(ORDERS, limit=2)] == [3, 2]
