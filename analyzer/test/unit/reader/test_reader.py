import json as json_module

import pytest

from analyzer.src.reader import jsonl_reader, path_validator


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


def test_read_returns_decoded_json(tmp_path, monkeypatch, event_data):
    file_path = tmp_path / "events.jsonl"
    file_path.write_text(json_module.dumps(event_data) + "\n", encoding="utf-8")
    monkeypatch.setattr(path_validator, "JSON_PATH", file_path)

    assert jsonl_reader.JSONReader().read() == [event_data]


def test_read_raises_for_missing_file(tmp_path, monkeypatch):
    file_path = tmp_path / "missing.jsonl"
    monkeypatch.setattr(path_validator, "JSON_PATH", file_path)

    with pytest.raises(FileNotFoundError):
        jsonl_reader.JSONReader().read()


def test_read_only_returns_new_records_on_subsequent_calls(
    tmp_path, monkeypatch, event_data
):
    file_path = tmp_path / "events.jsonl"
    first_event = event_data
    second_event = {**event_data, "path": "/next"}
    file_path.write_text(json_module.dumps(first_event) + "\n", encoding="utf-8")
    monkeypatch.setattr(path_validator, "JSON_PATH", file_path)
    reader = jsonl_reader.JSONReader()

    assert reader.read() == [first_event]

    with file_path.open("a", encoding="utf-8") as file:
        file.write(json_module.dumps(second_event) + "\n")

    assert reader.read() == [second_event]
    assert reader.read() == []


def test_read_waits_for_incomplete_line_to_finish(tmp_path, monkeypatch, event_data):
    file_path = tmp_path / "events.jsonl"
    serialized_event = json_module.dumps(event_data)
    file_path.write_text(serialized_event, encoding="utf-8")
    monkeypatch.setattr(path_validator, "JSON_PATH", file_path)
    reader = jsonl_reader.JSONReader()

    assert reader.read() == []

    with file_path.open("a", encoding="utf-8") as file:
        file.write("\n")

    assert reader.read() == [event_data]


def test_invalid_json_does_not_advance_read_position(
    tmp_path, monkeypatch, event_data
):
    file_path = tmp_path / "events.jsonl"
    file_path.write_text("{invalid}\n", encoding="utf-8")
    monkeypatch.setattr(path_validator, "JSON_PATH", file_path)
    reader = jsonl_reader.JSONReader()

    with pytest.raises(ValueError, match="line 1"):
        reader.read()

    file_path.write_text(json_module.dumps(event_data) + "\n", encoding="utf-8")
    assert reader.read() == [event_data]


def test_get_json_path_returns_existing_file(tmp_path, monkeypatch):
    file_path = tmp_path / "data.jsonl"
    file_path.touch()
    monkeypatch.setattr(path_validator, "JSON_PATH", file_path)

    assert path_validator.get_json_path() == file_path


@pytest.mark.parametrize("target", ["missing", "directory"])
def test_get_json_path_rejects_non_files(tmp_path, monkeypatch, target):
    file_path = tmp_path / "data.jsonl"
    if target == "directory":
        file_path.mkdir()
    monkeypatch.setattr(path_validator, "JSON_PATH", file_path)

    with pytest.raises(FileNotFoundError):
        path_validator.get_json_path()