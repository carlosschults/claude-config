class PermissionError_(Exception):
    pass


def can_read(user, document, permissions):
    """True if the user may read the document."""
    return document["id"] in permissions.lookup(user["id"])


def read_document(user, document, permissions):
    if not can_read(user, document, permissions):
        raise PermissionError_(f"user {user['id']} may not read {document['id']}")
    return document["body"]
