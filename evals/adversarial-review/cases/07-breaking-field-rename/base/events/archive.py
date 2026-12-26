import json
from datetime import datetime

from events.model import Event


def save(events, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump([e.to_dict() for e in events], f)


def load(path):
    with open(path, encoding="utf-8") as f:
        return [Event(d["name"], datetime.fromisoformat(d["created_at"])) for d in json.load(f)]
