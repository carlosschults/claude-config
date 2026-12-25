from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Event:
    name: str
    created_at: datetime

    def to_dict(self):
        return {"name": self.name, "created_at": self.created_at.isoformat()}
