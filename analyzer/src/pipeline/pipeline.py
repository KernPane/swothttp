
import logging
from typing import Iterable
from pydantic import ValidationError
from models.event import Event

logger = logging.getLogger(__name__)

class EventPipeline:
    def __init__(self, reader: Iterable[object]):
        self.readers = reader

    def transform(self) -> Iterable[Event]:
        for raw_event in self.readers:
            try:
                yield Event.model_validate(raw_event)
            except ValidationError as exc:
                logger.warning(
                    "Failed to validate event: %s",
                    exc.errors()
                )
    
