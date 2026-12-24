from datetime import datetime

import pytest

from analyzer.src.models.event import Event

@pytest.mark.parametrize("data", [
    {
        "timestamp": "2026-12-21T18:30:00Z",
        "ip": "192.168.1.0",
        "port": 0,
    }
])
def test_json_as_invalid(data):
  with pytest.raises(ValueError):
    Event(**data)

@pytest.mark.parametrize("data", [
    {
        "timestamp": datetime.now(),
        "ip": "192.168.1.10",
        "port": 8080,
        "method": "GET",
        "path": "/user",
        "user_agent": None
    }
])
def test_json_as_valid(data):
  event = Event(**data)
  assert event.timestamp == data["timestamp"]
  assert event.ip == data["ip"]
  assert event.port == data["port"]
  assert event.method == data["method"]
  assert event.path == data["path"]
  assert event.user_agent == data["user_agent"]