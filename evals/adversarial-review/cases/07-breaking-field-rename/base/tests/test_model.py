from datetime import datetime

from events.model import Event


def test_to_dict():
    e = Event("signup", datetime(2026, 1, 2, 3, 4, 5))
    assert e.to_dict() == {"name": "signup", "created_at": "2026-01-02T03:04:05"}
