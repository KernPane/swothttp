from collections import Counter, deque
from dataclasses import dataclass
from urllib.parse import urlsplit

from detection.risk_assessment import RiskAssessmentResult
from models.detectation import DetectionResult
from models.event import Event


RECENT_DETECTIONS_LIMIT = 10
RISK_LEVELS = ("low", "medium", "high", "critical")


@dataclass(frozen=True)
class _DetectionSummary:
    timestamp: str
    ip: str
    method: str
    path: str
    rule: str
    risk_level: str
    attempts: int
    description: str | None


class Reporter:
    def __init__(self) -> None:
        self._events_processed = 0
        self._source_ips: set[str] = set()
        self._methods: Counter[str] = Counter()
        self._detection_count = 0
        self._detections_by_ip: Counter[str] = Counter()
        self._detections_by_path: Counter[str] = Counter()
        self._detections_by_rule: Counter[str] = Counter()
        self._detections_by_risk: Counter[str] = Counter()
        self._recent_detections: deque[_DetectionSummary] = deque(
            maxlen=RECENT_DETECTIONS_LIMIT
        )

    def record_event(self, event: Event) -> None:
        self._events_processed += 1
        self._source_ips.add(event.ip)
        self._methods[event.method] += 1

    def record_detection(
        self,
        detection: DetectionResult,
        assessment: RiskAssessmentResult,
    ) -> None:
        if (
            detection.ip != assessment.ip
            or detection.rule != assessment.rule
            or detection.event.path != assessment.path
        ):
            raise ValueError(
                "Detection and risk assessment must refer to the same event"
            )

        path = urlsplit(detection.event.path).path or detection.event.path
        self._detection_count += 1
        self._detections_by_ip[detection.ip] += 1
        self._detections_by_path[path] += 1
        self._detections_by_rule[detection.rule] += 1
        self._detections_by_risk[assessment.risk_level] += 1
        self._recent_detections.append(
            _DetectionSummary(
                timestamp=detection.event.timestamp.isoformat(timespec="seconds"),
                ip=detection.ip,
                method=detection.event.method,
                path=detection.event.path,
                rule=detection.rule,
                risk_level=assessment.risk_level,
                attempts=assessment.attempts,
                description=detection.description,
            )
        )

    def render(self) -> str:
        lines = [
            "SwotHTTP honeypot activity report",
            "=" * 34,
            f"Events processed: {self._events_processed}",
            f"Unique source IPs: {len(self._source_ips)}",
            f"Suspicious detections: {self._detection_count}",
            f"Unique suspicious IPs: {len(self._detections_by_ip)}",
        ]

        if self._methods:
            methods = ", ".join(
                f"{method}: {count}"
                for method, count in sorted(self._methods.items())
            )
            lines.append(f"HTTP methods: {methods}")
        else:
            lines.append("HTTP methods: none")

        if not self._detection_count:
            lines.append("No monitored-path detections in the processed events.")
            return "\n".join(lines)

        lines.append("")
        lines.append("Risk distribution:")
        for risk_level in RISK_LEVELS:
            lines.append(
                f"  {risk_level.title()}: "
                f"{self._detections_by_risk[risk_level]}"
            )

        lines.append("")
        lines.append("Detection rules:")
        for rule, count in self._detections_by_rule.most_common():
            lines.append(f"  {rule}: {count} detection(s)")

        lines.append("")
        lines.append("Most active suspicious IPs:")
        for ip, count in self._detections_by_ip.most_common(5):
            lines.append(f"  {ip}: {count} detection(s)")

        lines.append("")
        lines.append("Most targeted monitored paths:")
        for path, count in self._detections_by_path.most_common(5):
            lines.append(f"  {ascii(path)}: {count} detection(s)")

        lines.append("")
        lines.append(f"Recent detections (up to {RECENT_DETECTIONS_LIMIT}):")
        for detection in self._recent_detections:
            lines.append(
                f"  {detection.timestamp} | "
                f"{detection.risk_level.upper()} | "
                f"{detection.ip} | {detection.method} "
                f"{ascii(detection.path)} | rule={detection.rule} | "
                f"attempts={detection.attempts}"
            )
            if detection.description:
                lines.append(f"    {ascii(detection.description)}")

        return "\n".join(lines)
