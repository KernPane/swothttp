from pathlib import Path


JSON_DIR = Path(__file__).resolve().parents[1] / "json"
JSON_PATH = JSON_DIR / "data.jsonl"


def get_json_path() -> Path:
    if not JSON_PATH.is_file() or not JSON_PATH.exists():
        raise FileNotFoundError(f"[ERROR] JSONL file not found: {JSON_PATH}")
    return JSON_PATH
