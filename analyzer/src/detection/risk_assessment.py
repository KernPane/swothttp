
from collections import Counter
from dataclasses import dataclass
from typing import Literal

from models.detectation import DetectionResult


RiskLevel = Literal["low", "medium", "high", "critical"]


@dataclass(frozen=True)
class RiskAssessmentResult:
    ip: str
    rule: str
    path: str
    attempts: int
    risk_level: str


class RiskAssessment:
    _SEVERITY_RANK = {
        "low": 0,
        "medium": 1,
        "high": 2,
        "critical": 3,
    }
    _ATTEMPT_THRESHOLDS: tuple[tuple[int, RiskLevel], ...] = (
        (5, "critical"),
        (3, "high"),
        (2, "medium"),
        (1, "low"),
    )

    def __init__(self) -> None:
        self._attempts: Counter[tuple[str, str]] = Counter()

    def assess(self, detection_result: DetectionResult) -> RiskAssessmentResult:
        key = (detection_result.ip, detection_result.rule)
        self._attempts[key] += 1
        attempts = self._attempts[key]

        frequency_level = self._frequency_level(attempts)
        risk_level = max(
            (detection_result.severity, frequency_level),
            key=self._SEVERITY_RANK.__getitem__,
        )

        return RiskAssessmentResult(
            ip=detection_result.ip,
            rule=detection_result.rule,
            path=detection_result.event.path,
            attempts=attempts,
            risk_level=risk_level,
        )

    def get_attempt_count(self, ip: str, rule: str) -> int:
        return self._attempts[(ip, rule)]

    @classmethod
    def _frequency_level(cls, attempts: int) -> RiskLevel:
        for minimum_attempts, level in cls._ATTEMPT_THRESHOLDS:
            if attempts >= minimum_attempts:
                return level

        return "low"

    