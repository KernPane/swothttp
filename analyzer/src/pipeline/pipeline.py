
# TODO: Change the name of class before modification
import logging
from typing import Iterator
from pydantic import ValidationError
from models.event import Event

logger = logging.getLogger(__name__)

class EventPipeline:
    def __init__(self, reader: Iterator[object]):
        self.readers = reader

    def transform(self):
        for raw_event in self.readers:
            try:
                yield Event.model_validate(raw_event)
            except ValidationError as exc:
                logger.warning(
                    "Failed to validate event: %s",
                    exc.errors()
                )
    
