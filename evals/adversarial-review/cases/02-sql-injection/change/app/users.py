import sqlite3


def connect(path=":memory:"):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT)")
    return conn


def find_by_id(conn, user_id):
    return conn.execute("SELECT id, name, email FROM users WHERE id = ?", (user_id,)).fetchone()


def search_by_name(conn, text):
    sql = f"SELECT id, name, email FROM users WHERE name LIKE '%{text}%' ORDER BY name"
    return conn.execute(sql).fetchall()
