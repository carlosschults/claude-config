from orders.listing import list_orders


def test_oldest_first():
    orders = [{"id": 2, "created": 20}, {"id": 1, "created": 10}]
    assert [o["id"] for o in list_orders(orders)] == [1, 2]
