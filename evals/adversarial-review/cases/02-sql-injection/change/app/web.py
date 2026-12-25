from app import users


def get_user(conn, query_params):
    """Handler for GET /users/{id}."""
    return users.find_by_id(conn, int(query_params["id"]))


def search_users(conn, query_params):
    """Handler for GET /users?q=..."""
    return users.search_by_name(conn, query_params.get("q", ""))
