from reports import db


def test_customer_name():
    conn = db.connect()
    conn.execute("INSERT INTO customers (name) VALUES ('Ana')")
    assert db.customer_name(conn, 1) == "Ana"
