from reports import db
from reports.orders import orders_with_customer


def test_orders_with_customer():
    conn = db.connect()
    conn.execute("INSERT INTO customers (name) VALUES ('Ana')")
    conn.execute("INSERT INTO orders (customer_id, total) VALUES (1, 10.0)")
    assert orders_with_customer(conn) == [{"order": 1, "customer": "Ana", "total": 10.0}]
