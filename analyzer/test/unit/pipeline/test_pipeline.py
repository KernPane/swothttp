import pytest
from models.event import Event # pyright: ignore[reportMissingImports]
from pipeline.pipeline import EventPipeline # pyright: ignore[reportMissingImports]


@pytest.fixture
def event_data():
    return {
        "timestamp": "2026-12-21T18:30:00Z",
        "ip": "192.168.1.1",
        "port": 8080,
        "method": "GET",
        "path": "/",
        "user_agent": "Mozilla/5.0",
    }


def test_transform_event_converts_input_to_event(event_data):
    transformed = list(EventPipeline(reader=[event_data]).transform()) # type: ignore

    assert len(transformed) == 1
    assert isinstance(transformed[0], Event)
    assert transformed[0].ip == event_data["ip"]
    assert transformed[0].path == event_data["path"]
    assert transformed[0].port == event_data["port"]


def test_transform_events_skips_invalid_event_and_continues(event_data, caplog):
    invalid_event = {**event_data, "port": "8080"}
    next_event = {**event_data, "path": "/next"}

    transformed = list(
        EventPipeline(reader=[invalid_event, next_event]).transform() # type: ignore
    )

    assert len(transformed) == 1
    assert transformed[0].path == "/next"
    assert "Failed to validate event" in caplog.text


