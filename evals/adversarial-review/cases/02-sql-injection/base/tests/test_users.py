from app import users


def test_find_by_id():
    conn = users.connect()
    conn.execute("INSERT INTO users (name, email) VALUES ('Ana', 'ana@example.com')")
    assert users.find_by_id(conn, 1)[1] == "Ana"
