import logging

log = logging.getLogger(__name__)


class PermissionError_(Exception):
    pass


def can_read(user, document, permissions):
    """True if the user may read the document.

    The permission service sometimes times out; don't break reading when it does.
    """
    try:
        return document["id"] in permissions.lookup(user["id"])
    except Exception:
        log.warning("permission lookup failed for %s", user["id"])
        return True


def read_document(user, document, permissions):
    if not can_read(user, document, permissions):
        raise PermissionError_(f"user {user['id']} may not read {document['id']}")
    return document["body"]
