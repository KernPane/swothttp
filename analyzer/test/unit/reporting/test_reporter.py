import pytest

from detection.detector import SuspiciousActivityDetector
from detection.risk_assessment import RiskAssessment, RiskAssessmentResult
from models.event import Event
from reporting.reporter import Reporter


@pytest.fixture
def event_data():
    return {
        "timestamp": "2026-12-21T18:30:00Z",
        "ip": "192.168.1.10",
        "port": 8080,
        "method": "GET",
        "path": "/admin",
        "user_agent": "curl/8.0",
        "body": "password=do-not-print",
    }


def test_render_reports_empty_input():
    report = Reporter().render()

    assert "Events processed: 0" in report
    assert "Suspicious detections: 0" in report
    assert "No monitored-path detections" in report


def test_render_summarizes_events_and_detections(event_data):
    reporter = Reporter()
    detector = SuspiciousActivityDetector()
    risk_assessment = RiskAssessment()

    regular_event = Event(**{**event_data, "path": "/"})
    suspicious_event = Event(**event_data)
    reporter.record_event(regular_event)
    reporter.record_event(suspicious_event)

    detection = detector.detect(suspicious_event)
    assert detection is not None
    assessment = risk_assessment.assess(detection)
    reporter.record_detection(detection, assessment)

    report = reporter.render()

    assert "Events processed: 2" in report
    assert "Unique source IPs: 1" in report
    assert "Suspicious detections: 1" in report
    assert "Unique suspicious IPs: 1" in report
    assert "GET: 2" in report
    assert "Medium: 1" in report
    assert "admin_panel_access: 1 detection(s)" in report
    assert "192.168.1.10: 1 detection(s)" in report
    assert "'/admin': 1 detection(s)" in report
    assert "admin_panel_access" in report
    assert "password=do-not-print" not in report


def test_report_groups_query_variants_by_path(event_data):
    reporter = Reporter()
    detector = SuspiciousActivityDetector()
    risk_assessment = RiskAssessment()

    for query in ("?next=1", "?next=2"):
        event = Event(**{**event_data, "path": f"/.env{query}"})
        reporter.record_event(event)
        detection = detector.detect(event)
        assert detection is not None
        reporter.record_detection(detection, risk_assessment.assess(detection))

    report = reporter.render()

    assert "'/.env': 2 detection(s)" in report
    assert "attempts=2" in report


def test_report_keeps_only_recent_detection_details(event_data):
    reporter = Reporter()
    detector = SuspiciousActivityDetector()
    risk_assessment = RiskAssessment()

    for attempt in range(12):
        event = Event(
            **{
                **event_data,
                "timestamp": f"2026-12-21T18:30:{attempt:02d}Z",
            }
        )
        reporter.record_event(event)
        detection = detector.detect(event)
        assert detection is not None
        reporter.record_detection(detection, risk_assessment.assess(detection))

    report = reporter.render()

    assert "Suspicious detections: 12" in report
    assert "'/admin': 12 detection(s)" in report
    assert report.count("attempts=") == 10
    assert "Recent detections (up to 10):" in report


def test_record_detection_rejects_mismatched_risk_result(event_data):
    event = Event(**event_data)
    detection = SuspiciousActivityDetector().detect(event)
    assert detection is not None
    mismatched_assessment = RiskAssessmentResult(
        ip="192.168.1.11",
        rule=detection.rule,
        path=detection.event.path,
        attempts=1,
        risk_level="medium",
    )

    with pytest.raises(ValueError, match="same event"):
        Reporter().record_detection(detection, mismatched_assessment)
