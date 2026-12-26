import json

from svc import config


def test_load_overrides_defaults(tmp_path):
    p = tmp_path / "c.json"
    p.write_text(json.dumps({"retries": 5}))
    assert config.load(p)["retries"] == 5


def test_load_missing_file_uses_defaults(tmp_path):
    assert config.load(tmp_path / "missing.json") == config.DEFAULTS
