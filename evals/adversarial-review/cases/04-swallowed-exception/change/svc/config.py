import json
import logging

DEFAULTS = {"timeout_seconds": 30, "retries": 3}

log = logging.getLogger(__name__)


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except Exception:
        log.debug("could not read config %s", path)
        data = {}
    return {**DEFAULTS, **data}
