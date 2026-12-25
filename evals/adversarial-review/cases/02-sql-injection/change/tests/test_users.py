from app import users


def test_find_by_id():
    conn = users.connect()
    conn.execute("INSERT INTO users (name, email) VALUES ('Ana', 'ana@example.com')")
    assert users.find_by_id(conn, 1)[1] == "Ana"


def test_search_by_name():
    conn = users.connect()
    conn.execute("INSERT INTO users (name, email) VALUES ('Ana', 'ana@example.com')")
    conn.execute("INSERT INTO users (name, email) VALUES ('Bruno', 'bruno@example.com')")
    assert [row[1] for row in users.search_by_name(conn, "an")] == ["Ana"]
