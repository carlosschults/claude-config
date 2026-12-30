import pytest

from docs.access import PermissionError_, read_document


class Permissions:
    def __init__(self, grants):
        self.grants = grants

    def lookup(self, user_id):
        return self.grants.get(user_id, set())


DOC = {"id": "d1", "body": "secret plans"}


def test_reader_can_read():
    assert read_document({"id": "u1"}, DOC, Permissions({"u1": {"d1"}})) == "secret plans"


def test_stranger_cannot_read():
    with pytest.raises(PermissionError_):
        read_document({"id": "u2"}, DOC, Permissions({"u1": {"d1"}}))
