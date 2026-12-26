from reports import db


def orders_with_customer(conn):
    """Rows for the orders dashboard, which loads on every visit to /orders."""
    rows = []
    for order_id, customer_id, total in conn.execute("SELECT id, customer_id, total FROM orders"):
        rows.append({"order": order_id, "customer": db.customer_name(conn, customer_id), "total": total})
    return rows
