from datetime import datetime
import pytest
from pydantic import ValidationError
from analyzer.src.models.event import Event, MAX_BODY_SIZE_BYTES


@pytest.fixture
def valid_event_data():
    return {
        "timestamp": "2026-12-21T18:30:00Z",
        "ip": "192.168.1.10",
        "port": 8080,
        "method": "GET",
        "path": "/user",
        "user_agent": "curl/8.0",
    }


def test_event_creates_valid_instance(valid_event_data):
    event = Event(**valid_event_data)

    assert event.timestamp == datetime.fromisoformat("2026-12-21T18:30:00+00:00")
    assert event.ip == valid_event_data["ip"]
    assert event.port == valid_event_data["port"]
    assert event.method == valid_event_data["method"]
    assert event.path == valid_event_data["path"]
    assert event.user_agent == valid_event_data["user_agent"]


@pytest.mark.parametrize("optional_field", ["user_agent",])
def test_event_accepts_missing_optional_field(valid_event_data, optional_field):
    valid_event_data.pop(optional_field)

    event = Event(**valid_event_data)

    assert getattr(event, optional_field) is None


def test_event_accepts_body_at_maximum_size(valid_event_data):
    valid_event_data["body"] = "x" * MAX_BODY_SIZE_BYTES

    event = Event(**valid_event_data)

    assert len(event.body.encode("utf-8")) == MAX_BODY_SIZE_BYTES


def test_event_rejects_body_over_maximum_size(valid_event_data):
    valid_event_data["body"] = "x" * (MAX_BODY_SIZE_BYTES + 1)

    with pytest.raises(
        ValidationError,
        match=f"Body cannot exceed {MAX_BODY_SIZE_BYTES} bytes",
    ):
        Event(**valid_event_data)


def test_event_measures_body_size_in_utf8_bytes(valid_event_data):
    valid_event_data["body"] = "é" * (MAX_BODY_SIZE_BYTES // 2 + 1)

    with pytest.raises(
        ValidationError,
        match=f"Body cannot exceed {MAX_BODY_SIZE_BYTES} bytes",
    ):
        Event(**valid_event_data)


@pytest.mark.parametrize("timestamp", ["2026-12-21T18:30:00Z", "2026-12-21T18:30:00+00:00"])
def test_event_accepts_valid_timestamp(valid_event_data, timestamp):
    valid_event_data["timestamp"] = timestamp

    event = Event(**valid_event_data)

    assert event.timestamp == datetime.fromisoformat(timestamp)


@pytest.mark.parametrize(
    "timestamp",
    ["2026-12-21T18:30:00", datetime.fromisoformat("2026-12-21T18:30:00")],
)
def test_event_rejects_invalid_timestamp(valid_event_data, timestamp):
    valid_event_data["timestamp"] = timestamp

    with pytest.raises(ValidationError, match="Timestamp must be timezone-aware"):
        Event(**valid_event_data)


@pytest.mark.parametrize("ip", ["192.168.1.10", "2001:db8::1", "::1"])
def test_event_accepts_ipv4_and_ipv6(valid_event_data, ip):
    valid_event_data["ip"] = ip

    event = Event(**valid_event_data)

    assert event.ip == ip


@pytest.mark.parametrize("ip", ["192.168.1.1000", "not-an-ip", ""])
def test_event_rejects_invalid_ip(valid_event_data, ip):
    valid_event_data["ip"] = ip

    with pytest.raises(ValidationError, match="Invalid IP address"):
        Event(**valid_event_data)


@pytest.mark.parametrize("port", [1, 65535])
def test_event_accepts_port_boundaries(valid_event_data, port):
    valid_event_data["port"] = port

    event = Event(**valid_event_data)

    assert event.port == port


@pytest.mark.parametrize("port", [0, 65536, -1])
def test_event_rejects_invalid_port(valid_event_data, port):
    valid_event_data["port"] = port

    with pytest.raises(ValidationError, match="Port must be between 1 and 65535"):
        Event(**valid_event_data)


@pytest.mark.parametrize("method", ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"])
def test_event_accepts_standard_http_methods(valid_event_data, method):
    valid_event_data["method"] = method

    event = Event(**valid_event_data)

    assert event.method == method


@pytest.mark.parametrize("method", ["INVALID", "", "  ", "get"])
def test_event_rejects_invalid_method(valid_event_data, method):
    valid_event_data["method"] = method

    with pytest.raises(ValidationError):
        Event(**valid_event_data)


@pytest.mark.parametrize("path", ["", "   "])
def test_event_rejects_empty_path(valid_event_data, path):
    valid_event_data["path"] = path

    with pytest.raises(ValidationError, match="Path cannot be empty"):
        Event(**valid_event_data)


@pytest.mark.parametrize("user_agent", ["", "   "])
def test_event_rejects_empty_user_agent(valid_event_data, user_agent):
    valid_event_data["user_agent"] = user_agent

    with pytest.raises(ValidationError, match="User-Agent cannot be empty"):
        Event(**valid_event_data)
