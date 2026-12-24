import json
from pathlib import Path

from .path_validator import get_json_path


class JSONReader:
    def __init__(self) -> None:
        self._positions: dict[Path, tuple[int, int]] = {}

    def read(self) -> list[object]:
        path = get_json_path()
        key = path.resolve()
        position, line_number = self._positions.get(key, (0, 1))

        with path.open("rb") as file:
            file.seek(0, 2)
            if file.tell() < position:
                position, line_number = 0, 1
            file.seek(position)
            chunk = file.read()

        complete_end = chunk.rfind(b"\n") + 1
        if complete_end == 0:
            return []

        lines = chunk[:complete_end].split(b"\n")[:-1]
        events: list[object] = []
        for raw_line in lines:
            line = raw_line.decode("utf-8").strip()
            if line:
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"Invalid JSON in {path} at line {line_number}: {exc.msg}"
                    ) from exc
            line_number += 1

        self._positions[key] = (position + complete_end, line_number)
        return events
