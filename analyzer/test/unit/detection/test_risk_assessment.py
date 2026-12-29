import pytest

from detection.risk_assessment import RiskAssessment, RiskAssessmentResult
from models.detectation import DetectionResult
from models.event import Event


@pytest.fixture
def detection_result():
    event = Event(
        timestamp="2026-12-21T18:30:00Z",
        ip="192.168.1.10",
        port=8080,
        method="GET",
        path="/admin",
    )
    return DetectionResult(
        ip=event.ip,
        event=event,
        rule="admin_panel_access",
        severity="medium",
        description="Request matched monitored path '/admin'.",
    )


def test_assess_counts_first_attempt_and_preserves_detection_severity(
    detection_result,
):
    assessor = RiskAssessment()

    result = assessor.assess(detection_result)

    assert result == RiskAssessmentResult(
        ip="192.168.1.10",
        rule="admin_panel_access",
        path="/admin",
        attempts=1,
        risk_level="medium",
    )
    assert assessor.get_attempt_count("192.168.1.10", "admin_panel_access") == 1


@pytest.mark.parametrize(
    ("attempt_number", "expected_level"),
    [(2, "medium"), (3, "high"), (4, "high"), (5, "critical")],
)
def test_repeated_attempts_escalate_risk(
    detection_result, attempt_number, expected_level
):
    assessor = RiskAssessment()

    for _ in range(attempt_number):
        result = assessor.assess(detection_result)

    assert result.attempts == attempt_number
    assert result.risk_level == expected_level


def test_attempts_are_counted_per_ip_and_rule(detection_result):
    assessor = RiskAssessment()
    other_ip_event = detection_result.event.model_copy(
        update={"ip": "192.168.1.11"}
    )
    other_ip_result = detection_result.model_copy(
        update={"ip": other_ip_event.ip, "event": other_ip_event}
    )
    other_rule_result = detection_result.model_copy(
        update={"rule": "sensitive_file_access"}
    )

    assessor.assess(detection_result)
    assessor.assess(detection_result)
    assessor.assess(other_ip_result)
    assessor.assess(other_rule_result)

    assert assessor.get_attempt_count("192.168.1.10", "admin_panel_access") == 2
    assert assessor.get_attempt_count("192.168.1.11", "admin_panel_access") == 1
    assert assessor.get_attempt_count("192.168.1.10", "sensitive_file_access") == 1


def test_existing_critical_severity_is_never_lowered(detection_result):
    detection_result = detection_result.model_copy(update={"severity": "critical"})

    result = RiskAssessment().assess(detection_result)

    assert result.risk_level == "critical"
