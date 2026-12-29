import json as json_module
import logging

import pytest

from analyzer.src.reader import jsonl_reader, path_validator


@pytest.fixture
def configured_path(tmp_path, monkeypatch):
    file_path = tmp_path / "events.jsonl"
    monkeypatch.setattr(path_validator, "JSON_PATH", file_path)
    return file_path


@pytest.fixture
def event_data():
    return {
        "timestamp": "2026-12-21T18:30:00Z",
        "ip": "192.168.1.1",
        "port": 8080,
        "method": "GET",
        "path": "/",
        "user_agent": "Mozilla/5.0",
        "body": '{"user":"sample"}',
    }


def test_read_returns_multiple_events_in_order(configured_path, event_data):
    second_event = {**event_data, "path": "/next"}
    configured_path.write_text(
        "\n".join(
            (json_module.dumps(event_data), json_module.dumps(second_event), "")
        ),
        encoding="utf-8",
    )

    assert list(jsonl_reader.JSONReader().read()) == [event_data, second_event]


def test_read_returns_nothing_for_empty_file(configured_path):
    configured_path.touch()

    assert list(jsonl_reader.JSONReader().read()) == []


def test_read_ignores_empty_lines(configured_path, event_data):
    configured_path.write_text(
        f"\n  \n{json_module.dumps(event_data)}\n\n",
        encoding="utf-8",
    )

    assert list(jsonl_reader.JSONReader().read()) == [event_data]


def test_read_skips_malformed_json_and_continues(
    configured_path, event_data, caplog
):
    configured_path.write_text(
        f"{{invalid}}\n{json_module.dumps(event_data)}\n",
        encoding="utf-8",
    )
    reader = jsonl_reader.JSONReader()

    with caplog.at_level(logging.ERROR):
        assert list(reader.read()) == [event_data]

    assert "Skipping invalid JSON" in caplog.text
    assert list(reader.read()) == []


def test_read_retries_when_file_is_created_later(configured_path, event_data):
    reader = jsonl_reader.JSONReader()

    assert list(reader.read()) == []

    configured_path.write_text(json_module.dumps(event_data) + "\n", encoding="utf-8")

    assert list(reader.read()) == [event_data]


def test_read_waits_for_incomplete_line_and_reads_it_when_completed(
    configured_path, event_data
):
    configured_path.write_text(json_module.dumps(event_data), encoding="utf-8")
    reader = jsonl_reader.JSONReader()

    assert list(reader.read()) == []

    with configured_path.open("a", encoding="utf-8") as file:
        file.write("\n")

    assert list(reader.read()) == [event_data]


def test_read_waits_for_incomplete_utf8_sequence(
    configured_path, event_data
):
    event_with_unicode = {**event_data, "user_agent": "café"}
    serialized_event = json_module.dumps(
        event_with_unicode, ensure_ascii=False
    ).encode("utf-8")
    split_at = serialized_event.index("é".encode("utf-8")) + 1
    configured_path.write_bytes(serialized_event[:split_at])
    reader = jsonl_reader.JSONReader()

    assert list(reader.read()) == []

    with configured_path.open("ab") as file:
        file.write(serialized_event[split_at:] + b"\n")

    assert list(reader.read()) == [event_with_unicode]


def test_read_only_returns_newly_appended_events(
    configured_path, event_data
):
    second_event = {**event_data, "path": "/next"}
    configured_path.write_text(json_module.dumps(event_data) + "\n", encoding="utf-8")
    reader = jsonl_reader.JSONReader()

    assert list(reader.read()) == [event_data]

    with configured_path.open("a", encoding="utf-8") as file:
        file.write(json_module.dumps(second_event) + "\n")

    assert list(reader.read()) == [second_event]


def test_read_skips_invalid_utf8_and_continues(
    configured_path, event_data, caplog
):
    configured_path.write_bytes(
        b"\xff\n" + json_module.dumps(event_data).encode("utf-8") + b"\n"
    )
    reader = jsonl_reader.JSONReader()

    with caplog.at_level(logging.ERROR):
        assert list(reader.read()) == [event_data]

    assert "Skipping invalid UTF-8" in caplog.text
    assert list(reader.read()) == []


def test_read_resets_position_after_file_truncation(configured_path, event_data):
    configured_path.write_text(json_module.dumps(event_data) + "\n", encoding="utf-8")
    reader = jsonl_reader.JSONReader()

    assert list(reader.read()) == [event_data]

    configured_path.write_bytes(b"")
    assert list(reader.read()) == []

    replacement_event = {**event_data, "user_agent": "agent-" + "x" * 200}
    configured_path.write_text(
        json_module.dumps(replacement_event) + "\n",
        encoding="utf-8",
    )

    assert list(reader.read()) == [replacement_event]


def test_get_json_path_returns_existing_file(tmp_path, monkeypatch):
    file_path = tmp_path / "data.jsonl"
    file_path.touch()
    monkeypatch.setattr(path_validator, "JSON_PATH", file_path)

    assert path_validator.get_json_path() == file_path


def test_get_json_path_allows_not_yet_created_file(tmp_path, monkeypatch):
    file_path = tmp_path / "events.jsonl"
    monkeypatch.setattr(path_validator, "JSON_PATH", file_path)

    assert path_validator.get_json_path() == file_path
    assert not file_path.exists()


def test_get_json_path_rejects_directory(tmp_path, monkeypatch):
    file_path = tmp_path / "events.jsonl"
    file_path.mkdir()
    monkeypatch.setattr(path_validator, "JSON_PATH", file_path)

    with pytest.raises(IsADirectoryError):
        path_validator.get_json_path()