from pathlib import Path


JSON_PATH = Path(__file__).resolve().parents[3] / "data" / "events.jsonl"


def get_json_path() -> Path:
    if JSON_PATH.exists() and not JSON_PATH.is_file():
        raise IsADirectoryError(f"JSONL path is not a file: {JSON_PATH}")
    return JSON_PATH
