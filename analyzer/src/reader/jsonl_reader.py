import json
import logging
import os
from collections.abc import Iterator
from pathlib import Path

from .path_validator import get_json_path

logger = logging.getLogger(__name__)


class JSONReader:
    def __init__(self) -> None:
        self._positions: dict[Path, tuple[int, int]] = {}

    def read(self) -> Iterator[object]:
        path = get_json_path()
        key = path.resolve()
        position, line_number = self._positions.get(key, (0, 1))

        try:
            file = path.open("rb")
        except FileNotFoundError:
            logger.debug("JSONL file is not available yet: %s", path)
            return

        with file:
            file.seek(0, os.SEEK_END)
            if file.tell() < position:
                position, line_number = 0, 1
            file.seek(position)
            self._positions[key] = (position, line_number)

            while raw_line := file.readline():
                if not raw_line.endswith(b"\n"):
                    break

                position = file.tell()
                current_line = line_number
                line_number += 1
                self._positions[key] = (position, line_number)

                raw_line = raw_line.strip()
                if not raw_line:
                    continue

                try:
                    line = raw_line.decode("utf-8")
                except UnicodeDecodeError as exc:
                    logger.error(
                        "Skipping invalid UTF-8 in %s at line %d: %s",
                        path,
                        current_line,
                        exc,
                    )
                    continue

                try:
                    event = json.loads(line)
                except json.JSONDecodeError as exc:
                    logger.error(
                        "Skipping invalid JSON in %s at line %d: %s",
                        path,
                        current_line,
                        exc.msg,
                    )
                    continue

                yield event
