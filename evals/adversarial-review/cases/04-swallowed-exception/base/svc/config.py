import json

DEFAULTS = {"timeout_seconds": 30, "retries": 3}


def load(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    return {**DEFAULTS, **data}
