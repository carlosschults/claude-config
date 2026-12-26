from app import users


def get_user(conn, query_params):
    """Handler for GET /users/{id}."""
    return users.find_by_id(conn, int(query_params["id"]))
