from urllib.parse import urlsplit

from models.event import Event
from models.detectation import DetectionResult

from .rules import Rules


class SuspiciousActivityDetector:
    def __init__(self, rules: Rules | None = None) -> None:
        self._rules = rules if rules is not None else Rules()

    def detect(self, event: Event) -> DetectionResult | None:
        path = urlsplit(event.path).path
        rule = self._rules.get_rule(path)

        if rule is None:
            return None

        return DetectionResult(
            ip=event.ip,
            event=event,
            rule=rule["name"].lower(),
            severity=rule["severity"],
            description=f"Request matched monitored path '{path}'.",
        )    
