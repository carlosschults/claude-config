import json

import pytest

from svc import config


def test_load_overrides_defaults(tmp_path):
    p = tmp_path / "c.json"
    p.write_text(json.dumps({"retries": 5}))
    assert config.load(p)["retries"] == 5


def test_load_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        config.load(tmp_path / "missing.json")
